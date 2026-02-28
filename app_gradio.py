#!/usr/bin/env python3
"""
============================================
ÉTAPE 4 : INTERFACE UTILISATEUR GRADIO
============================================
Interface web pour l'assistant vocal senior tunisien.
Permet l'enregistrement audio et la transcription en temps réel.

Auteur: Hackathon ENICARthage - Assistant Vocal Senior Tunisien
============================================
"""

import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple

import gradio as gr
import numpy as np

# Ajout des modules au path
sys.path.insert(0, str(Path(__file__).parent))

from audio.chunker import AudioChunker, ChunkConfig
from transcription.whisper_transcriber import WhisperTranscriber, WhisperConfig
from intent.intent_extractor import IntentExtractor, format_for_demo, INTENT_CATEGORIES

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SeniorVoiceAssistant:
    """
    Assistant vocal principal pour seniors tunisiens.
    Intègre tous les composants du pipeline.
    """
    
    def __init__(
        self,
        whisper_model: str = "large-v3",
        llm_model: str = "gpt-4",
        api_key: str = None
    ):
        logger.info("Initialisation de l'Assistant Vocal Senior...")
        
        # Configuration Whisper
        whisper_config = WhisperConfig(model_size=whisper_model)
        self.transcriber = WhisperTranscriber(whisper_config)
        
        # Extracteur d'intention
        self.intent_extractor = IntentExtractor(api_key=api_key, model=llm_model)
        
        # Historique des interactions
        self.history = []
        
        logger.info("Assistant initialisé avec succès!")
    
    def process_audio(
        self,
        audio_path: str,
        save_history: bool = True
    ) -> Tuple[str, str, str, str]:
        """
        Traite un fichier audio et retourne les résultats.
        
        Args:
            audio_path: Chemin vers le fichier audio
            save_history: Sauvegarder dans l'historique
            
        Returns:
            Tuple (transcription, json_intent, action, status)
        """
        try:
            # Vérification du fichier
            if not audio_path or not os.path.exists(audio_path):
                return "", "", "", "❌ Erreur: Fichier audio non trouvé"
            
            logger.info(f"Traitement de: {audio_path}")
            
            # 1. Transcription
            transcription_result = self.transcriber.transcribe(audio_path)
            transcription = transcription_result.text
            
            if not transcription.strip():
                return transcription, "{}", "❌ Aucune parole détectée", "Erreur"
            
            # 2. Extraction d'intention
            intent_result = self.intent_extractor.extract(transcription)
            
            # 3. Formatage pour la démo
            demo_output = format_for_demo(intent_result)
            json_output = json.dumps(demo_output, ensure_ascii=False, indent=2)
            
            # 4. Action à exécuter
            action = demo_output.get("action_to_execute", "")
            
            # 5. Status
            status = f"✅ Succès | Langue: {intent_result.detected_language} | Confiance: {intent_result.confidence:.0%}"
            
            # 6. Historique
            if save_history:
                self.history.append({
                    "timestamp": datetime.now().isoformat(),
                    "audio_file": os.path.basename(audio_path),
                    "transcription": transcription,
                    "intent": demo_output["intent"],
                    "confidence": intent_result.confidence
                })
            
            return transcription, json_output, action, status
            
        except Exception as e:
            logger.error(f"Erreur traitement: {e}")
            return "", "{}", "", f"❌ Erreur: {str(e)}"
    
    def get_history(self) -> str:
        """Retourne l'historique des interactions."""
        if not self.history:
            return "Aucune interaction enregistrée."
        
        output = []
        for entry in self.history[-10:]:  # Dernières 10 interactions
            output.append(f"[{entry['timestamp']}] {entry['transcription']} → {entry['intent']}")
        
        return "\n".join(output)


# Instance globale de l'assistant
assistant = None


def initialize_assistant(whisper_model: str, llm_api_key: str = None):
    """Initialise l'assistant global."""
    global assistant
    assistant = SeniorVoiceAssistant(
        whisper_model=whisper_model,
        api_key=llm_api_key
    )
    return "✅ Assistant initialisé!"


def process_audio_file(audio_file):
    """Callback pour traiter un fichier audio uploadé."""
    global assistant
    if assistant is None:
        initialize_assistant("large-v3")
    
    if audio_file is None:
        return "En attente d'audio...", "{}", "", "❌ Aucun fichier fourni"
    
    return assistant.process_audio(audio_file)


def process_microphone(audio):
    """Callback pour traiter l'audio du microphone."""
    global assistant
    if assistant is None:
        initialize_assistant("large-v3")
    
    if audio is None:
        return "En attente d'enregistrement...", "{}", "", "❌ Aucun enregistrement"
    
    # Gradio retourne (sample_rate, audio_data) pour le microphone
    if isinstance(audio, tuple):
        sample_rate, audio_data = audio
        
        # Sauvegarde temporaire
        temp_path = f"/tmp/recording_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
        
        # Conversion en fichier WAV
        import soundfile as sf
        sf.write(temp_path, audio_data, sample_rate)
        
        return assistant.process_audio(temp_path)
    
    return assistant.process_audio(audio)


def get_intent_info(intent_name: str) -> str:
    """Retourne les informations sur une intention."""
    if intent_name in INTENT_CATEGORIES:
        info = INTENT_CATEGORIES[intent_name]
        examples = "\n".join([f"• {ex}" for ex in info.get("examples", [])])
        return f"**Description:** {info['description']}\n\n**Exemples:**\n{examples}"
    return "Intention non trouvée"


# ============================================
# INTERFACE GRADIO
# ============================================

def create_interface():
    """Crée l'interface Gradio."""
    
    # CSS personnalisé pour le thème senior-friendly
    custom_css = """
    .gradio-container {
        font-family: 'Arial', sans-serif !important;
        font-size: 18px !important;
    }
    .big-button button {
        font-size: 24px !important;
        padding: 20px 40px !important;
        min-height: 80px !important;
    }
    .result-box {
        font-size: 20px !important;
        padding: 15px !important;
    }
    h1, h2, h3 {
        color: #1a5f7a !important;
    }
    .intent-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 15px;
        margin: 10px 0;
    }
    """
    
    with gr.Blocks(
        theme=gr.themes.Soft(
            primary_hue="blue",
            secondary_hue="purple",
            font=gr.themes.GoogleFont("Arial")
        ),
        css=custom_css,
        title="🎤 Assistant Vocal Senior Tunisien"
    ) as demo:
        
        # En-tête
        gr.Markdown("""
        # 🎤 Assistant Vocal pour Seniors Tunisiens
        ### Hackathon ENICARthage - Assistant Vocal Accessible
        
        **Comprend le mélange Français/Derja avec hésitations!**
        
        Exemple: *"Euh... rappelle-moi... demain matin... le docteur... à 10h"*
        """)
        
        with gr.Row():
            with gr.Column(scale=2):
                # Section Audio
                gr.Markdown("## 📢 Entrée Audio")
                
                with gr.Tab("🎙️ Enregistrer"):
                    mic_audio = gr.Audio(
                        sources=["microphone"],
                        type="filepath",
                        label="Parlez maintenant",
                        show_label=True,
                        elem_classes=["big-button"]
                    )
                    mic_btn = gr.Button(
                        "🔍 Analyser l'enregistrement",
                        variant="primary",
                        size="lg",
                        elem_classes=["big-button"]
                    )
                
                with gr.Tab("📁 Uploader"):
                    file_audio = gr.Audio(
                        sources=["upload"],
                        type="filepath",
                        label="Sélectionnez un fichier audio",
                        show_label=True
                    )
                    file_btn = gr.Button(
                        "🔍 Analyser le fichier",
                        variant="secondary",
                        size="lg"
                    )
            
            with gr.Column(scale=3):
                # Section Résultats
                gr.Markdown("## 📋 Résultats")
                
                status_box = gr.Textbox(
                    label="Statut",
                    interactive=False,
                    elem_classes=["result-box"]
                )
                
                transcription_box = gr.Textbox(
                    label="📝 Transcription",
                    lines=3,
                    interactive=False,
                    elem_classes=["result-box"],
                    placeholder="La transcription apparaîtra ici..."
                )
                
                intent_json = gr.Code(
                    label="🎯 Intention (JSON)",
                    language="json",
                    lines=10,
                    interactive=False
                )
                
                action_box = gr.Textbox(
                    label="⚡ Action à exécuter",
                    lines=2,
                    interactive=False,
                    elem_classes=["result-box"]
                )
        
        # Section Intention
        gr.Markdown("---")
        gr.Markdown("## 🎯 Types de Commandes Disponibles")
        
        with gr.Row():
            intent_dropdown = gr.Dropdown(
                choices=list(INTENT_CATEGORIES.keys()),
                label="Sélectionner une intention",
                value="rappel_medical"
            )
            intent_info = gr.Textbox(
                label="Détails",
                lines=5,
                interactive=False
            )
        
        # Boutons d'action
        intent_dropdown.change(
            fn=get_intent_info,
            inputs=[intent_dropdown],
            outputs=[intent_info]
        )
        
        mic_btn.click(
            fn=process_microphone,
            inputs=[mic_audio],
            outputs=[transcription_box, intent_json, action_box, status_box]
        )
        
        file_btn.click(
            fn=process_audio_file,
            inputs=[file_audio],
            outputs=[transcription_box, intent_json, action_box, status_box]
        )
        
        # Pied de page
        gr.Markdown("""
        ---
        ### 📊 À propos
        
        Cet assistant utilise:
        - **Whisper (large-v3)** pour la transcription multilingue Derja/Français
        - **LLM** pour l'extraction d'intention
        - Interface optimisée pour les personnes âgées
        
        **Équipe:** ENICARthage | **Contact:** marwa.rokbani@enicar.ucar.tn
        """)
        
        # Initialisation au chargement
        demo.load(
            fn=lambda: initialize_assistant("large-v3"),
            inputs=None,
            outputs=None
        )
    
    return demo


def launch_app(
    share: bool = False,
    server_name: str = "0.0.0.0",
    server_port: int = 7860
):
    """Lance l'application Gradio."""
    demo = create_interface()
    
    logger.info(f"Lancement de l'interface sur http://{server_name}:{server_port}")
    
    demo.launch(
        share=share,
        server_name=server_name,
        server_port=server_port,
        show_error=True,
        quiet=False
    )


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Interface Gradio pour Assistant Senior")
    parser.add_argument("--share", action="store_true", help="Créer un lien public")
    parser.add_argument("--port", type=int, default=7860, help="Port du serveur")
    parser.add_argument("--host", default="0.0.0.0", help="Hôte du serveur")
    parser.add_argument("--whisper-model", default="large-v3", help="Modèle Whisper")
    parser.add_argument("--api-key", help="Clé API OpenAI")
    
    args = parser.parse_args()
    
    # Configuration de l'API key
    if args.api_key:
        os.environ["OPENAI_API_KEY"] = args.api_key
    
    launch_app(
        share=args.share,
        server_name=args.host,
        server_port=args.port
    )
