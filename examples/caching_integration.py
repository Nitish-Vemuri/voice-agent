"""
Example: Integrating prompt caching into main.py

This shows how to update your main application to use the cached LLM service.
Copy the relevant code snippet into your main.py file.
"""

from app.services.llm_cached import generate_response, generate_response_with_cache, conversation_cache, client
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# OPTION 1: Drop-in replacement (minimal changes)
# ============================================================================
async def example_option1(user_input: str, conversation_context: list):
    """
    Just update the import - everything else stays the same.
    
    Change:
        from app.services.llm import generate_response
    To:
        from app.services.llm_cached import generate_response
    """
    # Rest of your code stays exactly the same
    response_text = await generate_response(user_input, context=conversation_context)
    return response_text


# ============================================================================
# OPTION 2: Enhanced version with cache monitoring (RECOMMENDED)
# ============================================================================
async def example_option2(user_input: str, conversation_context: list):
    """
    Get response with cache statistics for monitoring.
    """
    # In your endpoint handler
    response_result = await generate_response_with_cache(
        user_input,
        context=conversation_context
    )
    
    # Extract response and log cache stats
    response_text = response_result["text"]
    cache_info = response_result["cache_info"]
    
    logger.info(f"LLM response generated")
    logger.info(f"Cache stats: {cache_info}")
    logger.info(f"Model used: {response_result['model']}")
    
    # Calculate cache efficiency
    if cache_info["total_tokens"] > 0:
        cache_rate = (cache_info["cache_read_tokens"] / cache_info["total_tokens"]) * 100
        logger.info(f"Cache hit rate: {cache_rate:.1f}%")
    
    return response_text


# ============================================================================
# OPTION 3: Using ConversationCache for maximum control
# ============================================================================
async def example_option3(call_sid: str, user_input: str, conversation_context: list):
    """
    Use ConversationCache manager for optimized message building.
    """
    # Build optimized message array
    messages = conversation_cache.get_messages(
        session_id=call_sid,
        user_input=user_input,
        context=conversation_context
    )
    
    # Make API call with caching
    response = await client.chat.completions.create(
        model="gpt-4-turbo-preview",
        messages=messages,
        max_tokens=150,
        temperature=0.7
    )
    
    response_text = response.choices[0].message.content
    return response_text


# ============================================================================
# COMPLETE INTEGRATION EXAMPLE FOR main.py
# ============================================================================
async def handle_voice_call_with_caching(request, conversation_context):
    """
    Complete example showing how to integrate caching into your existing
    handle_voice_call() function in main.py.
    
    Replace the LLM section in your handle_voice_call() with this code.
    """
    # ... (previous code for STT, etc.)
    
    # Get user input from request
    user_input = "example user input"  # Replace with actual user input
    
    # OLD CODE (before caching):
    # from app.services.llm import generate_response
    # response_text = await generate_response(user_input, context=conversation_context)
    
    # NEW CODE (with caching):
    result = await generate_response_with_cache(
        user_input,
        context=conversation_context
    )
    
    response_text = result["text"]
    
    # Optional: Log cache performance
    cache_info = result["cache_info"]
    logger.info(
        f"LLM latency optimized - "
        f"Cache tokens: {cache_info.get('cache_read_tokens', 0)}, "
        f"Total tokens: {cache_info.get('total_tokens', 0)}"
    )
    
    # ... (rest of code for TTS, etc.)
    
    return response_text


# ============================================================================
# QUICK REFERENCE: What to change in main.py
# ============================================================================
"""
STEP 1: Update import at the top of main.py
----------------------------------------------
FROM:
    from app.services.llm import generate_response

TO (option A - simple):
    from app.services.llm_cached import generate_response

TO (option B - with stats):
    from app.services.llm_cached import generate_response_with_cache


STEP 2: Update the function call in handle_voice_call()
-------------------------------------------------------
FROM:
    response_text = await generate_response(
        user_input,
        context=conversation_context
    )

TO (option A - simple):
    response_text = await generate_response(
        user_input,
        context=conversation_context
    )
    # No change needed! Just the import changes.

TO (option B - with stats):
    result = await generate_response_with_cache(
        user_input,
        context=conversation_context
    )
    response_text = result["text"]
    logger.info(f"Cache: {result['cache_info']}")


That's it! Caching is now enabled.
"""
