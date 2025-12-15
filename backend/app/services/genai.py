"""GenAI API client services."""
import openai
import anthropic
import google.generativeai as genai
from typing import Tuple, Optional
import logging

logger = logging.getLogger(__name__)


async def validate_api_key(provider: str, api_key: str) -> Tuple[bool, Optional[str]]:
    """Validate API key with the provider.
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        if provider == "openai":
            client = openai.OpenAI(api_key=api_key)
            # Make a simple test call
            client.models.list()
            return True, None
        elif provider == "anthropic":
            client = anthropic.Anthropic(api_key=api_key)
            # Test with a simple message
            client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=10,
                messages=[{"role": "user", "content": "test"}],
            )
            return True, None
        elif provider == "google":
            genai.configure(api_key=api_key)
            # List models as test
            list(genai.list_models())
            return True, None
        else:
            return False, f"Unsupported provider: {provider}"
    except Exception as e:
        logger.error(f"API key validation failed for {provider}: {e}")
        return False, str(e)


async def call_llm_api(
    provider: str,
    api_key: str,
    prompt: str,
    model: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: int = 2000,
) -> str:
    """Call LLM API and return response text."""
    try:
        if provider == "openai":
            client = openai.OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model=model or "gpt-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content
        elif provider == "anthropic":
            client = anthropic.Anthropic(api_key=api_key)
            response = client.messages.create(
                model=model or "claude-3-opus-20240229",
                max_tokens=max_tokens,
                temperature=temperature,
                messages=[{"role": "user", "content": prompt}],
            )
            return response.content[0].text
        elif provider == "google":
            genai.configure(api_key=api_key)
            model_instance = genai.GenerativeModel(model or "gemini-pro")
            response = model_instance.generate_content(
                prompt,
                generation_config={
                    "temperature": temperature,
                    "max_output_tokens": max_tokens,
                },
            )
            return response.text
        else:
            raise ValueError(f"Unsupported provider: {provider}")
    except Exception as e:
        logger.error(f"LLM API call failed for {provider}: {e}")
        raise


async def call_vision_api(
    provider: str,
    api_key: str,
    prompt: str,
    image_url: str,
    model: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: int = 2000,
) -> str:
    """Call vision/multimodal API and return response text."""
    try:
        if provider == "openai":
            client = openai.OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model=model or "gpt-4o",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": image_url}},
                        ],
                    }
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content
        elif provider == "anthropic":
            client = anthropic.Anthropic(api_key=api_key)
            response = client.messages.create(
                model=model or "claude-3-opus-20240229",
                max_tokens=max_tokens,
                temperature=temperature,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "image", "source": {"type": "url", "url": image_url}},
                            {"type": "text", "text": prompt},
                        ],
                    }
                ],
            )
            return response.content[0].text
        elif provider == "google":
            genai.configure(api_key=api_key)
            model_instance = genai.GenerativeModel(model or "gemini-pro-vision")
            response = model_instance.generate_content(
                [prompt, image_url],
                generation_config={
                    "temperature": temperature,
                    "max_output_tokens": max_tokens,
                },
            )
            return response.text
        else:
            raise ValueError(f"Unsupported provider: {provider}")
    except Exception as e:
        logger.error(f"Vision API call failed for {provider}: {e}")
        raise

