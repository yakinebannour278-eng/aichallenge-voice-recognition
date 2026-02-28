#!/usr/bin/env python3
"""
============================================
ÉTAPE 1 : CHUNKING AUDIO
============================================
Découpe automatique de fichiers audio longs en segments
de 5-15 secondes en coupant sur les silences.

Auteur: Hackathon ENICARthage - Assistant Vocal Senior Tunisien
============================================
"""

import os
import logging
from pathlib import Path
from typing import List, Tuple, Optional
from dataclasses import dataclass

from pydub import AudioSegment
from pydub.silence import detect_nonsilent
from tqdm import tqdm

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ChunkConfig:
    """Configuration pour le découpage audio."""
    min_chunk_duration: int = 5      # Durée minimale en secondes
    max_chunk_duration: int = 15     # Durée maximale en secondes
    silence_thresh_db: int = -40     # Seuil de silence en dB
    silence_duration: int = 500      # Durée minimale de silence en ms
    keep_silence: int = 200          # Silence à garder autour des chunks en ms
    target_sample_rate: int = 16000  # Sample rate cible (optimal pour Whisper)
    output_format: str = "wav"       # Format de sortie


class AudioChunker:
    """
    Classe pour découper des fichiers audio longs en segments courts.
    Optimisé pour la préparation de datasets d'entraînement de seniors.
    """
    
    def __init__(self, config: Optional[ChunkConfig] = None):
        self.config = config or ChunkConfig()
        self.stats = {
            "total_files": 0,
            "total_chunks": 0,
            "total_duration_seconds": 0
        }
    
    def load_audio(self, file_path: str) -> AudioSegment:
        """
        Charge un fichier audio et le convertit au format optimal.
        
        Args:
            file_path: Chemin vers le fichier audio
            
        Returns:
            AudioSegment: Segment audio chargé
        """
        logger.info(f"Chargement de: {file_path}")
        
        # Détection du format
        ext = Path(file_path).suffix.lower().replace(".", "")
        
        # Chargement avec pydub
        audio = AudioSegment.from_file(file_path, format=ext if ext else None)
        
        # Conversion stéréo vers mono (meilleur pour la transcription)
        if audio.channels > 1:
            audio = audio.set_channels(1)
        
        # Resampling à 16kHz (optimal pour Whisper)
        audio = audio.set_frame_rate(self.config.target_sample_rate)
        
        logger.info(f"Audio chargé: {len(audio)/1000:.2f}s, {audio.channels}ch, {audio.frame_rate}Hz")
        
        return audio
    
    def detect_speech_segments(self, audio: AudioSegment) -> List[Tuple[int, int]]:
        """
        Détecte les segments de parole (non-silence) dans l'audio.
        
        Args:
            audio: Segment audio à analyser
            
        Returns:
            Liste de tuples (début_ms, fin_ms) pour chaque segment de parole
        """
        logger.info("Détection des segments de parole...")
        
        # Ajustement automatique du seuil de silence
        silence_thresh = self.config.silence_thresh_db
        if audio.dBFS < -30:  # Audio très calme
            silence_thresh = audio.dBFS - 10
            logger.info(f"Seuil de silence ajusté à: {silence_thresh}dB")
        
        # Détection des segments non-silencieux
        nonsilent_segments = detect_nonsilent(
            audio,
            min_silence_len=self.config.silence_duration,
            silence_thresh=silence_thresh,
            seek_step=50  # Précision de détection
        )
        
        logger.info(f"Segments de parole détectés: {len(nonsilent_segments)}")
        
        return nonsilent_segments
    
    def merge_short_segments(
        self, 
        segments: List[Tuple[int, int]], 
        audio: AudioSegment
    ) -> List[Tuple[int, int]]:
        """
        Fusionne les segments trop courts pour créer des chunks de durée optimale.
        
        Args:
            segments: Liste des segments détectés
            audio: Audio complet
            
        Returns:
            Liste de segments fusionnés
        """
        if not segments:
            return []
        
        merged = []
        current_start, current_end = segments[0]
        min_duration_ms = self.config.min_chunk_duration * 1000
        max_duration_ms = self.config.max_chunk_duration * 1000
        
        for start, end in segments[1:]:
            potential_duration = end - current_start
            
            # Si l'ajout du segment suivant ne dépasse pas max_duration
            if potential_duration <= max_duration_ms:
                current_end = end
            else:
                # Sauvegarder le segment actuel s'il est assez long
                if current_end - current_start >= min_duration_ms:
                    merged.append((current_start, current_end))
                current_start, current_end = start, end
        
        # Dernier segment
        if current_end - current_start >= min_duration_ms:
            merged.append((current_start, current_end))
        
        # Vérification finale et ajustement des segments trop longs
        final_segments = []
        for start, end in merged:
            duration = end - start
            if duration > max_duration_ms:
                # Diviser en plusieurs segments
                num_splits = duration // max_duration_ms + 1
                split_duration = duration // num_splits
                for i in range(num_splits):
                    split_start = start + i * split_duration
                    split_end = min(start + (i + 1) * split_duration, end)
                    if split_end - split_start >= min_duration_ms:
                        final_segments.append((split_start, split_end))
            else:
                final_segments.append((start, end))
        
        return final_segments
    
    def chunk_audio(
        self, 
        audio: AudioSegment, 
        segments: List[Tuple[int, int]]
    ) -> List[AudioSegment]:
        """
        Découpe l'audio selon les segments détectés.
        
        Args:
            audio: Audio complet
            segments: Segments temporels
            
        Returns:
            Liste de segments audio
        """
        chunks = []
        keep_silence = self.config.keep_silence
        
        for start, end in segments:
            # Ajouter un peu de silence autour pour préserver le contexte
            chunk_start = max(0, start - keep_silence)
            chunk_end = min(len(audio), end + keep_silence)
            
            chunk = audio[chunk_start:chunk_end]
            chunks.append(chunk)
        
        return chunks
    
    def save_chunks(
        self, 
        chunks: List[AudioSegment], 
        output_dir: str, 
        base_name: str
    ) -> List[str]:
        """
        Sauvegarde les chunks audio dans le répertoire de sortie.
        
        Args:
            chunks: Liste de segments audio
            output_dir: Répertoire de sortie
            base_name: Nom de base pour les fichiers
            
        Returns:
            Liste des chemins des fichiers créés
        """
        os.makedirs(output_dir, exist_ok=True)
        saved_paths = []
        
        for i, chunk in enumerate(chunks):
            filename = f"{base_name}_chunk_{i+1:04d}.{self.config.output_format}"
            filepath = os.path.join(output_dir, filename)
            
            chunk.export(
                filepath,
                format=self.config.output_format,
                parameters=["-ar", str(self.config.target_sample_rate)]
            )
            saved_paths.append(filepath)
        
        return saved_paths
    
    def process_file(
        self, 
        input_path: str, 
        output_dir: str
    ) -> List[str]:
        """
        Traite un fichier audio complet: chargement, découpage, sauvegarde.
        
        Args:
            input_path: Chemin du fichier audio source
            output_dir: Répertoire de sortie pour les chunks
            
        Returns:
            Liste des chemins des chunks créés
        """
        base_name = Path(input_path).stem
        
        # Chargement
        audio = self.load_audio(input_path)
        
        # Détection des segments de parole
        speech_segments = self.detect_speech_segments(audio)
        
        if not speech_segments:
            logger.warning(f"Aucun segment de parole détecté dans {input_path}")
            return []
        
        # Fusion des segments courts
        merged_segments = self.merge_short_segments(speech_segments, audio)
        
        # Découpage
        chunks = self.chunk_audio(audio, merged_segments)
        
        # Sauvegarde
        saved_paths = self.save_chunks(chunks, output_dir, base_name)
        
        # Statistiques
        self.stats["total_files"] += 1
        self.stats["total_chunks"] += len(chunks)
        self.stats["total_duration_seconds"] += len(audio) / 1000
        
        logger.info(f"Fichier traité: {len(chunks)} chunks créés")
        
        return saved_paths
    
    def process_directory(
        self, 
        input_dir: str, 
        output_dir: str,
        extensions: List[str] = [".mp3", ".wav", ".m4a", ".ogg", ".flac", ".mp4", ".mkv", ".avi"]
    ) -> List[str]:
        """
        Traite tous les fichiers audio d'un répertoire.
        
        Args:
            input_dir: Répertoire contenant les fichiers audio
            output_dir: Répertoire de sortie
            extensions: Extensions de fichiers à traiter
            
        Returns:
            Liste de tous les chunks créés
        """
        all_chunks = []
        input_path = Path(input_dir)
        
        # Recherche des fichiers
        files = []
        for ext in extensions:
            files.extend(input_path.glob(f"*{ext}"))
            files.extend(input_path.glob(f"*{ext.upper()}"))
        
        if not files:
            logger.warning(f"Aucun fichier audio trouvé dans {input_dir}")
            return []
        
        logger.info(f"Fichiers à traiter: {len(files)}")
        
        for file_path in tqdm(files, desc="Traitement des fichiers"):
            try:
                chunks = self.process_file(str(file_path), output_dir)
                all_chunks.extend(chunks)
            except Exception as e:
                logger.error(f"Erreur lors du traitement de {file_path}: {e}")
        
        self._print_stats()
        
        return all_chunks
    
    def _print_stats(self):
        """Affiche les statistiques de traitement."""
        logger.info("=" * 50)
        logger.info("STATISTIQUES DE CHUNKING")
        logger.info(f"Fichiers traités: {self.stats['total_files']}")
        logger.info(f"Chunks créés: {self.stats['total_chunks']}")
        logger.info(f"Durée totale: {self.stats['total_duration_seconds']/60:.2f} minutes")
        logger.info("=" * 50)


def main():
    """Point d'entrée principal pour le chunking."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Chunking audio pour seniors tunisiens")
    parser.add_argument("--input", "-i", required=True, help="Fichier ou répertoire audio source")
    parser.add_argument("--output", "-o", default="data/output_chunks", help="Répertoire de sortie")
    parser.add_argument("--min-duration", type=int, default=5, help="Durée minimale des chunks (secondes)")
    parser.add_argument("--max-duration", type=int, default=15, help="Durée maximale des chunks (secondes)")
    parser.add_argument("--silence-thresh", type=int, default=-40, help="Seuil de silence (dB)")
    
    args = parser.parse_args()
    
    config = ChunkConfig(
        min_chunk_duration=args.min_duration,
        max_chunk_duration=args.max_duration,
        silence_thresh_db=args.silence_thresh
    )
    
    chunker = AudioChunker(config)
    
    if os.path.isfile(args.input):
        chunker.process_file(args.input, args.output)
    elif os.path.isdir(args.input):
        chunker.process_directory(args.input, args.output)
    else:
        logger.error(f"Le chemin {args.input} n'existe pas")


if __name__ == "__main__":
    main()
