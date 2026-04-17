# Day 10: WebSockets And Streaming Responses

## What You Will Learn

- How to stream incremental responses to clients
- How to create a WebSocket endpoint
- How to think about real-time user experience in AI apps
- Why streaming makes AI products feel faster

## Concepts

- `StreamingResponse`
- Async generators
- WebSocket connections
- Connection managers
- Token-style streaming

## Why This Matters In GenAI

Chat products often stream tokens instead of waiting for full completions. This reduces perceived latency and improves UX. WebSockets can also support interactive collaboration or live prompt playgrounds.

## Run It

```bash
cd Day-10-WebSockets-Streaming
uvicorn main:app --reload
```

## Endpoints To Try

- `GET /stream/chat?prompt=Explain%20RAG`
- WebSocket: `ws://127.0.0.1:8000/ws/chat`

## Bonus

Send tokens as Server-Sent Events instead of plain text chunks.

