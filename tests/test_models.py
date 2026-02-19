import pytest
from pydantic import ValidationError

from models import LullabyRequest, LullabyResponse


class TestLullabyRequest:
    """Tests for the LullabyRequest model."""

    def test_valid_request_with_all_fields(self):
        req = LullabyRequest(
            name="Luna", mood="sleepy", language="Spanish", style="poetic"
        )
        assert req.name == "Luna"
        assert req.mood == "sleepy"
        assert req.language == "Spanish"
        assert req.style == "poetic"

    def test_valid_request_with_default_style(self):
        req = LullabyRequest(name="Luna", mood="calm", language="English")
        assert req.style == "classic"

    def test_missing_name_raises_error(self):
        with pytest.raises(ValidationError):
            LullabyRequest(mood="calm", language="English")

    def test_missing_mood_raises_error(self):
        with pytest.raises(ValidationError):
            LullabyRequest(name="Luna", language="English")

    def test_missing_language_raises_error(self):
        with pytest.raises(ValidationError):
            LullabyRequest(name="Luna", mood="calm")


class TestLullabyResponse:
    """Tests for the LullabyResponse model."""

    def test_valid_response(self):
        resp = LullabyResponse(lullaby="Twinkle twinkle little star")
        assert resp.lullaby == "Twinkle twinkle little star"

    def test_missing_lullaby_raises_error(self):
        with pytest.raises(ValidationError):
            LullabyResponse()
