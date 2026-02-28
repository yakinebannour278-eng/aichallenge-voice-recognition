#!/usr/bin/env python3
"""
============================================
SCRIPT PRINCIPAL
============================================
Pipeline complet pour l'Assistant Vocal Senior Tunisien.

Utilisation:
    python main.py --mode full --input audio/ --output results/
    python main.py --mode chunk --input video.mp4 --output chunks/
    python main.py --mode transcribe --input chunks/ --output transcripts.json
    python main.py --mode intent --input transcripts.json --output intents.json
    python main.py --mode demo  # Lance l'interface Gradio
    python main.py --mode api   # Lance l'API FastAPI

Auteur: Hackathon ENICARthage - Assistant Vocal Senior Tunisien
============================================
"""

import os
import sys
import argparse
import logging
from pathlib import Path
from datetime import datetime

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def run_chunking(args):
    """Exécute le chunking audio."""
    from audio.chunker import AudioChunker, ChunkConfig
    
    config = ChunkConfig(
        min_chunk_duration=args.min_duration,
        max_chunk_duration=args.max_duration,
        silence_thresh_db=args.silence_thresh
    )
    
    chunker = AudioChunker(config)
    
    if os.path.isfile(args.input):
        chunks = chunker.process_file(args.input, args.output)
    else:
        chunks = chunker.process_directory(args.input, args.output)
    
    print(f"\n✅ Chunking terminé: {len(chunks)} segments créés")
    return chunks


def run_transcription(args):
    """Exécute la transcription Whisper."""
    from transcription.whisper_transcriber import WhisperTranscriber, WhisperConfig
    
    config = WhisperConfig(
        model_size=args.model,
        language=args.language
    )
    
    transcriber = WhisperTranscriber(config)
    
    if os.path.isfile(args.input):
        result = transcriber.transcribe(args.input)
        print(f"\n{'='*60}")
        print(f"TRANSCRIPTION: {result.text}")
        print(f"LANGUE: {result.language} ({result.language_probability:.2%})")
        print(f"DURÉE: {result.duration_seconds:.2f}s")
        print(f"HÉSITATIONS: {result.hesitations_detected}")
        print(f"{'='*60}\n")
        transcriber.save_results([result], args.output)
    else:
        results = transcriber.transcribe_directory(args.input, args.output)
        print(f"\n✅ Transcription terminée: {len(results)} fichiers transcrits")
    
    return args.output


def run_intent_extraction(args):
    """Exécute l'extraction d'intention."""
    from intent.intent_extractor import IntentExtractor, format_for_demo
    
    extractor = IntentExtractor(api_key=args.api_key, model=args.llm_model)
    
    # Chargement des transcriptions
    import json
    with open(args.input, 'r', encoding='utf-8') as f:
        transcriptions = json.load(f)
    
    # Extraction
    results = []
    for item in transcriptions:
        text = item.get('text', item) if isinstance(item, dict) else item
        intent_result = extractor.extract(text)
        demo_output = format_for_demo(intent_result)
        results.append(demo_output)
        print(f"\n📝 {text}")
        print(f"   → Intention: {demo_output['intent']}")
        print(f"   → Action: {demo_output['action_to_execute']}")
    
    # Sauvegarde
    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ Extraction terminée: {len(results)} intentions extraites")
    return results


def run_full_pipeline(args):
    """Exécute le pipeline complet."""
    logger.info("🚀 Démarrage du pipeline complet...")
    
    # Création des répertoires
    chunks_dir = os.path.join(args.output, "chunks")
    transcripts_file = os.path.join(args.output, "transcriptions.json")
    intents_file = os.path.join(args.output, "intents.json")
    
    # 1. Chunking
    logger.info("📦 Étape 1: Chunking audio...")
    chunk_args = argparse.Namespace(
        input=args.input,
        output=chunks_dir,
        min_duration=args.min_duration,
        max_duration=args.max_duration,
        silence_thresh=args.silence_thresh
    )
    run_chunking(chunk_args)
    
    # 2. Transcription
    logger.info("🎤 Étape 2: Transcription Whisper...")
    transcribe_args = argparse.Namespace(
        input=chunks_dir,
        output=transcripts_file,
        model=args.model,
        language=args.language
    )
    run_transcription(transcribe_args)
    
    # 3. Extraction d'intention
    logger.info("🧠 Étape 3: Extraction d'intention...")
    intent_args = argparse.Namespace(
        input=transcripts_file,
        output=intents_file,
        api_key=args.api_key,
        llm_model=args.llm_model
    )
    run_intent_extraction(intent_args)
    
    logger.info("✅ Pipeline complet terminé!")
    print(f"\n📊 Résultats disponibles dans: {args.output}")
    print(f"   - Chunks audio: {chunks_dir}")
    print(f"   - Transcriptions: {transcripts_file}")
    print(f"   - Intentions: {intents_file}")


def run_demo(args):
    """Lance l'interface Gradio."""
    from app_gradio import launch_app
    
    print("\n🎨 Lancement de l'interface Gradio...")
    print("   Accédez à l'interface dans votre navigateur\n")
    
    launch_app(
        share=args.share,
        server_name=args.host,
        server_port=args.port
    )


def run_api(args):
    """Lance l'API FastAPI."""
    from api_server import run_server
    
    print("\n🌐 Lancement de l'API FastAPI...")
    print(f"   Documentation: http://{args.host}:{args.port}/docs\n")
    
    run_server(host=args.host, port=args.port)


def create_dataset(args):
    """Crée un dataset annoté."""
    from transcription.whisper_transcriber import WhisperTranscriber, WhisperConfig, DatasetAnnotator
    
    config = WhisperConfig(model_size=args.model)
    transcriber = WhisperTranscriber(config)
    annotator = DatasetAnnotator(transcriber)
    
    annotator.create_dataset(
        audio_dir=args.input,
        output_csv=args.output,
        output_json=args.output.replace('.csv', '.json')
    )
    
    print(f"\n✅ Dataset créé: {args.output}")


def main():
    """Point d'entrée principal."""
    parser = argparse.ArgumentParser(
        description="🎤 Assistant Vocal Senior Tunisien - Pipeline Complet",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples:
  # Pipeline complet
  python main.py --mode full --input audio/ --output results/
  
  # Chunking uniquement
  python main.py --mode chunk --input video.mp4 --output chunks/
  
  # Transcription uniquement
  python main.py --mode transcribe --input chunks/ --output transcripts.json
  
  # Lancer l'interface démo
  python main.py --mode demo
  
  # Lancer l'API
  python main.py --mode api --port 8000
  
  # Créer un dataset annoté
  python main.py --mode dataset --input chunks/ --output dataset.csv
        """
    )
    
    # Arguments principaux
    parser.add_argument(
        "--mode", "-m",
        choices=["full", "chunk", "transcribe", "intent", "demo", "api", "dataset"],
        default="demo",
        help="Mode d'exécution"
    )
    parser.add_argument(
        "--input", "-i",
        default="data/input_audio",
        help="Fichier ou répertoire d'entrée"
    )
    parser.add_argument(
        "--output", "-o",
        default="data/output",
        help="Fichier ou répertoire de sortie"
    )
    
    # Arguments de chunking
    parser.add_argument("--min-duration", type=int, default=5, help="Durée min des chunks (s)")
    parser.add_argument("--max-duration", type=int, default=15, help="Durée max des chunks (s)")
    parser.add_argument("--silence-thresh", type=int, default=-40, help="Seuil de silence (dB)")
    
    # Arguments de transcription
    parser.add_argument("--model", default="large-v3", help="Modèle Whisper")
    parser.add_argument("--language", "-l", default=None, help="Langue forcée (fr, ar)")
    
    # Arguments d'intention
    parser.add_argument("--api-key", help="Clé API OpenAI")
    parser.add_argument("--llm-model", default="gpt-4", help="Modèle LLM")
    
    # Arguments serveur
    parser.add_argument("--host", default="0.0.0.0", help="Hôte du serveur")
    parser.add_argument("--port", type=int, default=7860, help="Port du serveur")
    parser.add_argument("--share", action="store_true", help="Créer un lien public (Gradio)")
    
    args = parser.parse_args()
    
    # Affichage du banner
    print("""
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║   🎤 ASSISTANT VOCAL SENIOR TUNISIEN                         ║
    ║   Hackathon ENICARthage                                      ║
    ║   Contact: marwa.rokbani@enicar.ucar.tn                     ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """)
    
    # Exécution selon le mode
    modes = {
        "full": run_full_pipeline,
        "chunk": run_chunking,
        "transcribe": run_transcription,
        "intent": run_intent_extraction,
        "demo": run_demo,
        "api": run_api,
        "dataset": create_dataset
    }
    
    if args.mode in modes:
        modes[args.mode](args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
