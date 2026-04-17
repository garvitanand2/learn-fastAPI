import asyncio

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse


app = FastAPI(title="Day 10 - WebSockets and Streaming")


class ConnectionManager:
    def __init__(self) -> None:
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)


manager = ConnectionManager()


async def fake_token_stream(prompt: str):
    words = f"Streaming answer for: {prompt}".split()
    for word in words:
        await asyncio.sleep(0.15)
        yield f"{word} ".encode("utf-8")


@app.get("/stream/chat")
async def stream_chat(prompt: str) -> StreamingResponse:
    # Streaming is common in chat UX because partial output feels much faster.
    return StreamingResponse(fake_token_stream(prompt), media_type="text/plain")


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

