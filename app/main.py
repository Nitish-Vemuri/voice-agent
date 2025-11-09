from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, Dict, List
import logging
import base64
from datetime import datetime
import json

# Import our modules
from app.services.transcription import transcribe_audio
from app.services.llm import generate_response
from app.services.tts import synthesize_speech
from app.services.twilio_service import send_audio_to_caller
from app.config import Settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="Voice Agent API")
settings = Settings()

# Import Twilio webhook router
from app.routes.twilio_webhook import router as twilio_router
app.include_router(twilio_router)

# Simple in-memory session store (replace with proper DB in production)
call_sessions: Dict[str, dict] = {}

class ConversationTurn(BaseModel):
    """Model for a single conversation turn"""
    role: str
    content: str
    timestamp: str

class VoiceCallRequest(BaseModel):
    """Request model for voice call webhook"""
    call_sid: str
    audio_data: Optional[str] = None  # Base64 encoded audio
    text_input: Optional[str] = None  # For testing without audio
    sample_rate: Optional[int] = 16000  # Audio sample rate
    encoding: Optional[str] = "wav"  # Audio encoding format

@app.post("/voice-call")
async def handle_voice_call(request: VoiceCallRequest, background_tasks: BackgroundTasks):
    """
    Main webhook endpoint for handling voice calls.
    Handles real-time voice interactions with proper audio processing.
    
    Flow:
    1. Receive audio/text input
    2. Transcribe if audio received
    3. Process with LLM
    4. Convert response to speech
    5. Send response audio back to caller
    """
    try:
        # Initialize or get session context
        session = call_sessions.get(request.call_sid, {
            "call_sid": request.call_sid,
            "start_time": datetime.now().isoformat(),
            "conversation_history": [],
            "audio_settings": {
                "sample_rate": request.sample_rate,
                "encoding": request.encoding
            }
        })
        
        # Process user input
        user_input = ""
        if request.audio_data:
            try:
                # Decode base64 audio
                audio_bytes = base64.b64decode(request.audio_data)
                # Transcribe audio to text with audio settings
                user_input = await transcribe_audio(
                    audio_bytes,
                    sample_rate=session["audio_settings"]["sample_rate"],
                    encoding=session["audio_settings"]["encoding"]
                )
                logger.info(f"Successfully transcribed audio input: {user_input[:100]}...")
            except Exception as e:
                logger.error(f"Audio transcription error: {str(e)}")
                raise HTTPException(status_code=400, detail="Audio transcription failed")
        elif request.text_input:
            user_input = request.text_input.strip()
            if not user_input:
                raise HTTPException(status_code=400, detail="Empty text input provided")
        else:
            raise HTTPException(status_code=400, detail="No input provided")

        # Generate response using LLM with conversation context
        conversation_context = [
            ConversationTurn(**turn) for turn in session["conversation_history"]
        ]
        response_text = await generate_response(
            user_input,
            context=conversation_context
        )
        
        # Update conversation history
        current_time = datetime.now().isoformat()
        new_turns = [
            ConversationTurn(
                role="user",
                content=user_input,
                timestamp=current_time
            ),
            ConversationTurn(
                role="assistant",
                content=response_text,
                timestamp=current_time
            )
        ]
        
        session["conversation_history"].extend([turn.dict() for turn in new_turns])
        
        # Limit conversation history to last N turns to prevent context overflow
        max_turns = settings.MAX_CONVERSATION_TURNS
        if len(session["conversation_history"]) > max_turns * 2:  # *2 because each turn has user+assistant
            session["conversation_history"] = session["conversation_history"][-max_turns * 2:]
        
        # Store updated session
        call_sessions[request.call_sid] = session
        
        # Convert response to speech
        audio_response = await synthesize_speech(
            response_text,
            sample_rate=session["audio_settings"]["sample_rate"]
        )
        
        # Send audio in background to prevent blocking
        background_tasks.add_task(
            send_audio_to_caller,
            audio_response,
            request.call_sid,
            session["audio_settings"]
        )
        
        return {
            "status": "success",
            "call_sid": request.call_sid,
            "response": {
                "text": response_text,
                "timestamp": current_time,
                "conversation_turns": len(session["conversation_history"]) // 2
            }
        }
        
    except Exception as e:
        logger.error(f"Error processing voice call: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
