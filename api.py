from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel
from typing import Optional
import io
import soundfile as sf
from kittentts import KittenTTS

# Global variable to hold the initialized AI model
tts_model = None

# List of supported voices by the mini model
AVAILABLE_VOICES = ['Bella', 'Jasper', 'Luna', 'Bruno', 'Rosie', 'Hugo', 'Kiki', 'Leo']

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load model on startup
    global tts_model
    print("Loading KittenTTS model (KittenML/kitten-tts-mini-0.8)...")
    tts_model = KittenTTS("KittenML/kitten-tts-mini-0.8")
    print("Model loaded successfully!")
    yield
    # Clean up on shutdown
    print("Shutting down KittenTTS model...")
    tts_model = None

from fastapi.middleware.cors import CORSMiddleware

# Initialize FastAPI application with the lifespan event
app = FastAPI(title="KittenTTS API", lifespan=lifespan)

# Add CORS Middleware to allow requests from the Svelte frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow any origin for local dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class GenerateRequest(BaseModel):
    text: str
    voice: Optional[str] = 'Jasper'

@app.get("/health")
async def health_check():
    """Endpoint for basic readiness checks."""
    if tts_model is None:
        return {"status": "starting", "message": "Model is not loaded yet"}
    return {"status": "ok", "message": "Model is loaded and ready"}

@app.get("/voices")
async def list_voices():
    """Return the available voices."""
    return {"voices": AVAILABLE_VOICES}

@app.post("/generate")
async def generate_audio(request: GenerateRequest):
    """Generate audio from input text and return a WAV file directly."""
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")
        
    if request.voice not in AVAILABLE_VOICES:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid voice. Available voices are: {', '.join(AVAILABLE_VOICES)}"
        )

    if tts_model is None:
        raise HTTPException(status_code=503, detail="Model is currently unavailable")

    try:
        # Generate the audio array
        audio = tts_model.generate(request.text, voice=request.voice)
        
        # Write to in-memory buffer using soundfile
        buffer = io.BytesIO()
        sf.write(buffer, audio, 24000, format='WAV')
        
        # Get the bytes
        audio_bytes = buffer.getvalue()
        buffer.close()
        
        # Return as a Response with audio/wav media type
        return Response(content=audio_bytes, media_type="audio/wav")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating audio: {str(e)}")
