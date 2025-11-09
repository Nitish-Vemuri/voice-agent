from openai import AsyncOpenAI
from typing import List
from app.config import get_settings

settings = get_settings()
client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

async def generate_response(user_input: str, context: List[dict] = None) -> str:
    """
    Generate response using OpenAI's GPT model
    """
    try:
        messages = []
        
        # Add system message
        messages.append({
            "role": "system",
            "content": "You are a helpful AI voice assistant. Keep responses clear and concise."
        })
        
        # Add conversation context if provided
        if context:
            for turn in context:
                messages.append({
                    "role": turn.role,
                    "content": turn.content
                })
        
        # Add current user input
        messages.append({
            "role": "user",
            "content": user_input
        })
        
        # Generate response
        response = await client.chat.completions.create(
            model="gpt-4",
            messages=messages,
            max_tokens=150,
            temperature=0.7
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        raise Exception(f"LLM response generation failed: {str(e)}")
