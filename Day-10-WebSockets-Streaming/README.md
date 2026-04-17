# Day 10: WebSockets And Streaming Responses

## What You Will Learn

- How to stream incremental responses to clients
- How to create WebSocket endpoints for real-time communication
- How to manage active WebSocket connections
- Why streaming makes AI products feel faster

## Concepts

- `StreamingResponse` with async generators
- WebSocket endpoints and connection lifecycle
- Connection managers for tracking active clients
- Token-by-token streaming (like ChatGPT)
- Two-way real-time communication

## Why This Matters In GenAI

Chat products often stream tokens instead of waiting for full completions. This reduces perceived latency and improves UX. WebSockets can also support interactive collaboration or live prompt playgrounds.

## Code Walkthrough

### Streaming Response

```python
async def fake_token_stream(prompt: str):
    words = f"Streaming answer for: {prompt}".split()
    for word in words:
        await asyncio.sleep(0.15)  # Simulate token latency
        yield f"{word} ".encode("utf-8")
```

An async generator that yields chunks of text. Each `yield` sends a chunk to the client. `asyncio.sleep` simulates the time it takes to generate each token.

### WebSocket Connection Manager

```python
class ConnectionManager:
    def __init__(self) -> None:
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
```

Manages a list of active WebSocket connections. On connect, the manager accepts the connection and adds it to the list. On disconnect, it removes it.

### WebSocket Route

```python
@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket) -> None:
    await manager.connect(websocket)
    try:
        while True:
            message = await websocket.receive_text()
            for word in f"Echoing AI response for: {message}".split():
                await asyncio.sleep(0.12)
                await websocket.send_text(word)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
```

- `await manager.connect(websocket)` accepts the connection
- `await websocket.receive_text()` waits for the client to send a message
- `await websocket.send_text(word)` sends each word back to the client
- On `WebSocketDisconnect`, clean up the connection

---

## API Endpoints

### `GET /stream/chat`

**What it does:** Returns a streaming response that yields tokens word-by-word. The client receives chunks incrementally, creating a typing effect.

**Query parameter:** `prompt` — the user's question

**Example request:**
```
GET /stream/chat?prompt=Explain+RAG
```

**Response (text/plain stream):**
```
Streaming answer for: Explain RAG 
```

(Each word appears with ~150ms delay, simulating real token latency)

---

### WebSocket `/ws/chat`

**What it does:** Opens a bidirectional WebSocket connection. The client sends a message, and the server streams a response word-by-word.

**Connection flow:**
1. Client connects: `ws://localhost:8000/ws/chat`
2. Client sends: `"What is FastAPI?"`
3. Server streams back: `"Echoing"` → `"AI"` → `"response"` → `"for:"` → `"What"` → ... (each word with ~120ms delay)

**WebSocket testing with wscat:**
```bash
# Install wscat: npm install -g wscat
wscat -c ws://localhost:8000/ws/chat

# Type your message and press Enter
# You'll see the response stream in word chunks
```

---

## Run It

```bash
cd Day-10-WebSockets-Streaming
uvicorn main:app --reload
```

## Testing

### Streaming endpoint:
```bash
curl "http://localhost:8000/stream/chat?prompt=Hello%20FastAPI"
```

You'll see the response trickle in word by word.

### WebSocket endpoint:

Using `wscat`:
```bash
wscat -c ws://localhost:8000/ws/chat
> What is async programming?
< Echoing
< AI
< response
...
```

## Bonus

Send tokens as Server-Sent Events (SSE) instead of plain text chunks on the streaming endpoint.
