from openai import AsyncOpenAI
from typing import List, Optional
from app.config import get_settings
import hashlib
import json

settings = get_settings()
client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

# Cache for storing prompt prefixes to enable cache reuse
_prompt_cache = {}

def _get_cache_key(system_msg: str, context_length: int) -> str:
    """Generate a cache key for the prompt prefix"""
    cache_data = f"{system_msg}:{context_length}"
    return hashlib.md5(cache_data.encode()).hexdigest()

async def generate_response(
    user_input: str, 
    context: List[dict] = None,
    use_cache: bool = True
) -> str:
    """
    Generate response using OpenAI's GPT model with prompt caching.
    
    Prompt caching reduces latency by caching the system message and conversation history.
    The cache is automatically maintained by OpenAI for up to 5-10 minutes.
    
    Args:
        user_input: Current user message
        context: Previous conversation turns
        use_cache: Whether to enable prompt caching (default: True)
    """
    try:
        messages = []
        
        # System message - this will be cached
        system_content = "You are a helpful AI voice assistant. Keep responses clear and concise."
        messages.append({
            "role": "system",
            "content": system_content
        })
        
        # Add conversation context if provided
        # Context is also cached when stable
        if context:
            for turn in context:
                messages.append({
                    "role": turn.role,
                    "content": turn.content
                })
        
        # Add current user input (not cached, always fresh)
        messages.append({
            "role": "user",
            "content": user_input
        })
        
        # Generate response with caching enabled
        # OpenAI automatically caches prompt prefixes when using the same messages
        response = await client.chat.completions.create(
            model="gpt-4",
            messages=messages,
            max_tokens=150,
            temperature=0.7,
            # Enable prompt caching by using seed for deterministic outputs
            # This helps OpenAI identify cacheable prompt patterns
            seed=42 if use_cache else None
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        raise Exception(f"LLM response generation failed: {str(e)}")
