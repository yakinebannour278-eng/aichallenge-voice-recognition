#!/usr/bin/env python3
"""
============================================
ÉTAPE 2 : TRANSCRIPTION SPEECH-TO-TEXT
============================================
Utilise OpenAI Whisper pour transcrire l'audio
en texte, avec support du code-switching Derja/Français.

Auteur: Hackathon ENICARthage - Assistant Vocal Senior Tunisien
============================================
"""

import os
import json
import logging
import warnings
from pathlib import Path
from typing import List, Dict, Optional, Union
from dataclasses import dataclass, asdict
from datetime import datetime

import whisper
import torch

# Suppression des warnings Whisper
warnings.filterwarnings("ignore")

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class TranscriptionResult:
    """Résultat d'une transcription."""
    audio_file: str
    text: str
    language: str
    language_probability: float
    duration_seconds: float
    segments: List[Dict]
    hesitations_detected: int
    model_used: str
    timestamp: str


@dataclass
class WhisperConfig:
    """Configuration pour Whisper."""
    model_size: str = "large-v3"  # Options: tiny, base, small, medium, large-v2, large-v3
    device: str = "auto"  # auto, cuda, cpu
    language: str = None  # None pour auto-détection, ou "fr", "ar"
    task: str = "transcribe"  # transcribe ou translate
    temperature: float = 0.0
    best_of: int = 5
    beam_size: int = 5
    patience: float = 1.0
    compression_ratio_threshold: float = 2.4
    log_prob_threshold: float = -1.0
    no_speech_threshold: float = 0.6
    condition_on_previous_text: bool = True
    initial_prompt: str = None
    word_timestamps: bool = True
    prepend_punctuations: str = "\"'「¿([{-"
    append_punctuations: str = "\"'.。,，!！?？:：\")]}、"


class WhisperTranscriber:
    """
    Transcripteur audio utilisant OpenAI Whisper.
    Optimisé pour le code-switching Derja/Français des seniors tunisiens.
    """
    
    # Prompt pour améliorer la reconnaissance du Derja/Français
    DERJA_FRENCH_PROMPT = """
    Transcription de conversations en tunisien (Derja) et français.
    Les locuteurs sont des personnes âgées qui hésitent souvent.
    Mots courants: euh, behi, naâm, lé, chnouna, kifesh, mouch, belgdi, 
    rendez-vous, docteur, médicament, rappelle-moi, demain.
    """
    
    def __init__(self, config: Optional[WhisperConfig] = None):
        self.config = config or WhisperConfig()
        self.model = None
        self.device = self._detect_device()
        
    def _detect_device(self) -> str:
        """Détecte le meilleur device disponible."""
        if self.config.device == "auto":
            if torch.cuda.is_available():
                logger.info("GPU CUDA détecté")
                return "cuda"
            elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
                logger.info("Apple Silicon GPU détecté")
                return "mps"
            else:
                logger.info("Utilisation du CPU")
                return "cpu"
        return self.config.device
    
    def load_model(self) -> None:
        """Charge le modèle Whisper."""
        logger.info(f"Chargement du modèle Whisper {self.config.model_size}...")
        
        self.model = whisper.load_model(
            self.config.model_size,
            device=self.device,
            download_root=os.environ.get("WHISPER_CACHE", None)
        )
        
        logger.info(f"Modèle chargé sur {self.device}")
    
    def transcribe(
        self, 
        audio_path: str,
        with_hesitations: bool = True
    ) -> TranscriptionResult:
        """
        Transcrit un fichier audio.
        
        Args:
            audio_path: Chemin vers le fichier audio
            with_hesitations: Si True, préserve les hésitations dans la transcription
            
        Returns:
            TranscriptionResult avec le texte transcrit
        """
        if self.model is None:
            self.load_model()
        
        logger.info(f"Transcription de: {audio_path}")
        
        # Prompt initial pour améliorer la reconnaissance
        initial_prompt = self.config.initial_prompt or self.DERJA_FRENCH_PROMPT
        
        # Transcription
        result = self.model.transcribe(
            audio_path,
            language=self.config.language,
            task=self.config.task,
            temperature=self.config.temperature,
            best_of=self.config.best_of,
            beam_size=self.config.beam_size,
            patience=self.config.patience,
            compression_ratio_threshold=self.config.compression_ratio_threshold,
            log_prob_threshold=self.config.log_prob_threshold,
            no_speech_threshold=self.config.no_speech_threshold,
            condition_on_previous_text=self.config.condition_on_previous_text,
            initial_prompt=initial_prompt,
            word_timestamps=self.config.word_timestamps,
            prepend_punctuations=self.config.prepend_punctuations,
            append_punctuations=self.config.append_punctuations
        )
        
        # Extraction du texte
        text = result["text"].strip()
        
        # Comptage des hésitations
        hesitations = self._count_hesitations(result["segments"])
        
        # Durée audio
        duration = result["segments"][-1]["end"] if result["segments"] else 0
        
        # Création du résultat
        transcription = TranscriptionResult(
            audio_file=os.path.basename(audio_path),
            text=text,
            language=result.get("language", "unknown"),
            language_probability=result.get("language_probability", 0.0),
            duration_seconds=duration,
            segments=result["segments"],
            hesitations_detected=hesitations,
            model_used=self.config.model_size,
            timestamp=datetime.now().isoformat()
        )
        
        logger.info(f"Langue détectée: {transcription.language} ({transcription.language_probability:.2%})")
        logger.info(f"Hésitations détectées: {hesitations}")
        
        return transcription
    
    def _count_hesitations(self, segments: List[Dict]) -> int:
        """Compte les hésitations dans les segments."""
        hesitation_markers = ["euh", "euh", "uh", "um", "hmm", "eh"]
        count = 0
        
        for segment in segments:
            text = segment.get("text", "").lower()
            for marker in hesitation_markers:
                count += text.count(marker)
        
        return count
    
    def transcribe_directory(
        self, 
        input_dir: str, 
        output_file: str = None
    ) -> List[TranscriptionResult]:
        """
        Transcrit tous les fichiers audio d'un répertoire.
        
        Args:
            input_dir: Répertoire contenant les fichiers audio
            output_file: Fichier JSON de sortie (optionnel)
            
        Returns:
            Liste de TranscriptionResult
        """
        input_path = Path(input_dir)
        extensions = [".wav", ".mp3", ".m4a", ".ogg", ".flac"]
        
        files = []
        for ext in extensions:
            files.extend(input_path.glob(f"*{ext}"))
        
        if not files:
            logger.warning(f"Aucun fichier audio dans {input_dir}")
            return []
        
        logger.info(f"Fichiers à transcrire: {len(files)}")
        
        results = []
        for audio_file in files:
            try:
                result = self.transcribe(str(audio_file))
                results.append(result)
            except Exception as e:
                logger.error(f"Erreur transcription {audio_file}: {e}")
        
        # Sauvegarde optionnelle
        if output_file:
            self.save_results(results, output_file)
        
        return results
    
    def save_results(
        self, 
        results: List[TranscriptionResult], 
        output_file: str
    ) -> None:
        """Sauvegarde les résultats en JSON."""
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Conversion en dictionnaires
        data = [asdict(r) for r in results]
        
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Résultats sauvegardés: {output_file}")


class DatasetAnnotator:
    """
    Classe pour créer un dataset annoté conforme aux exigences du hackathon.
    Génère un fichier CSV avec 50+ enregistrements annotés.
    """
    
    # Les 10 commandes types du hackathon
    INTENT_CATEGORIES = [
        "rappel_medical",
        "appel_telephonique", 
        "meteo",
        "heure",
        "medicament",
        "urgence",
        "contact",
        "message",
        "radio",
        "autre"
    ]
    
    def __init__(self, transcriber: WhisperTranscriber):
        self.transcriber = transcriber
    
    def create_dataset(
        self,
        audio_dir: str,
        output_csv: str,
        output_json: str = None
    ) -> None:
        """
        Crée un dataset annoté à partir des fichiers audio.
        
        Args:
            audio_dir: Répertoire des fichiers audio
            output_csv: Fichier CSV de sortie
            output_json: Fichier JSON de sortie (optionnel)
        """
        import pandas as pd
        from datetime import datetime
        
        # Transcription
        results = self.transcriber.transcribe_directory(audio_dir)
        
        # Création du DataFrame
        rows = []
        for result in results:
            rows.append({
                "audio_file": result.audio_file,
                "transcription": result.text,
                "language_detected": result.language,
                "language_probability": result.language_probability,
                "duration_seconds": result.duration_seconds,
                "hesitations_count": result.hesitations_detected,
                "model_used": result.model_used,
                "intent": "",  # À annoter manuellement
                "subject": "",  # À annoter manuellement
                "time_reference": "",  # À annoter manuellement
                "confidence": "",  # À annoter manuellement
                "annotated": False,
                "annotator": "",
                "annotation_date": ""
            })
        
        df = pd.DataFrame(rows)
        
        # Sauvegarde CSV
        df.to_csv(output_csv, index=False, encoding="utf-8")
        logger.info(f"Dataset CSV créé: {output_csv} ({len(df)} échantillons)")
        
        # Sauvegarde JSON optionnelle
        if output_json:
            df.to_json(output_json, orient="records", force_ascii=False, indent=2)
            logger.info(f"Dataset JSON créé: {output_json}")


def main():
    """Point d'entrée principal pour la transcription."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Transcription Whisper pour seniors tunisiens")
    parser.add_argument("--input", "-i", required=True, help="Fichier ou répertoire audio")
    parser.add_argument("--output", "-o", default="data/transcriptions/output.json", help="Fichier de sortie")
    parser.add_argument("--model", "-m", default="large-v3", help="Taille du modèle Whisper")
    parser.add_argument("--language", "-l", default=None, help="Langue forcée (fr, ar)")
    parser.add_argument("--create-dataset", action="store_true", help="Créer un dataset annoté")
    
    args = parser.parse_args()
    
    config = WhisperConfig(
        model_size=args.model,
        language=args.language
    )
    
    transcriber = WhisperTranscriber(config)
    
    if os.path.isfile(args.input):
        result = transcriber.transcribe(args.input)
        print(f"\n{'='*50}")
        print(f"TRANSCRIPTION: {result.text}")
        print(f"LANGUE: {result.language} ({result.language_probability:.2%})")
        print(f"{'='*50}\n")
        transcriber.save_results([result], args.output)
        
    elif os.path.isdir(args.input):
        if args.create_dataset:
            annotator = DatasetAnnotator(transcriber)
            csv_path = args.output.replace(".json", ".csv")
            annotator.create_dataset(args.input, csv_path, args.output)
        else:
            transcriber.transcribe_directory(args.input, args.output)


if __name__ == "__main__":
    main()
