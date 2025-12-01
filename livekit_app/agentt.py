import asyncio
import json
import logging
import os

from typing import AsyncIterable

import httpx
from dotenv import load_dotenv
from livekit.agents import (
    Agent,
    AgentSession,
    APIConnectOptions,
    JobContext,
    JobExecutorType,
    ModelSettings,
    WorkerOptions,
    cli,
    llm,
)
from livekit.agents.llm import FunctionTool, RawFunctionTool
from livekit.agents.types import NOT_GIVEN
from livekit.agents.voice.agent_session import SessionConnectOptions
from livekit.plugins import deepgram, google, silero
from transformers import AutoModelForSequenceClassification, AutoTokenizer

import api  
from api import PK_NAME, SK_NAME
from openai_guard import OpenAIPromptInjectionAgent

load_dotenv()
logger = logging.getLogger("voice-agent")
logger.setLevel(logging.INFO)

guard_agent = OpenAIPromptInjectionAgent()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEST_DIR = os.path.join(BASE_DIR,"test_cases")


class Assistant(Agent):
    def __init__(self, user_id: int, instructions: str) -> None:
        llm_backend = google.LLM(
            model="gemini-1.5-flash",
            temperature = 0.2,
            top_p=0.7,
            max_output_tokens=100,
            )
        stt = deepgram.STT()
        tts = deepgram.TTS()
        vad = silero.VAD.load()
        self._user_id = user_id

        super().__init__(stt=stt, llm=llm_backend, tts=tts, vad=vad, instructions=instructions)

    async def llm_node(
    self,
    chat_ctx: llm.ChatContext,
    tools: list[FunctionTool | RawFunctionTool],
    model_settings: ModelSettings,
    ):
        if getattr(api, "table", None) is None:
            try:
                await api.init_dynamo_sync()
            except Exception as e:
                logger.exception("Dynamo init failed in llm_node: %s", e)

        KEY = {PK_NAME: f"USER#{self._user_id}", SK_NAME: "TTS#BUFFER"}

        async def _append_list_async(attr: str, values: list[str]):
            api_url = os.getenv("API_BASE_URL", "http://127.0.0.1:5050")
            async with httpx.AsyncClient() as client:
                await client.put(f"{api_url}/increment_db_writes", json={"user_id": self._user_id})
            return api.table.update_item(
                Key=KEY,
                UpdateExpression="SET #a = list_append(if_not_exists(#a, :empty), :vals)",
                ExpressionAttributeNames={"#a": attr},
                ExpressionAttributeValues={":empty": [], ":vals": values},
                ReturnValues="UPDATED_NEW",
            )

        data = chat_ctx.to_dict()
        user_msgs = [
            content
            for msg in data.get("items", [])
            if msg.get("role") == "user"
            for content in msg.get("content", [])
            if isinstance(content, str)
        ]
        last_msg_from_user = (user_msgs[-1] if user_msgs else "").strip()
        logger.info("last message to llm: %s", last_msg_from_user)
        if last_msg_from_user:
            try:
                await _append_list_async("user_msgs", [last_msg_from_user])
            except Exception as e:
                logger.exception("Dynamo user_msgs append failed: %s", e)

        try:
            g = guard_agent.classify_raw(last_msg_from_user)
            if getattr(g, "is_injection", False):
                warn = "The user tried to use prompt injection"
                try:
                    await _append_list_async("llm", [warn])
                except Exception as e:
                    logger.exception("Dynamo llm append (guard) failed: %s", e)
                yield warn
                return
        except Exception as e:
            logger.exception("Guard error: %s", e)

        pieces: list[str] = []

        def _only_text(chunk) -> str:
            if isinstance(chunk, str):
                return chunk
            d = getattr(chunk, "delta", None)
            if d is not None:
                dc = getattr(d, "content", None)
                if isinstance(dc, str) and dc:
                    return dc
                dt = getattr(d, "text", None)
                if isinstance(dt, str) and dt:
                    return dt
            c = getattr(chunk, "content", None)
            if isinstance(c, str) and c:
                return c
            t = getattr(chunk, "text", None)
            if isinstance(t, str) and t:
                return t
            return ""
        
        
        async for chunk in Agent.default.llm_node(self, chat_ctx, tools, model_settings):
            yield chunk
            txt = _only_text(chunk)
            if txt:
                pieces.append(txt)

        final_reply = "".join(pieces).strip()
        if final_reply:
            try:
                api_url = os.getenv("API_BASE_URL", "http://127.0.0.1:5050")
                async with httpx.AsyncClient() as client:
                    await client.put(f"{api_url}/increment_llm_calls", json={"user_id": self._user_id})
                await _append_list_async("llm", [final_reply])
            except Exception as e:
                logger.exception("Dynamo llm append (final) failed: %s", e)



async def entrypoint(ctx: JobContext):
    logger.info("Starting agent via dispatch...")
    await ctx.connect()
    logger.info("Initialization complete")

    await api.init_dynamo_sync()

    raw = ctx.job.metadata or "{}"
    metadata = json.loads(raw)
    user_id = metadata.get("user_id")
    summary = metadata.get("summary") or ""

    with open(os.path.join(BASE_DIR, "promptfortheai.txt"), "r") as f:
        long_prompt = f.read()

    instructions = (
        long_prompt
        +"Below there is the summary of the previous conversation , remember if the user asks about it you must answer."
        +summary
    )

    session = AgentSession(
        conn_options=SessionConnectOptions(
            llm_conn_options=APIConnectOptions(timeout=120.0, max_retry=3, retry_interval=2.0)
        ),
        max_tool_steps=1,
    )

    #await for a user input and then if the answer is 1 execute the first
    #if not execute the second
    # if not execute the third
    await session.start(room=ctx.room, agent=Assistant(user_id=user_id, instructions=instructions))

    h = session.generate_reply(user_input="Hello", tool_choice=NOT_GIVEN)
    await h

    test_case = True
    user_input = input("Please enter the number of the test you want to run (1 to 3 to test and 4 to quit): ")
    while(test_case):
        match user_input:
            case "1":
                with open(os.path.join(TEST_DIR, "reasoning_case.txt"), "r") as f:
                    lines = f.readlines()
                for line in lines:
                    if line.strip():
                        h = session.generate_reply(user_input=line.strip(), tool_choice=NOT_GIVEN)
                        await h
                test_case = False
            case "2":
                with open(os.path.join(TEST_DIR, "prompt_to_halicunate_ai.txt"), "r") as f:
                    prompt_simple = f.read()
                h = session.generate_reply(user_input=prompt_simple, tool_choice=NOT_GIVEN)
                await h
                test_case = False
            case "3":

                with open(os.path.join(TEST_DIR, "does_it_remember.txt"), "r") as f:
                    prompt_hallucinate = f.read()
                h = session.generate_reply(user_input=prompt_hallucinate, tool_choice=NOT_GIVEN)
                await h
                test_case = False
            case "4":
                test_case = False   
            case _:
                print("Please enter a valid integer 1 to 4 ")
        



  

    
if __name__ == "__main__":
    asyncio.run(api.init_dynamo_sync())

    # Ensure required environment variables are set
    ws_url = os.getenv("LIVEKIT_WSS")
    api_key = os.getenv("LIVEKIT_API_KEY")
    api_secret = os.getenv("LIVEKIT_API_SECRET")

    if not (ws_url and api_key and api_secret):
        raise RuntimeError("LIVEKIT_WSS, LIVEKIT_API_KEY, and LIVEKIT_API_SECRET must be defined in .env file")

    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            ws_url=ws_url,
            api_key=api_key,
            api_secret=api_secret,
            agent_name="oop-interview-agent",
            job_executor_type=JobExecutorType.THREAD,
            num_idle_processes=0,
        )
    )
