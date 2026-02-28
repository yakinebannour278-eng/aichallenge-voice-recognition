#!/usr/bin/env python3
"""
============================================
GÉNÉRATEUR DE DONNÉES DE TEST
============================================
Crée des exemples de transcriptions simulées
pour la démonstration et les tests.

Auteur: Hackathon ENICARthage - Assistant Vocal Senior Tunisien
============================================
"""

import json
import random
from datetime import datetime
from typing import List, Dict

# Exemples de phrases typiques des seniors tunisiens
# Avec hésitations, mélange Derja/Français

SAMPLE_TRANSCRIPTIONS = [
    # Rappels médicaux
    {
        "text": "Euh... rappelle-moi... demain matin... le docteur... à 10h",
        "intent": "rappel_medical",
        "subject": "docteur",
        "time": "demain 10h",
        "hesitation_level": "high",
        "language_mix": "mixed"
    },
    {
        "text": "N'oublie pas... euh... mardi... l'hôpital... pour mon rendez-vous",
        "intent": "rappel_medical",
        "subject": "hôpital",
        "time": "mardi",
        "hesitation_level": "high",
        "language_mix": "fr"
    },
    {
        "text": "Rappelle-moi... le médecin... euh... la semaine prochaine",
        "intent": "rappel_medical",
        "subject": "médecin",
        "time": "la semaine prochaine",
        "hesitation_level": "medium",
        "language_mix": "fr"
    },
    {
        "text": "Ya wetni... goulili... mta3 el tabib... ghadwa",
        "intent": "rappel_medical",
        "subject": "tabib (médecin)",
        "time": "ghadwa (demain)",
        "hesitation_level": "low",
        "language_mix": "ar"
    },
    
    # Appels téléphoniques
    {
        "text": "Appelle... euh... mon fils... s'il te plaît",
        "intent": "appel_telephonique",
        "subject": "fils",
        "time": None,
        "hesitation_level": "medium",
        "language_mix": "fr"
    },
    {
        "text": "Téléphone à... ma fille... elle habite à Tunis",
        "intent": "appel_telephonique",
        "subject": "fille",
        "time": None,
        "hesitation_level": "low",
        "language_mix": "fr"
    },
    {
        "text": "Euh... jabni... 3la... khoya",
        "intent": "appel_telephonique",
        "subject": "khoya (mon frère)",
        "time": None,
        "hesitation_level": "high",
        "language_mix": "ar"
    },
    
    # Météo
    {
        "text": "Chnouwa... el météo... demain?",
        "intent": "meteo",
        "subject": "demain",
        "time": "demain",
        "hesitation_level": "low",
        "language_mix": "mixed"
    },
    {
        "text": "Est-ce qu'il va... euh... pleuvoir... aujourd'hui?",
        "intent": "meteo",
        "subject": "aujourd'hui",
        "time": "aujourd'hui",
        "hesitation_level": "medium",
        "language_mix": "fr"
    },
    {
        "text": "El haoua... kifesh... ghadwa?",
        "intent": "meteo",
        "subject": "ghadwa (demain)",
        "time": "ghadwa (demain)",
        "hesitation_level": "low",
        "language_mix": "ar"
    },
    
    # Heure
    {
        "text": "Quelle... euh... heure il est?",
        "intent": "heure",
        "subject": None,
        "time": "maintenant",
        "hesitation_level": "medium",
        "language_mix": "fr"
    },
    {
        "text": "9addesh... el waqt... tawa?",
        "intent": "heure",
        "subject": None,
        "time": "maintenant",
        "hesitation_level": "low",
        "language_mix": "ar"
    },
    
    # Médicaments
    {
        "text": "C'est quand... euh... mon médicament... du soir?",
        "intent": "medicament",
        "subject": "médicament du soir",
        "time": "soir",
        "hesitation_level": "medium",
        "language_mix": "fr"
    },
    {
        "text": "Rappelle-moi... les pilules... euh... pour le diabète",
        "intent": "medicament",
        "subject": "pilules diabète",
        "time": None,
        "hesitation_level": "medium",
        "language_mix": "fr"
    },
    {
        "text": "Eddowa... mta3... euh... el sehar... waqtech?",
        "intent": "medicament",
        "subject": "eddowa (médicament)",
        "time": None,
        "hesitation_level": "high",
        "language_mix": "ar"
    },
    
    # Urgence
    {
        "text": "J'ai besoin... d'aide! C'est urgent!",
        "intent": "urgence",
        "subject": "aide",
        "time": "maintenant",
        "hesitation_level": "low",
        "language_mix": "fr"
    },
    {
        "text": "Appelle... les secours! S'il te plaît!",
        "intent": "urgence",
        "subject": "secours",
        "time": "maintenant",
        "hesitation_level": "low",
        "language_mix": "fr"
    },
    
    # Contacts
    {
        "text": "Ajoute... euh... le numéro... de mon voisin",
        "intent": "contact",
        "subject": "voisin",
        "time": None,
        "hesitation_level": "medium",
        "language_mix": "fr"
    },
    {
        "text": "Quel est... le numéro... de ma nièce?",
        "intent": "contact",
        "subject": "nièce",
        "time": None,
        "hesitation_level": "low",
        "language_mix": "fr"
    },
    
    # Messages
    {
        "text": "Envoie un message... euh... à ma sœur... dis-lui que j'arrive",
        "intent": "message",
        "subject": "sœur",
        "time": None,
        "hesitation_level": "medium",
        "language_mix": "fr"
    },
    {
        "text": "SMS... à... euh... Ahmed... pour le rendez-vous",
        "intent": "message",
        "subject": "Ahmed",
        "time": None,
        "hesitation_level": "high",
        "language_mix": "fr"
    },
    
    # Radio
    {
        "text": "Mets... la radio... s'il te plaît",
        "intent": "radio",
        "subject": "radio",
        "time": None,
        "hesitation_level": "low",
        "language_mix": "fr"
    },
    {
        "text": "Je veux... écouter... euh... Radio Nationale",
        "intent": "radio",
        "subject": "Radio Nationale",
        "time": None,
        "hesitation_level": "medium",
        "language_mix": "fr"
    },
    {
        "text": "El radio... mta3... Tounes... jibha",
        "intent": "radio",
        "subject": "radio tunisienne",
        "time": None,
        "hesitation_level": "low",
        "language_mix": "ar"
    },
    
    # Autre / Non classifié
    {
        "text": "Euh... comment... je fais... pour...?",
        "intent": "autre",
        "subject": None,
        "time": None,
        "hesitation_level": "high",
        "language_mix": "fr"
    }
]


def generate_sample_dataset(output_file: str = "data/sample_dataset.json") -> List[Dict]:
    """
    Génère un dataset d'exemple avec variations.
    
    Returns:
        Liste d'échantillons au format JSON
    """
    
    dataset = []
    
    for i, sample in enumerate(SAMPLE_TRANSCRIPTIONS, 1):
        # Ajouter des variations
        confidence = random.uniform(0.70, 0.98)
        
        # Détection de la langue
        has_arabic = any('\u0600' <= c <= '\u06FF' for c in sample["text"])
        has_french = any(c.isalpha() and c.isascii() for c in sample["text"])
        
        if has_arabic and has_french:
            detected_lang = "mixed"
        elif has_arabic:
            detected_lang = "ar"
        else:
            detected_lang = "fr"
        
        entry = {
            "id": f"sample_{i:03d}",
            "audio_file": f"sample_{i:03d}.wav",
            "transcription": sample["text"],
            "language_detected": detected_lang,
            "language_probability": round(random.uniform(0.85, 0.99), 2),
            "duration_seconds": round(random.uniform(3.0, 12.0), 1),
            "hesitations_count": sample["text"].lower().count("euh") + sample["text"].count("..."),
            "intent": sample["intent"],
            "subject": sample["subject"],
            "time_reference": sample["time"],
            "confidence": f"{confidence:.0%}",
            "hesitation_level": sample["hesitation_level"],
            "language_mix": sample["language_mix"],
            "annotated": True,
            "annotator": "auto-generated",
            "annotation_date": datetime.now().isoformat()
        }
        
        dataset.append(entry)
    
    # Sauvegarder
    import os
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Dataset généré: {output_file}")
    print(f"   → {len(dataset)} échantillons")
    
    return dataset


def generate_csv_dataset(json_file: str, output_csv: str = "data/sample_dataset.csv"):
    """Convertit le dataset JSON en CSV pour l'annotation."""
    import csv
    
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    if not data:
        return
    
    fieldnames = list(data[0].keys())
    
    with open(output_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    
    print(f"✅ CSV généré: {output_csv}")


def print_statistics():
    """Affiche des statistiques sur les exemples."""
    
    print("\n" + "="*60)
    print("📊 STATISTIQUES DES ÉCHANTILLONS")
    print("="*60)
    
    # Par intention
    intents = {}
    for sample in SAMPLE_TRANSCRIPTIONS:
        intent = sample["intent"]
        intents[intent] = intents.get(intent, 0) + 1
    
    print("\n🎯 Par intention:")
    for intent, count in sorted(intents.items(), key=lambda x: -x[1]):
        print(f"   {intent}: {count}")
    
    # Par niveau d'hésitation
    hesitations = {}
    for sample in SAMPLE_TRANSCRIPTIONS:
        level = sample["hesitation_level"]
        hesitations[level] = hesitations.get(level, 0) + 1
    
    print("\n😯 Par niveau d'hésitation:")
    for level, count in hesitations.items():
        print(f"   {level}: {count}")
    
    # Par langue
    langs = {}
    for sample in SAMPLE_TRANSCRIPTIONS:
        lang = sample["language_mix"]
        langs[lang] = langs.get(lang, 0) + 1
    
    print("\n🌐 Par langue:")
    for lang, count in langs.items():
        print(f"   {lang}: {count}")
    
    print("\n" + "="*60)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Générateur de données de test")
    parser.add_argument("--output", "-o", default="data/sample_dataset.json", help="Fichier de sortie")
    parser.add_argument("--csv", action="store_true", help="Générer aussi en CSV")
    parser.add_argument("--stats", action="store_true", help="Afficher les statistiques")
    
    args = parser.parse_args()
    
    # Générer le dataset
    dataset = generate_sample_dataset(args.output)
    
    # Générer CSV si demandé
    if args.csv:
        csv_output = args.output.replace('.json', '.csv')
        generate_csv_dataset(args.output, csv_output)
    
    # Afficher les stats
    if args.stats:
        print_statistics()
    
    print(f"\n✅ Terminé! {len(dataset)} échantillons générés.")
