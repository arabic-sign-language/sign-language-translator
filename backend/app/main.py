"""
FastAPI entry point.

Run (from the backend/ folder):
    uvicorn app.main:app --reload
Then open http://127.0.0.1:8000/docs to try the API.
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import CORS_ORIGINS
from app.routes import predict, ws
from app.services.model_store import store

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    store.load_all()  # load models once when the server starts
    yield


app = FastAPI(
    title="Arabic Sign Language Translator API",
    description="Send MediaPipe hand landmarks, get Arabic letters and words back.",
    version="1.0.0",
    lifespan=lifespan,
)

# Allow the React app (another port) to call this API from the browser
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(predict.router)
app.include_router(ws.router)


@app.get("/health")
def health():
    """Quick check that the server is running."""
    status = store.status()
    return {
        "status": "ok",
        "letters_model": status["letters"]["loaded"],
        "words_model": status["words"]["loaded"],
    }
