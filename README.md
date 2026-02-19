# 🌙 Lullaby API

![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109.2-009688.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

A FastAPI-based application that generates personalized lullabies using local LLMs via Ollama.

## Features

- 🎵 **Personalized Generation**: Create lullabies based on name, mood, language, and style.
- 🤖 **Local LLM Support**: Uses Ollama for privacy-focused, offline generation.
- 🐳 **Docker Ready**: Fully containerized setup with Docker Compose.
- ⚡ **Fast & Async**: Built with FastAPI for high performance.

## Prerequisites

- [Docker](https://www.docker.com/) & Docker Compose
- [Ollama](https://ollama.ai/) (automatically managed via Docker, or local install)

## Quick Start

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/lullaby.git
   cd lullaby
   ```

2. **Run with Docker Compose:**
   ```bash
   docker-compose up --build
   ```

   The API will be available at `http://localhost:8000`.
   Review API docs at `http://localhost:8000/docs`.

### Configuration

You can configure the model used by creating a `.env` file (see `.env.example`):

```bash
OLLAMA_MODEL=gemma:2b
```

## Local Development

If you prefer to run locally without Docker:

1. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows
   .\.venv\Scripts\activate
   # macOS/Linux
   source .venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the server:**
   ```bash
   uvicorn main:app --reload
   ```

## Running Tests

To run the test suite:

1. Install test dependencies:
   ```bash
   pip install -r requirements-dev.txt
   ```

2. Run pytest:
   ```bash
   pytest -v
   ```

## Project Structure

- `main.py`: FastAPI application entry point.
- `models.py`: Pydantic data models.
- `services.py`: Business logic for communicating with Ollama.
- `tests/`: Test suite.
- `Dockerfile` & `docker-compose.yml`: Container configuration.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.