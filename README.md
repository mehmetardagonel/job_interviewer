# LiveKit AI Agent Application

A real-time AI voice agent application built with LiveKit, featuring advanced prompt injection protection, multi-modal AI capabilities, and seamless cloud integration.

## Table of Contents

- [Overview](#overview)
- [Technology Stack](#technology-stack)
- [Core Features](#core-features)
- [Security Features](#security-features)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Documentation](#api-documentation)

## Overview

This application provides a real-time conversational AI agent with voice capabilities, powered by Google Gemini, LiveKit for real-time communications, and AWS DynamoDB for persistent storage. The system includes robust security measures against prompt injection attacks and provides seamless voice-to-voice interaction.

## Technology Stack

### Core Languages & Frameworks

| Technology | Version | Purpose |
|------------|---------|---------|
| **Python** | 3.x | Backend runtime |
| **Flask** | 3.1.1 | Web application framework |
| **JavaScript (ES6+)** | - | Frontend client |
| **HTML5/CSS3** | - | UI markup & styling |

### Real-Time Communication

| Technology | Version | Purpose |
|------------|---------|---------|
| **LiveKit** | 1.0.12 | Real-time video/audio infrastructure |
| **livekit-api** | 1.0.5 | LiveKit API client |
| **livekit-agents** | 1.2.3 | AI agent framework |
| **WebSockets** | 15.0.1 | Real-time bidirectional communication |

### AI & Machine Learning

#### Large Language Models

| Service | Model | Purpose |
|---------|-------|---------|
| **Google Gemini** | gemini-1.5-flash | Primary conversational AI |
| **Google Gemini** | gemini-2.5-flash | Conversation summarization |
| **DeepSeek** | deepseek-chat-v3.1 | Prompt injection detection |
| **OpenAI SDK** | 1.99.9 | LLM client interface |

#### Speech Services

| Technology | Version | Purpose |
|------------|---------|---------|
| **Deepgram** | 1.2.3 | Speech-to-Text (STT) & Text-to-Speech (TTS) |
| **Google Cloud Speech** | 2.33.0 | Alternative STT engine |
| **Google Cloud TTS** | 2.27.0 | Alternative TTS engine |
| **Silero VAD** | 1.2.3 | Voice Activity Detection |

#### ML Frameworks & NLP

| Technology | Version | Purpose |
|------------|---------|---------|
| **PyTorch** | 2.8.0 | Deep learning framework |
| **Transformers** | 4.55.2 | Hugging Face transformer models |
| **Tokenizers** | 0.21.4 | Fast text tokenization |
| **ONNX Runtime** | 1.22.1 | Optimized model inference |
| **NumPy** | 2.3.2 | Numerical computing |

### Cloud Services & Infrastructure

#### AWS Services

| Service | Purpose | Configuration |
|---------|---------|---------------|
| **DynamoDB** | NoSQL database for user data & conversation history | Table: Configurable via `DDB_TABLE_NAME` |
| **STS** | Cross-account IAM role assumption | Role-based access |
| **boto3** | 1.40.6 | AWS SDK for Python |

**AWS Region**: Configurable via `AWS_REGION` environment variable

**DynamoDB Schema**:
- **Partition Key (PK)**: `ItemHash` - USER#{user_id}
- **Sort Key (SK)**: `ItemRange` - TTS#BUFFER
- **Stored Data**: User messages, LLM responses, summaries, timestamps

#### Google Cloud Services

| Service | Version | Purpose |
|---------|---------|---------|
| **Google Cloud Authentication** | 2.40.3 | Service authentication |
| **gRPC** | 1.74.0 | Service-to-service communication |
| **Google API Core** | 2.25.1 | Core Google Cloud utilities |

### Security & Authentication

#### Prompt Injection Protection

**Custom OpenAI Guard Implementation**
- **Detection Engine**: DeepSeek LLM-based classifier
- **Framework**: Pydantic 2.11.7 for data validation
- **Detection Categories**:
  - System Override Attempts
  - Jailbreak Attempts
  - Policy Evasion
  - Prompt Leak Attempts
  - Data Exfiltration
  - Roleplay Abuse
  - Obfuscation Techniques
  - Code Execution Requests

#### Authentication & Security

| Technology | Version | Purpose |
|------------|---------|---------|
| **PyJWT** | 2.10.1 | JWT token generation & validation |
| **python-dotenv** | 1.1.1 | Environment variable management |
| **Flask Sessions** | - | Secure session management with SECRET_KEY |
| **HTTPS/WSS** | - | Encrypted transport layer |

### Monitoring & Observability

| Technology | Version | Purpose |
|------------|---------|---------|
| **OpenTelemetry** | 1.36.0 | Distributed tracing & metrics |
| **Prometheus** | 0.22.1 | Metrics collection & monitoring |
| **Coloredlogs** | 15.0.1 | Enhanced logging output |

**OpenTelemetry Stack**:
- OTLP exporters (gRPC & HTTP)
- Semantic conventions
- Full instrumentation across services

### Data & Protocols

| Technology | Version | Purpose |
|------------|---------|---------|
| **Protocol Buffers** | 6.31.1 | Binary serialization |
| **gRPC** | 1.74.0 | RPC framework |
| **WebSockets** | 15.0.1 | Real-time communication protocol |
| **httpx** | 0.28.1 | Async HTTP client |
| **aiohttp** | 3.12.15 | Async HTTP server/client |

### Asynchronous Programming

| Technology | Purpose |
|------------|---------|
| **asyncio** | Core async framework |
| **aiosignal** | Async signal handling |
| **nest-asyncio** | Nested async loop support |

### Development & Utilities

| Technology | Version | Purpose |
|------------|---------|---------|
| **Black** | 25.1.0 | Code formatting |
| **MyPy** | - | Static type checking |
| **Beautiful Soup** | 4.13.4 | HTML/XML parsing |
| **tqdm** | 4.67.1 | Progress bars |
| **psutil** | 7.0.0 | System monitoring |

## Core Features

### Real-Time Voice Interaction
- Low-latency voice-to-voice conversation
- Automatic Voice Activity Detection (VAD)
- Multi-provider STT/TTS support (Deepgram, Google Cloud)
- Seamless audio streaming via LiveKit

### AI-Powered Conversations
- Context-aware responses using Google Gemini
- Automatic conversation summarization
- Persistent conversation history in DynamoDB
- Multi-turn dialogue management

### Security & Safety
- **Advanced Prompt Injection Detection**: LLM-based classification system
- **8 Attack Vector Categories**: Comprehensive threat detection
- **Real-time Analysis**: Pre-processing user inputs before LLM interaction
- **Input Validation**: Pydantic-based schema validation
- **Secure Token Management**: JWT-based authentication

### Cloud-Native Architecture
- Scalable AWS infrastructure
- Cross-account IAM role support
- Distributed tracing with OpenTelemetry
- Prometheus metrics for monitoring

## Security Features

### Prompt Injection Defense System

The application implements a sophisticated multi-layered defense against prompt injection attacks:

#### Detection Mechanism
```
User Input → OpenAI Guard (DeepSeek Classifier) → Analysis → Block/Allow
```

#### Protected Attack Vectors

1. **System Override Detection**
   - Identifies attempts to modify system instructions
   - Detects role manipulation attempts

2. **Jailbreak Prevention**
   - Blocks attempts to bypass safety guidelines
   - Detects adversarial prompt patterns

3. **Policy Evasion Detection**
   - Identifies attempts to violate usage policies
   - Catches indirect policy violations

4. **Prompt Leak Protection**
   - Prevents extraction of system prompts
   - Blocks instruction disclosure attempts

5. **Data Exfiltration Prevention**
   - Detects unauthorized data access attempts
   - Prevents sensitive information leakage

6. **Roleplay Abuse Detection**
   - Identifies malicious roleplay scenarios
   - Blocks social engineering attempts

7. **Obfuscation Detection**
   - Detects encoded/hidden malicious content
   - Identifies linguistic tricks and evasion

8. **Code Execution Prevention**
   - Blocks code injection attempts
   - Prevents command execution requests

#### Implementation Details
- **File**: `openai_guard.py`
- **Model**: DeepSeek v3.1 via OpenRouter API
- **Validation**: Pydantic-based JSON schema validation
- **Response Time**: Real-time classification (<500ms)

### Additional Security Measures

- **Environment-Based Secrets**: No hardcoded credentials
- **Session Management**: Flask secure sessions with SECRET_KEY
- **API Authentication**: JWT tokens for LiveKit access
- **Cross-Account Access**: AWS STS role assumption
- **TLS/SSL**: Encrypted WebSocket connections (WSS)

## Architecture

### High-Level Architecture

```
┌─────────────────┐
│  Web Browser    │
│   (Frontend)    │
└────────┬────────┘
         │ HTTPS/WSS
         ▼
┌─────────────────┐      ┌──────────────────┐
│  Flask Server   │◄────►│   LiveKit Cloud  │
│   (Backend)     │      │   (Real-time)    │
└────────┬────────┘      └──────────────────┘
         │
         ├──► AWS DynamoDB (Conversation Storage)
         │
         ├──► Google Gemini (LLM)
         │
         ├──► DeepSeek (Security Guard)
         │
         └──► Deepgram (STT/TTS)
```

### Data Flow

1. **User speaks** → Deepgram STT → Text
2. **Text** → OpenAI Guard → Security Check
3. **If safe** → Google Gemini → AI Response
4. **Response** → Deepgram TTS → Audio
5. **All interactions** → DynamoDB → Persistent Storage

### Agent Execution Model

- **Job Executor**: Thread-based execution
- **Idle Processes**: 0 (on-demand spawning)
- **Connection Timeout**: 120 seconds
- **Retry Policy**: 3 attempts with 2-second intervals

## Prerequisites

### Required Accounts & API Keys

- **LiveKit Account**: API key and secret
- **AWS Account**: Access key, secret, DynamoDB table
- **Google Cloud**: Gemini API access, Cloud Speech/TTS credentials
- **DeepSeek/OpenRouter**: API key for prompt injection detection
- **Deepgram**: API key for STT/TTS

### System Requirements

- Python 3.8 or higher
- 4GB RAM minimum (8GB recommended)
- Internet connection for cloud services

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd livekit_app
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## Configuration

### Environment Variables

Create a `.env` file in the `livekit_app/` directory:

```bash
# LiveKit Configuration
LIVEKIT_HTTP=https://your-livekit-instance.livekit.cloud
LIVEKIT_WSS=wss://your-livekit-instance.livekit.cloud
LIVEKIT_API_KEY=your_livekit_api_key
LIVEKIT_API_SECRET=your_livekit_api_secret

# Flask Configuration
FLASK_SECRET_KEY=your_secure_random_secret_key_here

# AWS Configuration
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_aws_access_key_id
AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key
DDB_TABLE_NAME=your-dynamodb-table-name
ASSUME_ROLE_ARN=arn:aws:iam::YOUR_AWS_ACCOUNT_ID:role/YOUR_ROLE_NAME

# AI Services
DEEPSEEK_API_KEY=your_deepseek_api_key

# Google Cloud (set via gcloud or service account)
# GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
```

### AWS DynamoDB Setup

Create a DynamoDB table with the following schema:

```
Table Name: your-dynamodb-table-name  (configure via DDB_TABLE_NAME env var)
Partition Key (PK): ItemHash (String)
Sort Key (SK): ItemRange (String)
```

## Usage

### Running the Application

```bash
cd livekit_app
python api.py
```

The server will start on `http://localhost:5050`

### Accessing the Interface

Open your browser and navigate to:
```
http://localhost:5050
```

### Using the Voice Agent

1. Click "Connect" to join the LiveKit room
2. Grant microphone permissions when prompted
3. Start speaking to interact with the AI agent
4. The agent will respond in real-time with voice

### Monitoring

- **Logs**: Check console output for detailed logging
- **Metrics**: Prometheus metrics available (if configured)
- **Traces**: OpenTelemetry traces exported to configured backend

## API Documentation

### Endpoints

#### `GET /`
Serves the main application interface

#### `POST /token`
Generates LiveKit access token

**Request Body**:
```json
{
  "room_name": "your-room-name",
  "participant_name": "user-name"
}
```

**Response**:
```json
{
  "token": "jwt_token_here"
}
```

### Agent Functions

The AI agent supports the following functions:

- **get_conversation_summary**: Retrieve summary of past conversations
- **Real-time voice interaction**: Continuous voice-to-voice communication
- **Context management**: Automatic conversation history tracking

## Project Structure

```
livekit_app/
├── api.py                 # Flask web server & LiveKit integration
├── agentt.py             # AI agent orchestration logic
├── openai_guard.py       # Prompt injection detection system
├── promptfortheai.txt    # System prompts & instructions
├── requirements.txt      # Python dependencies
├── templates/
│   └── index.html        # Frontend web interface
└── .env                  # Environment configuration (not in repo)
```

## License

MIT License - See LICENSE file for details

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues and questions, please create an issue in the GitHub repository.

---

**Built with advanced AI safety and real-time communication technologies**
