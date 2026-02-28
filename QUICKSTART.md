# 🚀 Guide de Démarrage Rapide

## Installation en 3 étapes

### 1. Prérequis Système

```bash
# Ubuntu/Debian
sudo apt update && sudo apt install -y ffmpeg python3-pip python3-venv

# macOS
brew install ffmpeg python3
```

### 2. Installation Python

```bash
cd python_pipeline

# Créer l'environnement virtuel
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# ou venv\Scripts\activate  # Windows

# Installer les dépendances
pip install -r requirements.txt
```

### 3. Lancer l'application

```bash
# Interface Gradio (recommandée pour la démo)
python main.py --mode demo

# L'interface sera accessible sur http://localhost:7860
```

---

## Utilisation Rapide

### Pipeline Complet

```bash
# Placer vos fichiers audio dans data/input_audio/
# Puis exécuter:
python main.py --mode full --input data/input_audio/ --output results/
```

### API FastAPI

```bash
python main.py --mode api --port 8000

# Documentation: http://localhost:8000/docs
```

### Interface Next.js

```bash
# Dans le répertoire principal
bun run dev

# Interface: http://localhost:3000
```

---

## Exemples de Commandes Vocales

| Commande | Intention |
|----------|-----------|
| "Euh... rappelle-moi... demain le docteur" | `rappel_medical` |
| "Appelle mon fils" | `appel_telephonique` |
| "Quelle heure il est?" | `heure` |
| "Donne-moi la météo" | `meteo` |
| "C'est quand mon médicament?" | `medicament` |

---

## Structure des Fichiers

```
python_pipeline/
├── main.py              # Script principal
├── app_gradio.py        # Interface Gradio
├── api_server.py        # API REST
├── requirements.txt     # Dépendances
└── data/
    ├── input_audio/     # Vos fichiers audio
    ├── output_chunks/   # Segments découpés
    └── transcriptions/  # Résultats JSON
```

---

## Configuration API OpenAI (optionnel)

Pour une extraction d'intention plus précise:

```bash
export OPENAI_API_KEY="sk-votre-cle"
```

---

## Problèmes Courants

### Erreur: "ffmpeg not found"
Installez ffmpeg: `sudo apt install ffmpeg` ou `brew install ffmpeg`

### Erreur: "CUDA out of memory"
Utilisez un modèle plus petit: `python main.py --mode demo --model small`

### L'interface ne se charge pas
Vérifiez que le port 7860 est disponible ou utilisez `--port 8080`

---

## Contact

**Équipe:** ENICARthage  
**Email:** marwa.rokbani@enicar.ucar.tn
