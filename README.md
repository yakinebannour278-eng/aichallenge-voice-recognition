# 🎤 Assistant Vocal Senior Tunisien

## Hackathon ENICARthage - Assistant Vocal Accessible

Ce projet crée un assistant vocal adapté aux personnes âgées tunisiennes qui parlent un mélange de français et d'arabe dialectal (Derja).

### 🎯 Caractéristiques

- **Reconnaissance du code-switching** Derja/Français
- **Tolérance aux hésitations** ("euh...", "...")
- **Compréhension des voix tremblantes** ou faibles
- **Interface adaptée aux seniors** (grands boutons, texte lisible)
- **10 commandes types** : rappel médical, appel, météo, etc.

---

## 📦 Installation

### Prérequis Système

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install -y ffmpeg python3-pip python3-venv

# macOS
brew install ffmpeg python3

# Windows
# Téléchargez ffmpeg depuis https://ffmpeg.org/download.html
# Ajoutez-le au PATH
```

### Installation Python

```bash
# Créer un environnement virtuel
cd python_pipeline
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# ou venv\Scripts\activate  # Windows

# Installer les dépendances
pip install -r requirements.txt
```

### Télécharger le modèle Whisper

```bash
# Le modèle sera téléchargé automatiquement au premier lancement
# Ou manuellement:
python -c "import whisper; whisper.load_model('large-v3')"
```

---

## 🚀 Utilisation

### Mode Démo (Interface Gradio)

```bash
python main.py --mode demo

# Avec lien public (pour partager)
python main.py --mode demo --share

# Sur un port spécifique
python main.py --mode demo --port 8080
```

### Mode API (FastAPI)

```bash
python main.py --mode api --port 8000

# Documentation interactive: http://localhost:8000/docs
```

### Pipeline Complet

```bash
# Traitement complet d'un dossier audio
python main.py --mode full --input audio/ --output results/

# Cela exécute:
# 1. Chunking (découpage audio)
# 2. Transcription Whisper
# 3. Extraction d'intention via LLM
```

### Étape par Étape

```bash
# 1. Chunking
python main.py --mode chunk --input video.mp4 --output chunks/

# 2. Transcription
python main.py --mode transcribe --input chunks/ --output transcripts.json

# 3. Extraction d'intention
python main.py --mode intent --input transcripts.json --output intents.json
```

### Créer un Dataset Annoté

```bash
python main.py --mode dataset --input chunks/ --output dataset.csv
```

---

## 📁 Structure du Projet

```
python_pipeline/
├── main.py                 # Script principal
├── requirements.txt        # Dépendances Python
├── app_gradio.py          # Interface Gradio
├── api_server.py          # API FastAPI
├── audio/
│   └── chunker.py         # Module de découpage audio
├── transcription/
│   └── whisper_transcriber.py  # Module Whisper
├── intent/
│   └── intent_extractor.py     # Module extraction intention
├── utils/
│   └── file_utils.py      # Utilitaires
└── data/
    ├── input_audio/       # Audio source
    ├── output_chunks/     # Segments découpés
    └── transcriptions/    # Transcriptions JSON
```

---

## 🎯 Les 10 Commandes Supportées

| Intention | Description | Exemple |
|-----------|-------------|---------|
| `rappel_medical` | Créer un rappel médical | "Rappelle-moi le docteur demain à 10h" |
| `appel_telephonique` | Passer un appel | "Appelle mon fils" |
| `meteo` | Demander la météo | "Qu'est-ce qu'il fait demain?" |
| `heure` | Demander l'heure | "Quelle heure il est?" |
| `medicament` | Rappel médicaments | "C'est quand mon médicament?" |
| `urgence` | Appel d'urgence | "J'ai besoin d'aide!" |
| `contact` | Gérer les contacts | "Ajoute le numéro de ma fille" |
| `message` | Envoyer un message | "Envoie un SMS à mon fils" |
| `radio` | Écouter la radio | "Mets la radio" |
| `autre` | Autre demande | - |

---

## 🔧 Configuration

### Variables d'Environnement

```bash
# Clé API OpenAI (pour extraction d'intention avancée)
export OPENAI_API_KEY="sk-..."

# Cache Whisper (optionnel)
export WHISPER_CACHE="/path/to/cache"
```

### Modèles Whisper Disponibles

| Modèle | VRAM | Vitesse | Qualité |
|--------|------|---------|---------|
| tiny | ~1GB | Très rapide | Basique |
| base | ~1GB | Rapide | Correct |
| small | ~2GB | Moyen | Bon |
| medium | ~5GB | Lent | Très bon |
| large-v2 | ~10GB | Très lent | Excellent |
| **large-v3** | ~10GB | Très lent | **Meilleur** |

---

## 📊 Exemple de Résultat

**Input Audio:** "Euh... rappelle-moi... demain matin... le docteur... à 10h"

**Output JSON:**
```json
{
  "success": true,
  "intent": "rappel_medical",
  "intent_description": "Créer un rappel médical (médecin, rendez-vous)",
  "subject": "docteur",
  "time": "demain 10h",
  "confidence": "95%",
  "language": "mixed",
  "action_to_execute": "Je vais créer un rappel pour 'docteur' demain 10h"
}
```

---

## 🎬 Pour la Démo Vidéo (2 minutes)

1. **Préparation**: Préparer 3-4 exemples de commandes typiques
2. **Enregistrement**: Filmer l'interface avec l'audio
3. **Script suggéré**:
   - Montrer l'interface
   - Enregistrer "Euh... rappelle-moi demain le docteur"
   - Montrer la transcription et l'intention extraite
   - Montrer l'action générée
   - Répéter avec d'autres commandes

---

## 👥 Équipe

- **Organisation:** ENICARthage
- **Contact:** marwa.rokbani@enicar.ucar.tn

---

## 📜 Licence

Projet développé pour le Hackathon ENICARthage.

---

## 🙏 Remerciements

- OpenAI Whisper pour la reconnaissance vocale multilingue
- Gradio pour l'interface web simple
- La communauté open-source tunisienne
