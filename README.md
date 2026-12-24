# StreamMind API

**A conversational AI backend built with FastAPI, LangGraph, and OpenRouter, featuring real-time response streaming and thread-based conversation memory.**

## Overview

StreamMind API is a Python-based backend for an AI chatbot. It uses LangGraph to manage conversational state, OpenRouter to interact with large language models, and FastAPI to expose chat functionality through HTTP endpoints.

The API streams AI-generated responses to clients in real time using **Server-Sent Events (SSE)**, allowing applications to display responses as they are generated rather than waiting for the complete answer.

## Features

- **AI-Powered Conversations:** Integrates with LLMs through OpenRouter.
- **Real-Time Streaming:** Streams generated responses incrementally using SSE.
- **Conversation Memory:** Maintains conversation history using LangGraph's `InMemorySaver`.
- **Thread-Based Conversations:** Uses unique thread IDs to keep conversations separate.
- **REST API:** Provides a FastAPI endpoint for sending messages.
- **CORS Support:** Configured to communicate with a frontend application.
- **Environment Variables:** Keeps API credentials outside the source code.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| FastAPI | API development |
| LangGraph | Conversation workflow and state management |
| LangChain | LLM integration |
| OpenRouter | Access to language models |
| Pydantic | Request data validation |
| SSE | Real-time response streaming |
| Uvicorn | ASGI server |

## Project Structure

```text
streammind-api/
│
├── main.py
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/streammind-api.git
```

```bash
cd streammind-api
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

On Linux/macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
OPENROUTER_API_KEY=your_openrouter_api_key
```

Get your API key from [OpenRouter](https://openrouter.ai/).

### 5. Run the backend

```bash
uvicorn main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

FastAPI interactive documentation:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

### GET `/`

Checks whether the backend is running.

**Example response:**

```json
{
  "status": "Chatbot API running"
}
```

### POST `/chat`

Sends a message to the AI model and streams the generated response.

**Request body:**

```json
{
  "message": "Explain LangGraph in simple terms",
  "thread_id": "unique-conversation-id"
}
```

**Request headers:**

```http
Content-Type: application/json
Accept: text/event-stream
```

**Streaming response example:**

```text
data: {"token": "LangGraph"}

data: {"token": " is"}

data: {"token": " a framework"}

data: {"done": true}
```

Each response chunk is delivered as an SSE event.

## How It Works

The backend follows this workflow:

1. A client sends a message and a unique `thread_id` to the `/chat` endpoint.
2. FastAPI receives and validates the request.
3. LangGraph loads the conversation state associated with that thread.
4. The user's message is added to the conversation history.
5. The graph node sends the conversation messages to the selected LLM through OpenRouter.
6. The model generates a response incrementally.
7. LangGraph streams the generated message chunks.
8. FastAPI converts the chunks into SSE events and sends them to the client.
9. The conversation state is saved through the configured checkpointer.

## Conversation Memory

StreamMind uses LangGraph's `InMemorySaver` to maintain conversation state.

Each conversation is identified by a unique `thread_id`.

For example:

- `thread-001` maintains its own conversation.
- `thread-002` maintains a separate conversation.

This allows multiple conversations to maintain independent message histories.

**Note:** `InMemorySaver` stores checkpoints in RAM. Conversation memory is lost when the backend process restarts. Persistent database-backed storage can be added for production deployments.

## Response Streaming: SSE

Instead of waiting for the entire AI response, StreamMind sends generated content in smaller chunks.

It uses Server-Sent Events (SSE), a communication mechanism that allows the server to continuously send updates to a client over an HTTP connection.

This provides:

- Faster perceived response time.
- Incremental AI output.
- A better conversational experience.
- Simple integration with frontend applications.

## Future Improvements

- Persistent conversation storage using PostgreSQL.
- User authentication and conversation ownership.
- Async streaming with LangGraph.
- Improved exception handling and logging.
- Rate limiting and API security.
- Conversation management endpoints.
- Support for multiple LLM providers.
