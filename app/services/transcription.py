import openai
from app.config import get_settings

settings = get_settings()
openai.api_key = settings.OPENAI_API_KEY

async def transcribe_audio(audio_data: bytes, sample_rate: int = 16000, encoding: str = "wav"):
    """
    Transcribe audio using OpenAI Whisper API
    """
    try:
        response = await openai.audio.transcriptions.create(
            model="whisper-1",
            file=audio_data,
            response_format="text"
        )
        return response.text
    except Exception as e:
        raise Exception(f"Transcription failed: {str(e)}")
