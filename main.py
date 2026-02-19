from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from models import LullabyRequest, LullabyResponse
from services import LullabyGenerationError, generate_lullaby

app = FastAPI(
    title="Lullaby API",
    description="A FastAPI application that generates personalized lullabies using Ollama",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Welcome endpoint."""
    return {"message": "Welcome to Lullaby API"}


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}


@app.post("/lullaby", response_model=LullabyResponse)
async def create_lullaby(request: LullabyRequest):
    """Generate a personalized lullaby based on the request parameters."""
    try:
        lullaby_text = await generate_lullaby(request)
        return LullabyResponse(lullaby=lullaby_text)
    except LullabyGenerationError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
