from typing import Optional

from pydantic import BaseModel, Field


class LullabyRequest(BaseModel):
    """Request schema for lullaby generation."""

    name: str = Field(..., description="Name of the child")
    mood: str = Field(
        ..., description="Mood for the lullaby (e.g., calm, happy, sleepy)"
    )
    language: str = Field(..., description="Language for the lullaby")
    style: Optional[str] = Field(
        default="classic",
        description="Style of the lullaby (classic, silly, poetic, etc.)",
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "Luna",
                    "mood": "sleepy",
                    "language": "Spanish",
                    "style": "poetic",
                }
            ]
        }
    }


class LullabyResponse(BaseModel):
    """Response schema containing the generated lullaby."""

    lullaby: str = Field(..., description="Generated lullaby text")
