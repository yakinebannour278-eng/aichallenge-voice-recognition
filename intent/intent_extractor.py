#!/usr/bin/env python3
"""
============================================
ÉTAPE 3 : EXTRACTION D'INTENTION (NLP/LLM)
============================================
Utilise un LLM pour extraire l'intention, le sujet
et le temps à partir de la transcription Derja/Français.

Auteur: Hackathon ENICARthage - Assistant Vocal Senior Tunisien
============================================
"""

import os
import json
import logging
import re
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import asyncio

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ============================================
# CONFIGURATION DES INTENTIONS
# ============================================

INTENT_CATEGORIES = {
    "rappel_medical": {
        "description": "Créer un rappel médical (médecin, rendez-vous)",
        "keywords_fr": ["rappel", "docteur", "médecin", "rendez-vous", "rdv", "hôpital", "clinique"],
        "keywords_ar": ["طبيب", "rendez-vous", "médecin", "médical"],
        "examples": [
            "Rappelle-moi mon rendez-vous chez le docteur demain",
            "Euh... demain matin... le docteur... à 10h",
            "N'oublie pas l'hôpital mardi"
        ]
    },
    "appel_telephonique": {
        "description": "Passer un appel téléphonique",
        "keywords_fr": ["appelle", "téléphone", "joindre", "contacter"],
        "keywords_ar": ["اتصل", "appelle"],
        "examples": [
            "Appelle mon fils",
            "Téléphone à ma fille",
            "Joins-moi le docteur"
        ]
    },
    "meteo": {
        "description": "Demander la météo",
        "keywords_fr": ["météo", "temps", "pluie", "soleil", "température", "chaud", "froid"],
        "keywords_ar": ["طقس", "شمس", "مطر"],
        "examples": [
            "Qu'est-ce qu'il fait demain?",
            "Est-ce qu'il va pleuvoir?",
            "Donne-moi la météo"
        ]
    },
    "heure": {
        "description": "Demander l'heure actuelle",
        "keywords_fr": ["heure", "quelle heure", "l'heure"],
        "keywords_ar": ["ساعة", "وقت"],
        "examples": [
            "Quelle heure il est?",
            "Donne-moi l'heure",
            "Il est quelle heure?"
        ]
    },
    "medicament": {
        "description": "Rappel ou information sur les médicaments",
        "keywords_fr": ["médicament", "pilule", "médic", "prescription", "dose"],
        "keywords_ar": ["دواء", "حبوب"],
        "examples": [
            "C'est quand mon médicament?",
            "Rappelle-moi les pilules du soir",
            "J'ai pris mon médicament?"
        ]
    },
    "urgence": {
        "description": "Appel d'urgence ou situation critique",
        "keywords_fr": ["urgence", "secours", "aide", "ambulance", "190", "198"],
        "keywords_ar": ["إسعاف", "نجدة", "مساعدة"],
        "examples": [
            "J'ai besoin d'aide!",
            "Appelle les secours",
            "C'est une urgence"
        ]
    },
    "contact": {
        "description": "Gérer les contacts (ajouter, modifier, chercher)",
        "keywords_fr": ["contact", "numéro", "ajoute", "nouveau contact"],
        "keywords_ar": ["رقم", "جهة اتصال"],
        "examples": [
            "Ajoute le numéro de mon fils",
            "Quel est le numéro de ma fille?",
            "Cherche le contact docteur"
        ]
    },
    "message": {
        "description": "Envoyer un message (SMS, WhatsApp)",
        "keywords_fr": ["message", "sms", "envoie", "texto", "whatsapp"],
        "keywords_ar": ["رسالة", "sms"],
        "examples": [
            "Envoie un message à mon fils",
            "Dis à ma fille que j'arrive",
            "SMS au docteur"
        ]
    },
    "radio": {
        "description": "Écouter la radio ou de la musique",
        "keywords_fr": ["radio", "musique", "écouter", "chanson", "station"],
        "keywords_ar": ["راديو", "موسيقى"],
        "examples": [
            "Mets la radio",
            "Je veux écouter de la musique",
            "Radio nationale"
        ]
    },
    "autre": {
        "description": "Autre commande non classifiée",
        "keywords_fr": [],
        "keywords_ar": [],
        "examples": []
    }
}


# ============================================
# PROMPT SYSTÈME POUR LE LLM
# ============================================

SYSTEM_PROMPT = """Tu es un assistant vocal spécialisé pour les personnes âgées tunisiennes. 
Tu analyses des phrases en mélange de français et d'arabe dialectal tunisien (Derja).

Les locuteurs sont des seniors qui:
- Hésitent beaucoup ("euh...", "...")
- Oublient des mots
- Ont une voix tremblante (transcription parfois imprécise)
- Mélangent français et derja naturellement

Ta tâche: Extraire l'intention de la phrase et retourner UNIQUEMENT un JSON valide.

Les intentions possibles sont:
- rappel_medical: Créer un rappel médical/rendez-vous
- appel_telephonique: Passer un appel
- meteo: Demander la météo
- heure: Demander l'heure
- medicament: Rappel de médicaments
- urgence: Appel d'urgence
- contact: Gestion de contacts
- message: Envoyer un message
- radio: Écouter radio/musique
- autre: Autre demande

FORMAT DE RÉPONSE OBLIGATOIRE (JSON uniquement, aucun autre texte):
{
    "intent": "<intention parmi les 10>",
    "subject": "<sujet de la demande, objet>",
    "time": "<référence temporelle extraite ou null>",
    "confidence": <score de 0 à 1>,
    "original_text": "<texte nettoyé>",
    "detected_language": "<fr/ar/mixed>"
}

EXEMPLES:

Input: "Euh... rappelle-moi... demain matin... le docteur... à 10h"
Output: {"intent": "rappel_medical", "subject": "docteur", "time": "demain 10h", "confidence": 0.95, "original_text": "rappelle-moi le docteur demain matin à 10h", "detected_language": "mixed"}

Input: "Appelle mon fils s'il te plaît"
Output: {"intent": "appel_telephonique", "subject": "fils", "time": null, "confidence": 0.98, "original_text": "appelle mon fils s'il te plaît", "detected_language": "fr"}

Input: "Chnouwa el météo demain?"
Output: {"intent": "meteo", "subject": "demain", "time": "demain", "confidence": 0.92, "original_text": "chnouwa el météo demain", "detected_language": "mixed"}

Input: "Il est quelle heure mdrili?"
Output: {"intent": "heure", "subject": null, "time": "maintenant", "confidence": 0.99, "original_text": "il est quelle heure", "detected_language": "mixed"}
"""


@dataclass
class IntentResult:
    """Résultat de l'extraction d'intention."""
    intent: str
    subject: Optional[str]
    time: Optional[str]
    confidence: float
    original_text: str
    detected_language: str
    raw_transcription: str
    timestamp: str


class IntentExtractor:
    """
    Extracteur d'intention utilisant un LLM.
    Supporte l'API z-ai-web-dev-sdk (disponible dans le projet).
    """
    
    def __init__(self, api_key: str = None, model: str = "gpt-4"):
        """
        Initialise l'extracteur.
        
        Args:
            api_key: Clé API (optionnel si utilise z-ai-web-dev-sdk)
            model: Modèle à utiliser
        """
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.model = model
        self.intent_categories = INTENT_CATEGORIES
        
    def extract(self, transcription: str) -> IntentResult:
        """
        Extrait l'intention d'une transcription.
        
        Args:
            transcription: Texte transcrit (peut contenir hésitations)
            
        Returns:
            IntentResult avec l'intention extraite
        """
        # Nettoyage basique
        cleaned_text = self._clean_transcription(transcription)
        
        # Appel au LLM
        llm_response = self._call_llm(cleaned_text)
        
        # Parsing de la réponse
        intent_data = self._parse_llm_response(llm_response)
        
        # Création du résultat
        result = IntentResult(
            intent=intent_data.get("intent", "autre"),
            subject=intent_data.get("subject"),
            time=intent_data.get("time"),
            confidence=intent_data.get("confidence", 0.5),
            original_text=intent_data.get("original_text", cleaned_text),
            detected_language=intent_data.get("detected_language", "mixed"),
            raw_transcription=transcription,
            timestamp=datetime.now().isoformat()
        )
        
        logger.info(f"Intention extraite: {result.intent} (confiance: {result.confidence:.2%})")
        
        return result
    
    def _clean_transcription(self, text: str) -> str:
        """Nettoie la transcription tout en préservant le sens."""
        # Suppression des répétitions excessives
        text = re.sub(r'\b(\w+)( \1){2,}', r'\1', text)
        
        # Normalisation des hésitations
        text = re.sub(r'\b(euh|uh|um|hm)+\b', '', text, flags=re.IGNORECASE)
        
        # Suppression des espaces multiples
        text = ' '.join(text.split())
        
        return text.strip()
    
    def _call_llm(self, text: str) -> str:
        """
        Appelle le LLM pour extraire l'intention.
        Utilise l'API z-ai-web-dev-sdk disponible dans le projet.
        """
        try:
            # Utilisation de l'API z-ai-web-dev-sdk
            import sys
            sys.path.insert(0, '/home/z/my-project')
            
            # Tenter d'importer le SDK
            try:
                pass  # SDK removed
            except ImportError:
                # Fallback vers OpenAI
                return self._call_openai(text)
            
            # TODO: Implémenter l'appel avec z-ai-web-dev-sdk
            # Pour l'instant, utiliser le fallback
            return self._call_openai(text)
            
        except Exception as e:
            logger.error(f"Erreur LLM: {e}")
            # Fallback vers extraction par règles
            return self._fallback_extraction(text)
    
    def _call_openai(self, text: str) -> str:
        """Appel à l'API OpenAI."""
        try:
            import openai
            
            client = openai.OpenAI(api_key=self.api_key)
            
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"Analyse cette phrase et retourne le JSON: {text}"}
                ],
                temperature=0.1,
                max_tokens=200,
                response_format={"type": "json_object"}
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Erreur OpenAI: {e}")
            return self._fallback_extraction(text)
    
    def _fallback_extraction(self, text: str) -> str:
        """
        Extraction par règles en cas d'indisponibilité du LLM.
        """
        text_lower = text.lower()
        
        # Détection de l'intention par mots-clés
        best_intent = "autre"
        best_score = 0
        
        for intent, data in self.intent_categories.items():
            score = 0
            for keyword in data.get("keywords_fr", []):
                if keyword.lower() in text_lower:
                    score += 1
            for keyword in data.get("keywords_ar", []):
                if keyword in text:
                    score += 1
            
            if score > best_score:
                best_score = score
                best_intent = intent
        
        # Extraction du temps
        time_patterns = [
            (r"demain\s*(matin|après-midi|soir)?", "demain"),
            (r"aujourd'hui", "aujourd'hui"),
            (r"à\s*(\d{1,2})\s*h(eure)?", r"à \1h"),
            (r"(\d{1,2})\s*h(eure)?", r"\1h"),
            (r"(lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche)", r"\1"),
            (r"dans\s*(\d+)\s*(minutes?|heures?|jours?)", r"dans \1 \2"),
        ]
        
        detected_time = None
        for pattern, replacement in time_patterns:
            match = re.search(pattern, text_lower)
            if match:
                detected_time = match.group(0)
                break
        
        # Détection de la langue
        has_french = bool(re.search(r'[a-zA-Zéèêëàâäùûüôöîïç]', text))
        has_arabic = bool(re.search(r'[\u0600-\u06FF]', text))
        
        if has_french and has_arabic:
            lang = "mixed"
        elif has_arabic:
            lang = "ar"
        else:
            lang = "fr"
        
        result = {
            "intent": best_intent,
            "subject": None,
            "time": detected_time,
            "confidence": 0.7 if best_score > 0 else 0.3,
            "original_text": text,
            "detected_language": lang
        }
        
        return json.dumps(result, ensure_ascii=False)
    
    def _parse_llm_response(self, response: str) -> Dict:
        """Parse la réponse JSON du LLM."""
        try:
            # Nettoyage du JSON
            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.endswith("```"):
                response = response[:-3]
            
            return json.loads(response)
        except json.JSONDecodeError:
            logger.warning("Réponse LLM non-JSON, extraction fallback")
            return self._fallback_extraction(response)
    
    def batch_extract(
        self, 
        transcriptions: List[str]
    ) -> List[IntentResult]:
        """
        Extrait les intentions de plusieurs transcriptions.
        
        Args:
            transcriptions: Liste de textes transcrits
            
        Returns:
            Liste de IntentResult
        """
        results = []
        for text in transcriptions:
            try:
                result = self.extract(text)
                results.append(result)
            except Exception as e:
                logger.error(f"Erreur extraction: {e}")
        
        return results


# ============================================
# FONCTIONS UTILITAIRES
# ============================================

def format_for_demo(result: IntentResult) -> Dict[str, Any]:
    """
    Formate le résultat pour l'affichage dans la démo.
    """
    return {
        "success": True,
        "intent": result.intent,
        "intent_description": INTENT_CATEGORIES.get(result.intent, {}).get("description", ""),
        "subject": result.subject,
        "time": result.time,
        "confidence": f"{result.confidence:.0%}",
        "language": result.detected_language,
        "action_to_execute": _get_action_description(result)
    }


def _get_action_description(result: IntentResult) -> str:
    """Génère une description de l'action à exécuter."""
    actions = {
        "rappel_medical": f"Je vais créer un rappel pour '{result.subject or 'votre rendez-vous'}' {result.time or ''}",
        "appel_telephonique": f"J'appelle {result.subject or 'le contact'}",
        "meteo": f"Voici la météo {result.time or "d'aujourd'hui"}",
        "heure": f"Il est {datetime.now().strftime('%H:%M')}",
        "medicament": f"Rappel médicament: {result.subject or 'votre traitement'} {result.time or ''}",
        "urgence": "J'appelle les secours immédiatement!",
        "contact": f"Recherche du contact: {result.subject or ''}",
        "message": f"Message à envoyer à {result.subject or 'votre contact'}",
        "radio": "Je mets la radio pour vous",
        "autre": "Pouvez-vous répéter votre demande?"
    }
    
    return actions.get(result.intent, "Action non déterminée")


def main():
    """Point d'entrée principal pour l'extraction d'intention."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Extraction d'intention pour seniors tunisiens")
    parser.add_argument("--text", "-t", required=True, help="Texte à analyser")
    parser.add_argument("--api-key", "-k", help="Clé API OpenAI")
    parser.add_argument("--model", "-m", default="gpt-4", help="Modèle LLM")
    
    args = parser.parse_args()
    
    extractor = IntentExtractor(api_key=args.api_key, model=args.model)
    result = extractor.extract(args.text)
    
    print(f"\n{'='*60}")
    print(f"TEXTE ORIGINAL: {result.raw_transcription}")
    print(f"TEXTE NETTOYÉ: {result.original_text}")
    print(f"{'='*60}")
    print(f"INTENTION: {result.intent}")
    print(f"SUJET: {result.subject}")
    print(f"TEMPS: {result.time}")
    print(f"CONFIANCE: {result.confidence:.0%}")
    print(f"LANGUE: {result.detected_language}")
    print(f"{'='*60}")
    
    # Format démo
    demo_output = format_for_demo(result)
    print(f"\nPour la démo:")
    print(json.dumps(demo_output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
