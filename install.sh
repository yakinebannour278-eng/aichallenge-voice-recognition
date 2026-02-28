#!/bin/bash
# ============================================
# Script d'installation - Assistant Vocal Senior Tunisien
# Hackathon ENICARthage
# ============================================

set -e

echo "================================================"
echo "🎤 ASSISTANT VOCAL SENIOR TUNISIEN"
echo "Installation des dépendances"
echo "================================================"

# Couleurs
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Vérification Python
echo -e "\n${YELLOW}Vérification de Python...${NC}"
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo -e "${GREEN}✓ $PYTHON_VERSION trouvé${NC}"
else
    echo -e "${RED}✗ Python3 non trouvé. Veuillez l'installer.${NC}"
    exit 1
fi

# Vérification pip
echo -e "\n${YELLOW}Vérification de pip...${NC}"
if command -v pip3 &> /dev/null; then
    echo -e "${GREEN}✓ pip3 trouvé${NC}"
else
    echo -e "${RED}✗ pip3 non trouvé. Veuillez l'installer.${NC}"
    exit 1
fi

# Vérification ffmpeg
echo -e "\n${YELLOW}Vérification de ffmpeg...${NC}"
if command -v ffmpeg &> /dev/null; then
    echo -e "${GREEN}✓ ffmpeg trouvé${NC}"
else
    echo -e "${YELLOW}! ffmpeg non trouvé. Installation...${NC}"
    if [[ "$OSTYPE" == "darwin"* ]]; then
        brew install ffmpeg
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        sudo apt-get update && sudo apt-get install -y ffmpeg
    else
        echo -e "${RED}Veuillez installer ffmpeg manuellement: https://ffmpeg.org/download.html${NC}"
    fi
fi

# Création de l'environnement virtuel
echo -e "\n${YELLOW}Création de l'environnement virtuel...${NC}"
cd python_pipeline
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Environnement virtuel créé${NC}"
else
    echo -e "${GREEN}✓ Environnement virtuel existe déjà${NC}"
fi

# Activation de l'environnement
echo -e "\n${YELLOW}Activation de l'environnement virtuel...${NC}"
source venv/bin/activate

# Mise à jour de pip
echo -e "\n${YELLOW}Mise à jour de pip...${NC}"
pip install --upgrade pip

# Installation des dépendances
echo -e "\n${YELLOW}Installation des dépendances Python...${NC}"
pip install -r requirements.txt

# Téléchargement du modèle Whisper
echo -e "\n${YELLOW}Téléchargement du modèle Whisper large-v3...${NC}"
python3 -c "import whisper; whisper.load_model('large-v3')" || echo -e "${YELLOW}Le modèle sera téléchargé au premier lancement${NC}"

# Création des répertoires de données
echo -e "\n${YELLOW}Création des répertoires de données...${NC}"
mkdir -p data/input_audio
mkdir -p data/output_chunks
mkdir -p data/transcriptions

# Vérification finale
echo -e "\n${GREEN}================================================${NC}"
echo -e "${GREEN}Installation terminée!${NC}"
echo -e "${GREEN}================================================${NC}"
echo ""
echo "Pour activer l'environnement:"
echo "  cd python_pipeline && source venv/bin/activate"
echo ""
echo "Pour lancer l'interface démo:"
echo "  python main.py --mode demo"
echo ""
echo "Pour lancer l'API:"
echo "  python main.py --mode api"
echo ""
echo "Pour le pipeline complet:"
echo "  python main.py --mode full --input audio/ --output results/"
echo ""
echo "Contact: marwa.rokbani@enicar.ucar.tn"
