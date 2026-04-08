"""WebSocket handler for voice agent."""

import asyncio
from datetime import datetime
from uuid import uuid4

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from loguru import logger

from api.schemas import SessionInfo

router = APIRouter(tags=["websocket"])


class ConnectionManager:
    """Manage WebSocket connections."""
    
    def __init__(self, max_connections: int = 100) -> None:
        self.max_connections = max_connections
        self._connections: dict[str, WebSocket] = {}
        self._sessions: dict[str, SessionInfo] = {}
    
    @property
    def connection_count(self) -> int:
        return len(self._connections)
    
    async def connect(self, websocket: WebSocket) -> str:
        """Accept a new connection."""
        if self.connection_count >= self.max_connections:
            await websocket.close(code=1013, reason="Max connections reached")
            raise ConnectionError("Max connections reached")
        
        await websocket.accept()
        
        session_id = str(uuid4())[:8]
        self._connections[session_id] = websocket
        self._sessions[session_id] = SessionInfo(
            session_id=session_id,
            connected_at=datetime.now(),
        )
        
        logger.info(f"WebSocket connected: session={session_id}")
        return session_id
    
    def disconnect(self, session_id: str) -> None:
        """Remove a connection."""
        self._connections.pop(session_id, None)
        self._sessions.pop(session_id, None)
        logger.info(f"WebSocket disconnected: session={session_id}")
    
    async def send_bytes(self, session_id: str, data: bytes) -> None:
        """Send binary data to a connection."""
        if websocket := self._connections.get(session_id):
            await websocket.send_bytes(data)
    
    async def send_json(self, session_id: str, data: dict) -> None:
        """Send JSON data to a connection."""
        if websocket := self._connections.get(session_id):
            await websocket.send_json(data)
    
    def get_session(self, session_id: str) -> SessionInfo | None:
        """Get session info."""
        return self._sessions.get(session_id)


# Global connection manager
manager = ConnectionManager()


@router.websocket("/ws/voice-agent")
async def voice_agent_websocket(websocket: WebSocket):
    """Bidirectional audio streaming WebSocket endpoint.
    
    Protocol:
    - Client sends: Raw PCM audio bytes (16kHz, mono, int16)
    - Server sends: Response PCM audio bytes OR JSON messages
    
    JSON messages:
    - {"type": "transcription", "text": "...", "language": "hi"}
    - {"type": "response", "text": "...", "language": "hi"}
    - {"type": "error", "message": "..."}
    """
    session_id = None
    pipeline = None
    
    try:
        session_id = await manager.connect(websocket)
        
        # Initialize pipeline
        from core.pipeline import VoiceAgentPipeline, PipelineConfig
        
        pipeline = VoiceAgentPipeline(
            config=PipelineConfig(),
            session_id=session_id,
        )
        await pipeline.start()
        
        # Send welcome message
        await websocket.send_json({
            "type": "connected",
            "session_id": session_id,
            "message": "Voice agent ready",
        })
        
        # Process audio stream
        async def audio_generator():
            """Generate audio chunks from WebSocket."""
            while True:
                try:
                    data = await websocket.receive_bytes()
                    yield data
                except WebSocketDisconnect:
                    break
        
        # Process and stream responses
        async for response_audio in pipeline.process(audio_generator()):
            await websocket.send_bytes(response_audio)
        
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected: session={session_id}")
    except Exception as e:
        logger.error(f"WebSocket error: session={session_id}, error={e}")
        try:
            await websocket.send_json({
                "type": "error",
                "message": str(e),
            })
        except Exception:
            pass
    finally:
        if pipeline:
            await pipeline.stop()
        if session_id:
            manager.disconnect(session_id)


@router.get("/ws/sessions")
async def list_sessions() -> list[SessionInfo]:
    """List active WebSocket sessions (for debugging)."""
    return list(manager._sessions.values())
