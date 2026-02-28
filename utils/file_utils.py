#!/usr/bin/env python3
"""
============================================
UTILITAIRES
============================================
Fonctions utilitaires pour le pipeline.

Auteur: Hackathon ENICARthage - Assistant Vocal Senior Tunisien
============================================
"""

import os
import json
import hashlib
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any

logger = logging.getLogger(__name__)


def ensure_dir(path: str) -> str:
    """Crée un répertoire s'il n'existe pas."""
    Path(path).mkdir(parents=True, exist_ok=True)
    return path


def get_file_hash(file_path: str) -> str:
    """Calcule le hash MD5 d'un fichier."""
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def save_json(data: Any, file_path: str) -> None:
    """Sauvegarde des données en JSON."""
    ensure_dir(os.path.dirname(file_path))
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_json(file_path: str) -> Any:
    """Charge des données depuis un JSON."""
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_audio_files(directory: str) -> List[str]:
    """Liste tous les fichiers audio d'un répertoire."""
    extensions = {".wav", ".mp3", ".m4a", ".ogg", ".flac", ".mp4", ".mkv", ".avi"}
    files = []
    
    for item in Path(directory).iterdir():
        if item.is_file() and item.suffix.lower() in extensions:
            files.append(str(item))
    
    return sorted(files)


def format_duration(seconds: float) -> str:
    """Formate une durée en secondes vers HH:MM:SS."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def clean_text(text: str) -> str:
    """Nettoie un texte transcrit."""
    import re
    
    # Suppression des caractères parasites
    text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
    
    # Normalisation des espaces
    text = ' '.join(text.split())
    
    return text.strip()


def contains_arabic(text: str) -> bool:
    """Vérifie si un texte contient de l'arabe."""
    import re
    return bool(re.search(r'[\u0600-\u06FF]', text))


def detect_language_mix(text: str) -> Dict[str, float]:
    """
    Détecte le mélange de langues dans un texte.
    
    Returns:
        Dict avec les proportions de chaque langue
    """
    import re
    
    # Comptage des caractères par langue
    arabic_chars = len(re.findall(r'[\u0600-\u06FF]', text))
    latin_chars = len(re.findall(r'[a-zA-Zéèêëàâäùûüôöîïç]', text))
    total = arabic_chars + latin_chars
    
    if total == 0:
        return {"arabic": 0.0, "french": 0.0, "mixed": False}
    
    arabic_ratio = arabic_chars / total
    french_ratio = latin_chars / total
    
    return {
        "arabic": arabic_ratio,
        "french": french_ratio,
        "mixed": 0.3 <= arabic_ratio <= 0.7
    }


class ProgressTracker:
    """Tracker de progression pour les longues opérations."""
    
    def __init__(self, total: int, description: str = "Progression"):
        self.total = total
        self.current = 0
        self.description = description
        self.start_time = datetime.now()
    
    def update(self, n: int = 1):
        """Met à jour la progression."""
        self.current += n
        self._display()
    
    def _display(self):
        """Affiche la progression."""
        elapsed = (datetime.now() - self.start_time).total_seconds()
        if self.current > 0:
            eta = elapsed * (self.total - self.current) / self.current
            eta_str = format_duration(eta)
        else:
            eta_str = "??:??"
        
        percent = (self.current / self.total) * 100 if self.total > 0 else 0
        logger.info(f"{self.description}: {self.current}/{self.total} ({percent:.1f}%) - ETA: {eta_str}")


class CacheManager:
    """Gestionnaire de cache pour les transcriptions."""
    
    def __init__(self, cache_dir: str = ".cache"):
        self.cache_dir = cache_dir
        ensure_dir(cache_dir)
    
    def get_cache_path(self, file_path: str, operation: str) -> str:
        """Retourne le chemin du fichier de cache."""
        file_hash = get_file_hash(file_path)
        return os.path.join(self.cache_dir, f"{file_hash}_{operation}.json")
    
    def get(self, file_path: str, operation: str) -> Optional[Any]:
        """Récupère une valeur du cache."""
        cache_path = self.get_cache_path(file_path, operation)
        if os.path.exists(cache_path):
            return load_json(cache_path)
        return None
    
    def set(self, file_path: str, operation: str, data: Any) -> None:
        """Stocke une valeur dans le cache."""
        cache_path = self.get_cache_path(file_path, operation)
        save_json(data, cache_path)


if __name__ == "__main__":
    # Test des utilitaires
    print("Test des utilitaires...")
    
    # Test de détection de langue
    test_texts = [
        "Euh... rappelle-moi demain le docteur",
        "Chnouwa el météo demain?",
        "Il est quelle heure mdrili?"
    ]
    
    for text in test_texts:
        result = detect_language_mix(text)
        print(f"{text}: {result}")
