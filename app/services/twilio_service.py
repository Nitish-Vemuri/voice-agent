from twilio.rest import Client
from app.config import get_settings
import base64

settings = get_settings()
client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)

async def send_audio_to_caller(audio_data: bytes, call_sid: str, audio_settings: dict):
    """
    Send synthesized audio back to the caller
    """
    try:
        # Convert audio to base64
        audio_base64 = base64.b64encode(audio_data).decode('utf-8')
        
        # Send audio to caller using Twilio's Media API
        response = client.calls(call_sid).update(
            twiml=f'<Response><Play>{audio_base64}</Play></Response>'
        )
        
        return response
        
    except Exception as e:
        raise Exception(f"Failed to send audio to caller: {str(e)}")
