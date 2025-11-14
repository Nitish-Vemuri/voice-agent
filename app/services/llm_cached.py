"""
Enhanced LLM service with explicit prompt caching support.

This uses OpenAI's Prompt Caching feature (available in newer API versions)
to reduce latency and costs by caching system prompts and conversation history.

Key benefits:
- 50% cost reduction on cached tokens
- ~80% latency reduction for cached portions
- Automatic cache TTL of 5-10 minutes

Usage:
- Replace imports in main.py to use this module instead of llm.py
"""

from openai import AsyncOpenAI
from typing import List, Optional, Dict
from app.config import get_settings
import logging

settings = get_settings()
client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
logger = logging.getLogger(__name__)

# System prompt that will be cached
SYSTEM_PROMPT = """You are a helpful AI voice assistant. Keep responses clear and concise.
Be conversational and natural. Provide helpful, accurate information while maintaining 
a friendly tone suitable for voice interactions."""


async def generate_response_with_cache(
    user_input: str,
    context: List[dict] = None,
    system_prompt: str = SYSTEM_PROMPT
) -> Dict[str, any]:
    """
    Generate response with explicit prompt caching.
    
    This version uses cache_control headers to explicitly mark cacheable content.
    
    Args:
        user_input: Current user message
        context: Previous conversation turns
        system_prompt: System instruction (cached)
        
    Returns:
        Dict with response text and cache usage statistics
    """
    try:
        messages = []
        
        # Mark system message for caching using cache_control
        # This is the newest OpenAI caching approach
        messages.append({
            "role": "system",
            "content": system_prompt,
            # Mark this message for caching
            "cache_control": {"type": "ephemeral"}
        })
        
        # Add conversation context - also mark for caching
        if context:
            for i, turn in enumerate(context):
                msg = {
                    "role": turn.role,
                    "content": turn.content
                }
                # Cache the last stable portion of conversation history
                # Don't cache the very last turn to allow for variations
                if i < len(context) - 1:
                    msg["cache_control"] = {"type": "ephemeral"}
                messages.append(msg)
        
        # Add current user input (never cached - always fresh)
        messages.append({
            "role": "user",
            "content": user_input
        })
        
        # Generate response
        response = await client.chat.completions.create(
            model="gpt-4-turbo-preview",  # or gpt-4, gpt-3.5-turbo
            messages=messages,
            max_tokens=150,
            temperature=0.7
        )
        
        # Extract cache usage info from response
        usage = response.usage
        cache_info = {
            "cache_creation_tokens": getattr(usage, 'prompt_tokens_details', {}).get('cached_tokens', 0) if hasattr(usage, 'prompt_tokens_details') else 0,
            "cache_read_tokens": getattr(usage, 'prompt_tokens_details', {}).get('cached_tokens', 0) if hasattr(usage, 'prompt_tokens_details') else 0,
            "total_tokens": usage.total_tokens if usage else 0
        }
        
        logger.info(f"Cache stats: {cache_info}")
        
        return {
            "text": response.choices[0].message.content,
            "cache_info": cache_info,
            "model": response.model
        }
        
    except Exception as e:
        logger.error(f"LLM with cache failed: {str(e)}")
        raise Exception(f"LLM response generation failed: {str(e)}")


async def generate_response(
    user_input: str,
    context: List[dict] = None
) -> str:
    """
    Backward-compatible wrapper that returns just the text response.
    """
    result = await generate_response_with_cache(user_input, context)
    return result["text"]


# Alternative: Simplified caching with message deduplication
class ConversationCache:
    """
    Manages conversation caching by maintaining stable message arrays.
    """
    def __init__(self, max_history: int = 10):
        self.max_history = max_history
        self._cache = {}
    
    def get_messages(
        self,
        session_id: str,
        user_input: str,
        context: List[dict] = None,
        system_prompt: str = SYSTEM_PROMPT
    ) -> List[dict]:
        """
        Build message array optimized for caching.
        
        Strategy:
        1. Keep system prompt stable (always cached)
        2. Maintain stable conversation history
        3. Only newest user message is uncached
        """
        messages = [
            {
                "role": "system",
                "content": system_prompt,
                "cache_control": {"type": "ephemeral"}
            }
        ]
        
        if context:
            # Limit context to prevent cache bloat
            recent_context = context[-self.max_history:] if len(context) > self.max_history else context
            
            for turn in recent_context:
                messages.append({
                    "role": turn.role,
                    "content": turn.content,
                    "cache_control": {"type": "ephemeral"}
                })
        
        # Current input - not cached
        messages.append({
            "role": "user",
            "content": user_input
        })
        
        return messages


# Global cache instance
conversation_cache = ConversationCache(max_history=10)
