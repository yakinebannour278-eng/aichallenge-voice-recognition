#!/usr/bin/env python3
"""
============================================
API FASTAPI POUR NEXT.JS
============================================
API REST pour l'assistant vocal senior tunisien.
Intégration avec le frontend Next.js.

Auteur: Hackathon ENICARthage - Assistant Vocal Senior Tunisien
============================================
"""

import os
import sys
import json
import logging
import tempfile
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Optional, List

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel

# Ajout des modules au path
sys.path.insert(0, str(Path(__file__).parent))

from audio.chunker import AudioChunker, ChunkConfig
from transcription.whisper_transcriber import WhisperTranscriber, WhisperConfig, DatasetAnnotator
from intent.intent_extractor import IntentExtractor, format_for_demo, INTENT_CATEGORIES

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================
# MODÈLES PYDANTIC
# ============================================

class TranscriptionRequest(BaseModel):
    """Requête de transcription."""
    audio_path: str
    language: Optional[str] = None


class IntentRequest(BaseModel):
    """Requête d'extraction d'intention."""
    text: str


class ChunkRequest(BaseModel):
    """Requête de chunking."""
    input_path: str
    output_dir: str
    min_duration: int = 5
    max_duration: int = 15


class IntentResponse(BaseModel):
    """Réponse d'extraction d'intention."""
    success: bool
    intent: str
    intent_description: str
    subject: Optional[str]
    time: Optional[str]
    confidence: str
    language: str
    action_to_execute: str


class StatusResponse(BaseModel):
    """Réponse de statut."""
    status: str
    whisper_loaded: bool
    timestamp: str


# ============================================
# APPLICATION FASTAPI
# ============================================

app = FastAPI(
    title="🎤 Assistant Vocal Senior Tunisien API",
    description="API pour la reconnaissance vocale adaptée aux seniors tunisiens",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS pour Next.js
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instances globales
whisper_transcriber = None
intent_extractor = None


def initialize_models():
    """Initialise les modèles Whisper et Intent."""
    global whisper_transcriber, intent_extractor
    
    if whisper_transcriber is None:
        logger.info("Initialisation de Whisper...")
        config = WhisperConfig(model_size="large-v3")
        whisper_transcriber = WhisperTranscriber(config)
        # Préchargement du modèle
        whisper_transcriber.load_model()
    
    if intent_extractor is None:
        logger.info("Initialisation de l'extracteur d'intention...")
        intent_extractor = IntentExtractor(
            api_key=os.environ.get("OPENAI_API_KEY"),
            model="gpt-4"
        )


@app.on_event("startup")
async def startup_event():
    """Événement de démarrage."""
    logger.info("Démarrage de l'API...")
    # Initialisation différée pour ne pas bloquer le démarrage
    # initialize_models()


# ============================================
# ENDPOINTS
# ============================================

@app.get("/", response_class=JSONResponse)
async def root():
    """Endpoint racine."""
    return {
        "message": "🎤 Assistant Vocal Senior Tunisien API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "status": "/status",
            "transcribe": "/transcribe",
            "intent": "/intent",
            "process": "/process",
            "chunk": "/chunk",
            "intents": "/intents"
        }
    }


@app.get("/status", response_model=StatusResponse)
async def get_status():
    """Retourne le statut de l'API."""
    return StatusResponse(
        status="operational",
        whisper_loaded=whisper_transcriber is not None,
        timestamp=datetime.now().isoformat()
    )


@app.post("/transcribe")
async def transcribe_audio(
    file: UploadFile = File(...),
    language: Optional[str] = None
):
    """
    Transcrit un fichier audio uploadé.
    
    Args:
        file: Fichier audio (WAV, MP3, M4A, etc.)
        language: Langue forcée (fr, ar) ou auto-détection si None
    
    Returns:
        Transcription avec métadonnées
    """
    try:
        initialize_models()
        
        # Sauvegarde temporaire
        suffix = Path(file.filename).suffix
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name
        
        # Configuration
        if language:
            whisper_transcriber.config.language = language
        
        # Transcription
        result = whisper_transcriber.transcribe(tmp_path)
        
        # Nettoyage
        os.unlink(tmp_path)
        
        return {
            "success": True,
            "transcription": result.text,
            "language": result.language,
            "language_probability": result.language_probability,
            "duration_seconds": result.duration_seconds,
            "hesitations_detected": result.hesitations_detected,
            "segments": result.segments
        }
        
    except Exception as e:
        logger.error(f"Erreur transcription: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/intent", response_model=IntentResponse)
async def extract_intent(request: IntentRequest):
    """
    Extrait l'intention d'un texte transcrit.
    
    Args:
        request: Contient le texte à analyser
    
    Returns:
        Intention extraite avec confiance et action
    """
    try:
        initialize_models()
        
        result = intent_extractor.extract(request.text)
        demo_output = format_for_demo(result)
        
        return IntentResponse(**demo_output)
        
    except Exception as e:
        logger.error(f"Erreur extraction intention: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/process")
async def process_audio_complete(
    file: UploadFile = File(...),
    language: Optional[str] = None
):
    """
    Pipeline complet: Transcription + Extraction d'intention.
    
    Args:
        file: Fichier audio
        language: Langue forcée (optionnel)
    
    Returns:
        Résultat complet avec transcription et intention
    """
    try:
        initialize_models()
        
        # Sauvegarde temporaire
        suffix = Path(file.filename).suffix
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name
        
        # Configuration
        if language:
            whisper_transcriber.config.language = language
        
        # 1. Transcription
        transcription_result = whisper_transcriber.transcribe(tmp_path)
        
        # 2. Extraction d'intention
        intent_result = intent_extractor.extract(transcription_result.text)
        demo_output = format_for_demo(intent_result)
        
        # Nettoyage
        os.unlink(tmp_path)
        
        return {
            "success": True,
            "transcription": {
                "text": transcription_result.text,
                "language": transcription_result.language,
                "language_probability": transcription_result.language_probability,
                "duration_seconds": transcription_result.duration_seconds,
                "hesitations_detected": transcription_result.hesitations_detected
            },
            "intent": demo_output,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Erreur traitement complet: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chunk")
async def chunk_audio(request: ChunkRequest):
    """
    Découpe un fichier audio en segments.
    
    Args:
        request: Paramètres de chunking
    
    Returns:
        Liste des chunks créés
    """
    try:
        config = ChunkConfig(
            min_chunk_duration=request.min_duration,
            max_chunk_duration=request.max_duration
        )
        
        chunker = AudioChunker(config)
        
        if os.path.isfile(request.input_path):
            chunks = chunker.process_file(request.input_path, request.output_dir)
        else:
            chunks = chunker.process_directory(request.input_path, request.output_dir)
        
        return {
            "success": True,
            "total_chunks": len(chunks),
            "chunks": chunks,
            "stats": chunker.stats
        }
        
    except Exception as e:
        logger.error(f"Erreur chunking: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/intents")
async def get_intents():
    """Retourne la liste des intentions disponibles."""
    return {
        "intents": INTENT_CATEGORIES,
        "count": len(INTENT_CATEGORIES)
    }


@app.get("/intents/{intent_name}")
async def get_intent_details(intent_name: str):
    """Retourne les détails d'une intention spécifique."""
    if intent_name not in INTENT_CATEGORIES:
        raise HTTPException(status_code=404, detail="Intention non trouvée")
    
    return {
        "intent": intent_name,
        **INTENT_CATEGORIES[intent_name]
    }


@app.post("/dataset/create")
async def create_dataset(
    audio_dir: str,
    output_csv: str = "data/dataset.csv"
):
    """
    Crée un dataset annoté à partir des fichiers audio.
    
    Args:
        audio_dir: Répertoire contenant les fichiers audio
        output_csv: Chemin du fichier CSV de sortie
    
    Returns:
        Confirmation de création
    """
    try:
        initialize_models()
        
        annotator = DatasetAnnotator(whisper_transcriber)
        annotator.create_dataset(audio_dir, output_csv)
        
        return {
            "success": True,
            "message": f"Dataset créé: {output_csv}",
            "audio_dir": audio_dir
        }
        
    except Exception as e:
        logger.error(f"Erreur création dataset: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# DÉMARRAGE
# ============================================

def run_server(host: str = "0.0.0.0", port: int = 8000):
    """Lance le serveur Uvicorn."""
    import uvicorn
    
    logger.info(f"Lancement de l'API sur http://{host}:{port}")
    uvicorn.run(
        "api_server:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="API Assistant Senior")
    parser.add_argument("--host", default="0.0.0.0", help="Hôte")
    parser.add_argument("--port", type=int, default=8000, help="Port")
    
    args = parser.parse_args()
    run_server(host=args.host, port=args.port)
