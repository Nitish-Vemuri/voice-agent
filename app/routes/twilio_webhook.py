from fastapi import APIRouter, Request, Response
from twilio.twiml.voice_response import VoiceResponse
from app.services.llm import generate_response
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/twilio/voice")
async def handle_incoming_call(request: Request) -> Response:
    """Handle incoming Twilio voice calls"""
    try:
        logger.info("Received incoming call")
        form_data = await request.form()
        logger.info(f"Call SID: {form_data.get('CallSid')}")
        
        response = VoiceResponse()
        # Add a simple welcome message
        response.say("Welcome to your AI voice agent. How can I help you today?")
        
        # Gather the caller's speech input
        gather = response.gather(
            input='speech',
            action='/twilio/handle-speech',
            language='en-US',
            speechTimeout='auto'
        )
        
        # Add a message if no input is received
        response.say("I didn't catch that. Please try again.")
        return Response(content=str(response), media_type="application/xml")
        
    except Exception as e:
        logger.error(f"Error in handle_incoming_call: {str(e)}")
        # Create a safe response even if there's an error
        error_response = VoiceResponse()
        error_response.say("I apologize, but I'm having trouble processing your call. Please try again later.")
        return Response(content=str(error_response), media_type="application/xml")

@router.post("/twilio/handle-speech")
async def handle_speech(request: Request) -> Response:
    """Handle speech input from the caller"""
    try:
        logger.info("Received speech input")
        form_data = await request.form()
        user_input = form_data.get('SpeechResult')
        logger.info(f"Speech Result: {user_input}")
        
        if not user_input:
            response = VoiceResponse()
            response.say("I didn't catch that. Could you please repeat?")
            gather = response.gather(
                input='speech',
                action='/twilio/handle-speech',
                language='en-US',
                speechTimeout='auto'
            )
            return Response(content=str(response), media_type="application/xml")
        
        # Generate AI response using our LLM service
        ai_response = await generate_response(user_input)
        logger.info(f"AI Response: {ai_response}")
        
        # Create Twilio response
        response = VoiceResponse()
        response.say(ai_response)
        
        # Gather next input for continuous conversation
        gather = response.gather(
            input='speech',
            action='/twilio/handle-speech',
            language='en-US',
            speechTimeout='auto'
        )
        
        return Response(content=str(response), media_type="application/xml")
        
    except Exception as e:
        logger.error(f"Error in handle_speech: {str(e)}")
        error_response = VoiceResponse()
        error_response.say("I apologize, but I'm having trouble processing your speech. Please try again later.")
        return Response(content=str(error_response), media_type="application/xml")
