import openai
from app.config import get_settings

settings = get_settings()
openai.api_key = settings.OPENAI_API_KEY

async def synthesize_speech(text: str, sample_rate: int = 16000) -> bytes:
    """
    Convert text to speech using OpenAI's TTS API
    """
    try:
        response = await openai.audio.speech.create(
            model="tts-1",
            voice="alloy",
            input=text
        )
        
        # Get the audio data
        audio_data = response.content
        
        return audio_data
    except Exception as e:
        raise Exception(f"Speech synthesis failed: {str(e)}")
