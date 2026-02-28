#!/usr/bin/env python3
"""
============================================
PROCESSUS AUTOMATIQUE DES FICHIERS AUDIO
============================================
Surveille le dossier input_audio et traite automatiquement
les nouveaux fichiers ajoutés.

Auteur: Hackathon ENICARthage - Assistant Vocal Senior Tunisien
============================================
"""

import os
import sys
import json
import time
import logging
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Ajout des modules au path
sys.path.insert(0, str(Path(__file__).parent))

from audio.chunker import AudioChunker, ChunkConfig
from transcription.whisper_transcriber import WhisperTranscriber, WhisperConfig, DatasetAnnotator
from intent.intent_extractor import IntentExtractor, format_for_demo


class AudioProcessor:
    """
    Processeur audio automatique pour le hackathon.
    Gère le pipeline complet de traitement.
    """
    
    def __init__(
        self,
        input_dir: str = "data/input_audio",
        output_dir: str = "data/output",
        whisper_model: str = "large-v3",
        api_key: str = None
    ):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.chunks_dir = self.output_dir / "chunks"
        self.transcriptions_dir = self.output_dir / "transcriptions"
        self.intents_dir = self.output_dir / "intents"
        self.dataset_dir = self.output_dir / "dataset"
        
        # Créer les répertoires
        for d in [self.input_dir, self.chunks_dir, self.transcriptions_dir, 
                  self.intents_dir, self.dataset_dir]:
            d.mkdir(parents=True, exist_ok=True)
        
        # Fichier de suivi des fichiers traités
        self.processed_file = self.output_dir / "processed_files.json"
        self.processed_files = self._load_processed_files()
        
        # Modules (initialisés à la demande)
        self.transcriber = None
        self.intent_extractor = None
        self.whisper_model = whisper_model
        self.api_key = api_key
        
        # Statistiques
        self.stats = {
            "files_processed": 0,
            "chunks_created": 0,
            "total_duration_seconds": 0,
            "errors": []
        }
    
    def _load_processed_files(self) -> Dict[str, dict]:
        """Charge la liste des fichiers déjà traités."""
        if self.processed_file.exists():
            with open(self.processed_file, 'r') as f:
                return json.load(f)
        return {}
    
    def _save_processed_files(self):
        """Sauvegarde la liste des fichiers traités."""
        with open(self.processed_file, 'w') as f:
            json.dump(self.processed_files, f, indent=2)
    
    def _get_file_hash(self, filepath: str) -> str:
        """Calcule le hash MD5 d'un fichier."""
        hash_md5 = hashlib.md5()
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def _init_modules(self):
        """Initialise les modules Whisper et Intent."""
        if self.transcriber is None:
            logger.info(f"Initialisation Whisper ({self.whisper_model})...")
            config = WhisperConfig(model_size=self.whisper_model)
            self.transcriber = WhisperTranscriber(config)
        
        if self.intent_extractor is None:
            logger.info("Initialisation Intent Extractor...")
            self.intent_extractor = IntentExtractor(api_key=self.api_key)
    
    def get_pending_files(self) -> List[Path]:
        """Retourne la liste des fichiers en attente de traitement."""
        extensions = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".mp4", ".mkv", ".avi"}
        
        pending = []
        for file in self.input_dir.iterdir():
            if file.is_file() and file.suffix.lower() in extensions:
                file_hash = self._get_file_hash(str(file))
                
                # Vérifier si le fichier a changé ou n'a jamais été traité
                if file.name not in self.processed_files:
                    pending.append(file)
                elif self.processed_files[file.name].get("hash") != file_hash:
                    pending.append(file)
        
        return sorted(pending)
    
    def process_file(self, file_path: Path) -> Optional[dict]:
        """
        Traite un fichier audio complet.
        
        Returns:
            Dictionnaire avec les résultats ou None si erreur
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"TRAITEMENT: {file_path.name}")
        logger.info(f"{'='*60}")
        
        try:
            self._init_modules()
            
            file_hash = self._get_file_hash(str(file_path))
            base_name = file_path.stem
            
            # === ÉTAPE 1: CHUNKING ===
            logger.info("📦 Étape 1/3: Chunking audio...")
            
            chunk_config = ChunkConfig(
                min_chunk_duration=5,
                max_chunk_duration=15,
                silence_thresh_db=-40
            )
            chunker = AudioChunker(chunk_config)
            
            chunk_output_dir = self.chunks_dir / base_name
            chunks = chunker.process_file(str(file_path), str(chunk_output_dir))
            
            logger.info(f"   → {len(chunks)} chunks créés")
            
            # === ÉTAPE 2: TRANSCRIPTION ===
            logger.info("🎤 Étape 2/3: Transcription Whisper...")
            
            transcriptions = []
            for chunk_path in tqdm(chunks, desc="Transcription"):
                result = self.transcriber.transcribe(chunk_path)
                transcriptions.append({
                    "chunk_file": os.path.basename(chunk_path),
                    "text": result.text,
                    "language": result.language,
                    "language_probability": result.language_probability,
                    "duration_seconds": result.duration_seconds,
                    "hesitations_detected": result.hesitations_detected
                })
            
            # Sauvegarder les transcriptions
            transcriptions_file = self.transcriptions_dir / f"{base_name}_transcriptions.json"
            with open(transcriptions_file, 'w', encoding='utf-8') as f:
                json.dump(transcriptions, f, ensure_ascii=False, indent=2)
            
            logger.info(f"   → {len(transcriptions)} transcriptions")
            
            # === ÉTAPE 3: EXTRACTION D'INTENTION ===
            logger.info("🧠 Étape 3/3: Extraction d'intention...")
            
            intents = []
            for trans in transcriptions:
                if trans["text"].strip():
                    intent_result = self.intent_extractor.extract(trans["text"])
                    demo_output = format_for_demo(intent_result)
                    intents.append({
                        "chunk_file": trans["chunk_file"],
                        "transcription": trans["text"],
                        "intent": demo_output
                    })
            
            # Sauvegarder les intentions
            intents_file = self.intents_dir / f"{base_name}_intents.json"
            with open(intents_file, 'w', encoding='utf-8') as f:
                json.dump(intents, f, ensure_ascii=False, indent=2)
            
            logger.info(f"   → {len(intents)} intentions extraites")
            
            # === MISE À JOUR DU SUIVI ===
            self.processed_files[file_path.name] = {
                "hash": file_hash,
                "processed_at": datetime.now().isoformat(),
                "chunks_count": len(chunks),
                "transcriptions_count": len(transcriptions),
                "intents_count": len(intents),
                "chunks_dir": str(chunk_output_dir),
                "transcriptions_file": str(transcriptions_file),
                "intents_file": str(intents_file)
            }
            self._save_processed_files()
            
            # === STATISTIQUES ===
            self.stats["files_processed"] += 1
            self.stats["chunks_created"] += len(chunks)
            
            return {
                "file": file_path.name,
                "chunks": len(chunks),
                "transcriptions": len(transcriptions),
                "intents": len(intents),
                "output_dir": str(self.output_dir)
            }
            
        except Exception as e:
            logger.error(f"Erreur lors du traitement de {file_path.name}: {e}")
            self.stats["errors"].append({
                "file": file_path.name,
                "error": str(e)
            })
            return None
    
    def process_all_pending(self) -> List[dict]:
        """Traite tous les fichiers en attente."""
        pending = self.get_pending_files()
        
        if not pending:
            logger.info("Aucun fichier en attente de traitement.")
            return []
        
        logger.info(f"\n🎯 {len(pending)} fichier(s) à traiter")
        
        results = []
        for i, file_path in enumerate(pending, 1):
            logger.info(f"\n[{i}/{len(pending)}] Traitement de: {file_path.name}")
            result = self.process_file(file_path)
            if result:
                results.append(result)
        
        # Afficher le résumé
        self._print_summary()
        
        return results
    
    def create_dataset(self) -> str:
        """
        Crée un dataset CSV annoté à partir de toutes les transcriptions.
        Prêt pour les 50 enregistrements requis par le hackathon.
        """
        logger.info("\n📊 Création du dataset annoté...")
        
        import csv
        
        dataset_file = self.dataset_dir / "dataset_annotated.csv"
        
        # Collecter toutes les transcriptions
        all_data = []
        
        for trans_file in self.transcriptions_dir.glob("*.json"):
            with open(trans_file, 'r', encoding='utf-8') as f:
                transcriptions = json.load(f)
                
                for trans in transcriptions:
                    # Chercher l'intention correspondante
                    intent_file = self.intents_dir / trans_file.name.replace("_transcriptions.json", "_intents.json")
                    intent_data = None
                    
                    if intent_file.exists():
                        with open(intent_file, 'r', encoding='utf-8') as f:
                            intents = json.load(f)
                            for intent in intents:
                                if intent["chunk_file"] == trans["chunk_file"]:
                                    intent_data = intent["intent"]
                                    break
                    
                    all_data.append({
                        "audio_file": trans["chunk_file"],
                        "transcription": trans["text"],
                        "language_detected": trans["language"],
                        "language_probability": trans["language_probability"],
                        "duration_seconds": trans["duration_seconds"],
                        "hesitations_count": trans["hesitations_detected"],
                        "intent": intent_data.get("intent", "") if intent_data else "",
                        "subject": intent_data.get("subject", "") if intent_data else "",
                        "time_reference": intent_data.get("time", "") if intent_data else "",
                        "confidence": intent_data.get("confidence", "") if intent_data else "",
                        "annotated": bool(intent_data),
                        "annotator": "",
                        "annotation_date": datetime.now().isoformat(),
                        "notes": ""
                    })
        
        # Écrire le CSV
        if all_data:
            fieldnames = list(all_data[0].keys())
            
            with open(dataset_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(all_data)
            
            logger.info(f"✅ Dataset créé: {dataset_file}")
            logger.info(f"   → {len(all_data)} échantillons")
            
            # Vérification du minimum hackathon (50)
            if len(all_data) >= 50:
                logger.info(f"   ✅ Objectif hackathon atteint (≥50)!")
            else:
                logger.warning(f"   ⚠️ Encore {50 - len(all_data)} échantillons nécessaires pour le hackathon")
            
            return str(dataset_file)
        
        return ""
    
    def _print_summary(self):
        """Affiche le résumé du traitement."""
        logger.info("\n" + "="*60)
        logger.info("📊 RÉSUMÉ DU TRAITEMENT")
        logger.info("="*60)
        logger.info(f"Fichiers traités: {self.stats['files_processed']}")
        logger.info(f"Chunks créés: {self.stats['chunks_created']}")
        
        if self.stats['errors']:
            logger.info(f"Erreurs: {len(self.stats['errors'])}")
            for err in self.stats['errors']:
                logger.info(f"   - {err['file']}: {err['error']}")
        
        logger.info("="*60)


def watch_and_process(
    input_dir: str = "data/input_audio",
    interval: int = 30
):
    """
    Surveille le dossier d'entrée et traite automatiquement les nouveaux fichiers.
    
    Args:
        input_dir: Dossier à surveiller
        interval: Intervalle de vérification en secondes
    """
    processor = AudioProcessor(input_dir=input_dir)
    
    logger.info(f"🔍 Surveillance de: {input_dir}")
    logger.info(f"   Intervalle: {interval}s")
    logger.info("   Ctrl+C pour arrêter\n")
    
    try:
        while True:
            pending = processor.get_pending_files()
            
            if pending:
                logger.info(f"\n📥 {len(pending)} nouveau(x) fichier(s) détecté(s)")
                processor.process_all_pending()
                processor.create_dataset()
            
            time.sleep(interval)
            
    except KeyboardInterrupt:
        logger.info("\n\nArrêt de la surveillance.")


# Progress bar simple
def tqdm(iterable, desc="Processing"):
    """Progress bar simple."""
    total = len(iterable) if hasattr(iterable, '__len__') else None
    
    for i, item in enumerate(iterable, 1):
        if total:
            percent = (i / total) * 100
            bar = "=" * int(percent // 5) + ">"
            print(f"\r   {desc}: [{bar:<20}] {i}/{total} ({percent:.0f}%)", end="")
        yield item
    
    print()  # Nouvelle ligne après la barre


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Processeur audio automatique")
    parser.add_argument("--input", "-i", default="data/input_audio", help="Dossier d'entrée")
    parser.add_argument("--output", "-o", default="data/output", help="Dossier de sortie")
    parser.add_argument("--watch", "-w", action="store_true", help="Surveiller les nouveaux fichiers")
    parser.add_argument("--interval", type=int, default=30, help="Intervalle de surveillance (s)")
    parser.add_argument("--model", "-m", default="large-v3", help="Modèle Whisper")
    parser.add_argument("--api-key", help="Clé API OpenAI")
    parser.add_argument("--create-dataset", action="store_true", help="Créer le dataset annoté")
    
    args = parser.parse_args()
    
    if args.watch:
        watch_and_process(args.input, args.interval)
    else:
        processor = AudioProcessor(
            input_dir=args.input,
            output_dir=args.output,
            whisper_model=args.model,
            api_key=args.api_key
        )
        
        # Traiter les fichiers en attente
        processor.process_all_pending()
        
        # Créer le dataset
        if args.create_dataset:
            processor.create_dataset()
