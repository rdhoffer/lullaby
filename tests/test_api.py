from unittest.mock import AsyncMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from main import app


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


class TestRootEndpoint:
    """Tests for GET /."""

    @pytest.mark.asyncio
    async def test_root_returns_welcome(self, client):
        response = await client.get("/")
        assert response.status_code == 200
        assert response.json() == {"message": "Welcome to Lullaby API"}


class TestHealthEndpoint:
    """Tests for GET /health."""

    @pytest.mark.asyncio
    async def test_health_returns_ok(self, client):
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


class TestLullabyEndpoint:
    """Tests for POST /lullaby."""

    @pytest.mark.asyncio
    async def test_create_lullaby_success(self, client):
        with patch(
            "main.generate_lullaby",
            new_callable=AsyncMock,
            return_value="Duérmete mi niño",
        ):
            response = await client.post(
                "/lullaby",
                json={
                    "name": "Luna",
                    "mood": "sleepy",
                    "language": "Spanish",
                },
            )
            assert response.status_code == 200
            assert response.json() == {"lullaby": "Duérmete mi niño"}

    @pytest.mark.asyncio
    async def test_create_lullaby_service_error(self, client):
        from services import LullabyGenerationError

        with patch(
            "main.generate_lullaby",
            new_callable=AsyncMock,
            side_effect=LullabyGenerationError("Ollama unavailable"),
        ):
            response = await client.post(
                "/lullaby",
                json={
                    "name": "Luna",
                    "mood": "sleepy",
                    "language": "Spanish",
                },
            )
            assert response.status_code == 503

    @pytest.mark.asyncio
    async def test_create_lullaby_validation_error(self, client):
        response = await client.post("/lullaby", json={"name": "Luna"})
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_lullaby_unexpected_error(self, client):
        with patch(
            "main.generate_lullaby",
            new_callable=AsyncMock,
            side_effect=RuntimeError("something broke"),
        ):
            response = await client.post(
                "/lullaby",
                json={
                    "name": "Luna",
                    "mood": "sleepy",
                    "language": "Spanish",
                },
            )
            assert response.status_code == 500
