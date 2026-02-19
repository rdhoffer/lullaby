import asyncio
import os

import httpx

from models import LullabyRequest

OLLAMA_API_URL = os.getenv("OLLAMA_API_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma:2b")

MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 2


class LullabyGenerationError(Exception):
    """Raised when lullaby generation fails after all retries."""


def _build_prompt(request: LullabyRequest) -> str:
    """Build the prompt string for the Ollama API."""
    return (
        f"Compose a short, rhyming lullaby in {request.language} "
        f"for a child named {request.name}. "
        f"The lullaby should have a {request.mood} mood and be in a "
        f"{request.style} style. "
        f"It should be 2 to 4 lines long, use gentle and soothing language, "
        f"and be easy to sing to a small child. "
        f"Only return the text of the lullaby, no explanations or titles."
    )


async def generate_lullaby(request: LullabyRequest) -> str:
    """Generate a lullaby using the Ollama API with retry logic.

    Args:
        request: The lullaby request containing name, mood, language, and style.

    Returns:
        The generated lullaby text.

    Raises:
        LullabyGenerationError: If generation fails after all retry attempts.
    """
    prompt = _build_prompt(request)

    for attempt in range(MAX_RETRIES):
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    OLLAMA_API_URL,
                    json={
                        "model": OLLAMA_MODEL,
                        "prompt": prompt,
                        "stream": False,
                    },
                )

                if response.status_code == 200:
                    result = response.json()
                    return result["response"].strip()

                if response.status_code == 503 and attempt < MAX_RETRIES - 1:
                    await asyncio.sleep(RETRY_DELAY_SECONDS)
                    continue

                raise LullabyGenerationError(
                    f"Ollama returned status {response.status_code}: {response.text}"
                )

        except httpx.TimeoutException:
            if attempt < MAX_RETRIES - 1:
                await asyncio.sleep(RETRY_DELAY_SECONDS)
                continue
            raise LullabyGenerationError(
                "Request timed out while waiting for Ollama to respond"
            )
        except LullabyGenerationError:
            raise
        except Exception as e:
            if attempt < MAX_RETRIES - 1:
                await asyncio.sleep(RETRY_DELAY_SECONDS)
                continue
            raise LullabyGenerationError(
                f"Failed to generate lullaby: {e}"
            ) from e

    raise LullabyGenerationError("Failed to generate lullaby after multiple attempts")
