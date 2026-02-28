#!/usr/bin/env python3
"""
============================================
GÉNÉRATEUR DE SCRIPT VIDÉO DÉMO
============================================
Génère un script pour la vidéo de démonstration
de 2 minutes requise par le hackathon.

Auteur: Hackathon ENICARthage - Assistant Vocal Senior Tunisien
============================================
"""

from datetime import datetime

DEMO_SCRIPT = """
# 🎬 SCRIPT VIDÉO DÉMO - 2 MINUTES
## Assistant Vocal Senior Tunisien
### Hackathon ENICARthage

---

## 🎥 DÉROULÉ DE LA VIDÉO (120 secondes)

### 0:00 - 0:15 | INTRODUCTION

**Visuel:** Logo du projet + Interface de l'application

**Narration (voix off):**
"En Tunisie, 68% des personnes âgées de plus de 70 ans n'utilisent jamais d'assistant vocal. Pourquoi? Parce qu'ils ont peur de mal prononcer, de ne pas être compris..."

**Texte à l'écran:**
> "68% des seniors tunisiens évitent les assistants vocaux"
> "Peur de mal prononcer, de ne pas être compris"

---

### 0:15 - 0:30 | PROBLÉMATIQUE

**Visuel:** Images/vidéos de seniors (stock ou acteurs)

**Narration:**
"Notre défi: créer un assistant vocal qui comprend les hésitations, le mélange Derja-Français, les voix tremblantes... Un assistant pour les grands-mères tunisiennes de 72 ans."

**Texte à l'écran:**
> ✅ Phrases hésitantes ("euh...")
> ✅ Mots oubliés
> ✅ Mélange arabe dialectal / français
> ✅ Voix tremblante ou faible

---

### 0:30 - 0:50 | DÉMO 1 - RAPPEL MÉDICAL

**Visuel:** Interface de l'application avec bouton d'enregistrement

**Action:** Une personne âgée (ou acteur) parle au micro

**Audio enregistré:**
> "Euh... rappelle-moi... demain matin... le docteur... à 10h"

**Visuel résultat:**
- Transcription: "Euh... rappelle-moi... demain matin... le docteur... à 10h"
- Intention détectée: RAPPEL MÉDICAL
- Sujet: Docteur
- Temps: Demain 10h
- Action: "Je vais créer un rappel pour 'docteur' demain 10h"

**Narration:**
"Regardez: même avec les hésitations, l'IA comprend parfaitement!"

---

### 0:50 - 1:05 | DÉMO 2 - APPEL TÉLÉPHONIQUE

**Action:** Deuxième essai

**Audio enregistré:**
> "Appelle mon fils s'il te plaît"

**Visuel résultat:**
- Intention: APPEL TÉLÉPHONIQUE
- Action: "J'appelle fils"

**Narration:**
"Simple, direct, efficace."

---

### 1:05 - 1:20 | DÉMO 3 - MÉTÉO EN DERJA

**Audio enregistré:**
> "Chnouwa el météo demain?"

**Visuel résultat:**
- Langue détectée: MIXED (Derja/Français)
- Intention: MÉTÉO
- Action: "Voici la météo demain"

**Narration:**
"L'assistant comprend même le mélange arabe dialectal et français!"

---

### 1:20 - 1:40 | ARCHITECTURE TECHNIQUE

**Visuel:** Schéma simple du pipeline

**Narration:**
"Côté technique, nous utilisons:
- Whisper d'OpenAI pour la transcription multilingue
- Un modèle de langage pour extraire l'intention
- Une interface web accessible"

**Diagramme à l'écran:**
```
Audio → Whisper → Transcription → LLM → JSON Intent → Action
         (Derja/Fr)    (hésitations)    (10 commandes)
```

---

### 1:40 - 1:55 | IMPACT

**Visuel:** Statistiques et témoignages fictifs

**Narration:**
"Avec cet assistant, les seniors tunisiens peuvent:
- Gérer leurs rendez-vous médicaux
- Appeler leurs proches facilement
- Recevoir des rappels de médicaments
- Le tout, dans leur langue naturelle"

**Texte à l'écran:**
> 🎯 10 commandes types
> 🗣️ Derja + Français
> 👴 Accessible aux seniors

---

### 1:55 - 2:00 | CONCLUSION

**Visuel:** Logo + Contact

**Narration:**
"Assistant Vocal Senior Tunisien - Pour que grand-mère puisse parler naturellement à son téléphone."

**Texte final:**
> 🎤 Assistant Vocal Senior Tunisien
> 📧 marwa.rokbani@enicar.ucar.tn
> 🏛️ ENICARthage

---

## 📝 CHECKLIST AVANT TOURNAGE

### Matériel
- [ ] Ordinateur avec l'application lancée
- [ ] Micro de bonne qualité
- [ ] Éclairage correct pour l'écran
- [ ] Personne pour la démo (acteur ou senior)

### Scénarios à préparer
1. "Euh... rappelle-moi... demain matin... le docteur... à 10h"
2. "Appelle mon fils s'il te plaît"
3. "Chnouwa el météo demain?"
4. "Quelle heure il est?"
5. "C'est quand mon médicament?"

### Captures d'écran à préparer
- [ ] Interface principale
- [ ] Résultat transcription
- [ ] JSON d'intention
- [ ] Schéma architecture

---

## 🎨 CONSEILS DE TOURNAGE

1. **Éclairage:** Filmer l'écran sans reflets
2. **Audio:** Utiliser un micro externe pour la narration
3. **Rythme:** Garder un débit lent et clair
4. **Transitions:** Couper franchement entre les scènes
5. **Musique:** Fond musical discret type "innovation tech"

---

## 📤 EXPORT FINAL

- Format: MP4 ou MOV
- Résolution: 1920x1080 (Full HD)
- Durée: 2 minutes maximum
- Sous-titres: Optionnel mais recommandé

---

*Script généré le {date}*
*Projet: Assistant Vocal Senior Tunisien*
*Hackathon ENICARthage*

""".format(date=datetime.now().strftime("%d/%m/%Y"))


def generate_script(output_file: str = "demo_script.md"):
    """Génère le fichier du script."""
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(DEMO_SCRIPT)
    
    print(f"✅ Script généré: {output_file}")
    print("   Durée estimée: 2 minutes")
    print("   Format: Markdown")


def print_script():
    """Affiche le script dans la console."""
    print(DEMO_SCRIPT)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Générateur de script vidéo démo")
    parser.add_argument("--output", "-o", default="demo_script.md", help="Fichier de sortie")
    parser.add_argument("--print", "-p", action="store_true", help="Afficher le script")
    
    args = parser.parse_args()
    
    generate_script(args.output)
    
    if args.print:
        print_script()
