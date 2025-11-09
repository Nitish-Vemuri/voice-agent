import asyncio
import aiohttp
import base64
import json
from pathlib import Path

async def test_voice_call(audio_file_path=None, text_input=None):
    """Test the voice call endpoint with either audio or text input"""
    url = "http://localhost:8000/voice-call"
    
    # Prepare request data
    data = {
        "call_sid": "CA_test_call_123",  # Simulated call SID
        "sample_rate": 16000,
        "encoding": "wav"
    }
    
    if audio_file_path:
        # Read and encode audio file
        with open(audio_file_path, "rb") as audio_file:
            audio_bytes = audio_file.read()
            data["audio_data"] = base64.b64encode(audio_bytes).decode()
    elif text_input:
        # Use text input instead of audio
        data["text_input"] = text_input
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.post(url, json=data) as response:
                result = await response.json()
                print("\nResponse:", json.dumps(result, indent=2))
                return result
        except Exception as e:
            print(f"Error: {str(e)}")
            return None

async def run_conversation_test():
    """Run a series of test messages"""
    # Test with text input
    print("\nTesting with text input...")
    await test_voice_call(text_input="Hello, how are you today?")
    
    # Test with audio input (if you have a test audio file)
    # Uncomment and modify path if testing with audio
    # print("\nTesting with audio input...")
    # audio_path = "path/to/your/test.wav"
    # if Path(audio_path).exists():
    #     await test_voice_call(audio_file_path=audio_path)

if __name__ == "__main__":
    asyncio.run(run_conversation_test())