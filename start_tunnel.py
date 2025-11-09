from pyngrok import ngrok
import time
from app.config import get_settings

# Get settings which includes NGROK_AUTH_TOKEN
settings = get_settings()

if not settings.NGROK_AUTH_TOKEN:
    raise ValueError("NGROK_AUTH_TOKEN not found in .env file")

# Set the auth token from settings
ngrok.set_auth_token(settings.NGROK_AUTH_TOKEN)

# Start ngrok
# Using port 8000 which is uvicorn's default
public_url = ngrok.connect(8000)
print(f"\nTwilio Webhook URL: {public_url.public_url}/twilio/voice")
print("\nKeep this script running while testing...")
print("Press Ctrl+C to stop")

# Keep the tunnel open
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\nShutting down ngrok tunnel...")
    ngrok.kill()