#!/bin/bash
# ============================================
# START - Assistant Vocal Senior Tunisien
# Lancement rapide de l'application
# ============================================

echo "═══════════════════════════════════════════════════════════════"
echo "🎤 ASSISTANT VOCAL SENIOR TUNISIEN"
echo "   Hackathon ENICARthage"
echo "   Contact: marwa.rokbani@enicar.ucar.tn"
echo "═══════════════════════════════════════════════════════════════"
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "📦 Première installation..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    echo ""
fi

# Activate venv
source venv/bin/activate

echo "Choisissez le mode de lancement:"
echo ""
echo "  1) 🎨 Interface Gradio (Démo)"
echo "  2) 🌐 API FastAPI (Port 8000)"
echo "  3) 📊 Pipeline Complet"
echo "  4) 📁 Traiter les fichiers audio"
echo "  5) 📦 Créer le dataset annoté"
echo "  6) 🎬 Générer le script vidéo"
echo "  7) ❌ Quitter"
echo ""
read -p "Votre choix [1-7]: " choice

case $choice in
    1)
        echo ""
        echo "🎨 Lancement de l'interface Gradio..."
        python main.py --mode demo
        ;;
    2)
        echo ""
        echo "🌐 Lancement de l'API FastAPI..."
        echo "Documentation: http://localhost:8000/docs"
        python main.py --mode api --port 8000
        ;;
    3)
        echo ""
        echo "📊 Pipeline complet..."
        python main.py --mode full --input data/input_audio/ --output results/
        ;;
    4)
        echo ""
        echo "📁 Traitement des fichiers audio..."
        python process_audio.py --input data/input_audio/ --output data/output/
        ;;
    5)
        echo ""
        echo "📦 Création du dataset..."
        python main.py --mode dataset --input data/output_chunks/ --output dataset.csv
        ;;
    6)
        echo ""
        echo "🎬 Génération du script vidéo..."
        python generate_demo_script.py --output demo_video_script.md
        echo "✅ Script créé: demo_video_script.md"
        ;;
    7)
        echo ""
        echo "Au revoir! 👋"
        exit 0
        ;;
    *)
        echo ""
        echo "Choix invalide. Lancement de l'interface Gradio par défaut..."
        python main.py --mode demo
        ;;
esac
