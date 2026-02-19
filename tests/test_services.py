from unittest.mock import AsyncMock, patch

import httpx
import pytest

from models import LullabyRequest
from services import (
    LullabyGenerationError,
    _build_prompt,
    generate_lullaby,
)


@pytest.fixture
def sample_request():
    return LullabyRequest(name="Luna", mood="sleepy", language="Spanish", style="poetic")


class TestBuildPrompt:
    """Tests for the prompt builder function."""

    def test_prompt_contains_all_fields(self, sample_request):
        prompt = _build_prompt(sample_request)
        assert "Luna" in prompt
        assert "sleepy" in prompt
        assert "Spanish" in prompt
        assert "poetic" in prompt

    def test_prompt_uses_default_style(self):
        req = LullabyRequest(name="Max", mood="calm", language="English")
        prompt = _build_prompt(req)
        assert "classic" in prompt


class TestGenerateLullaby:
    """Tests for the generate_lullaby service function."""

    @pytest.mark.asyncio
    async def test_successful_generation(self, sample_request):
        mock_response = httpx.Response(
            200, json={"response": "  Duérmete mi Luna  "}
        )
        with patch("services.httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.post.return_value = mock_response
            mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)

            result = await generate_lullaby(sample_request)
            assert result == "Duérmete mi Luna"

    @pytest.mark.asyncio
    async def test_503_retries_then_succeeds(self, sample_request):
        error_response = httpx.Response(503, text="loading")
        ok_response = httpx.Response(200, json={"response": "Sweet dreams"})

        with patch("services.httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.post.side_effect = [error_response, ok_response]
            mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)

            with patch("services.asyncio.sleep", new_callable=AsyncMock):
                result = await generate_lullaby(sample_request)
                assert result == "Sweet dreams"

    @pytest.mark.asyncio
    async def test_timeout_retries_then_fails(self, sample_request):
        with patch("services.httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.post.side_effect = httpx.TimeoutException("timeout")
            mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)

            with patch("services.asyncio.sleep", new_callable=AsyncMock):
                with pytest.raises(LullabyGenerationError, match="timed out"):
                    await generate_lullaby(sample_request)

    @pytest.mark.asyncio
    async def test_503_all_retries_exhausted(self, sample_request):
        error_response = httpx.Response(503, text="still loading")

        with patch("services.httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.post.return_value = error_response
            mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)

            with patch("services.asyncio.sleep", new_callable=AsyncMock):
                with pytest.raises(LullabyGenerationError, match="503"):
                    await generate_lullaby(sample_request)

    @pytest.mark.asyncio
    async def test_unexpected_error_raises(self, sample_request):
        with patch("services.httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.post.side_effect = ConnectionError("refused")
            mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)

            with patch("services.asyncio.sleep", new_callable=AsyncMock):
                with pytest.raises(LullabyGenerationError, match="Failed to generate"):
                    await generate_lullaby(sample_request)
