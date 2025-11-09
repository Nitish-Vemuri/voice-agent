# Download the helper library from https://www.twilio.com/docs/python/install
import os
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

# Set environment variables for your credentials
from dotenv import load_dotenv
load_dotenv()

try:
    # Get credentials from environment
    account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    
    if not account_sid or not auth_token:
        raise ValueError("Missing Twilio credentials. Check your .env file")
    
    print("Initializing Twilio client...")
    client = Client(account_sid, auth_token)
    
    print("Attempting to make call...")
    call = client.calls.create(
        url="http://demo.twilio.com/docs/voice.xml",
        to="+12199160586",
        from_="+14642509641"
    )
    
    print(f"Call initiated! Call SID: {call.sid}")
    print(f"Call status: {call.status}")
    
except TwilioRestException as e:
    print(f"Twilio error occurred: {str(e)}")
    print(f"Error code: {e.code}")
    print(f"Error message: {e.msg}")
except Exception as e:
    print(f"An error occurred: {str(e)}")