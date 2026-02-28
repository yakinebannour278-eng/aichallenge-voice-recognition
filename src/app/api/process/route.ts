import { NextRequest, NextResponse } from 'next/server'

// Types for the response
interface TranscriptionResult {
  text: string
  language: string
  language_probability: number
  duration_seconds: number
  hesitations_detected: number
}

interface IntentResult {
  success: boolean
  intent: string
  intent_description: string
  subject: string | null
  time: string | null
  confidence: string
  language: string
  action_to_execute: string
}

interface ProcessingResult {
  success: boolean
  transcription: TranscriptionResult
  intent: IntentResult
  timestamp: string
}

// Intent extraction simulation for demo mode
function simulateIntentExtraction(text: string): IntentResult {
  const lowerText = text.toLowerCase()
  
  let intent = 'autre'
  let subject: string | null = null
  let time: string | null = null
  
  // Simple keyword matching
  if (lowerText.includes('rappel') || lowerText.includes('docteur') || lowerText.includes('médecin') || lowerText.includes('rendez-vous')) {
    intent = 'rappel_medical'
    if (lowerText.includes('docteur') || lowerText.includes('médecin')) subject = 'docteur'
    if (lowerText.includes('demain')) time = 'demain'
  } else if (lowerText.includes('appelle') || lowerText.includes('téléphone')) {
    intent = 'appel_telephonique'
    if (lowerText.includes('fils')) subject = 'fils'
    if (lowerText.includes('fille')) subject = 'fille'
  } else if (lowerText.includes('météo') || lowerText.includes('temps') || lowerText.includes('pluie')) {
    intent = 'meteo'
    if (lowerText.includes('demain')) time = 'demain'
  } else if (lowerText.includes('heure')) {
    intent = 'heure'
    time = 'maintenant'
  } else if (lowerText.includes('médicament') || lowerText.includes('pilule')) {
    intent = 'medicament'
    time = 'prochaine dose'
  } else if (lowerText.includes('urgence') || lowerText.includes('secours') || lowerText.includes('aide')) {
    intent = 'urgence'
  } else if (lowerText.includes('contact') || lowerText.includes('numéro')) {
    intent = 'contact'
  } else if (lowerText.includes('message') || lowerText.includes('sms')) {
    intent = 'message'
  } else if (lowerText.includes('radio') || lowerText.includes('musique')) {
    intent = 'radio'
  }
  
  // Detect language
  const hasArabic = /[\u0600-\u06FF]/.test(text)
  const language = hasArabic ? 'mixed' : 'fr'
  
  // Generate action
  const actions: Record<string, string> = {
    rappel_medical: `Je vais créer un rappel pour '${subject || 'votre rendez-vous'}' ${time || ''}`,
    appel_telephonique: `J'appelle ${subject || 'le contact'}`,
    meteo: `Voici la météo ${time || "d'aujourd'hui"}`,
    heure: `Il est ${new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' })}`,
    medicament: `Rappel médicament: ${subject || 'votre traitement'} ${time || ''}`,
    urgence: "J'appelle les secours immédiatement!",
    contact: `Recherche du contact: ${subject || ''}`,
    message: `Message à envoyer à ${subject || 'votre contact'}`,
    radio: "Je mets la radio pour vous",
    autre: "Pouvez-vous répéter votre demande?"
  }
  
  return {
    success: true,
    intent,
    intent_description: getIntentDescription(intent),
    subject,
    time,
    confidence: '85%',
    language,
    action_to_execute: actions[intent]
  }
}

function getIntentDescription(intent: string): string {
  const descriptions: Record<string, string> = {
    rappel_medical: 'Créer un rappel médical (médecin, rendez-vous)',
    appel_telephonique: 'Passer un appel téléphonique',
    meteo: 'Demander la météo',
    heure: "Demander l'heure actuelle",
    medicament: 'Rappel ou information sur les médicaments',
    urgence: "Appel d'urgence ou situation critique",
    contact: 'Gérer les contacts (ajouter, modifier, chercher)',
    message: 'Envoyer un message (SMS, WhatsApp)',
    radio: 'Écouter la radio ou de la musique',
    autre: 'Autre commande non classifiée'
  }
  return descriptions[intent] || 'Intention non reconnue'
}

export async function POST(request: NextRequest) {
  try {
    const formData = await request.formData()
    const audioFile = formData.get('file') as File | null
    
    if (!audioFile) {
      return NextResponse.json(
        { error: 'No audio file provided' },
        { status: 400 }
      )
    }
    
    // For demo mode, we simulate transcription
    // In production, this would call the Python Whisper API
    
    // Simulated transcriptions for demo (in real app, this would come from Whisper)
    const simulatedTranscriptions = [
      "Euh... rappelle-moi... demain matin... le docteur... à 10h",
      "Appelle mon fils s'il te plaît",
      "Quelle heure il est?",
      "Donne-moi la météo de demain",
      "C'est quand mon médicament?",
      "J'ai besoin de la radio",
      "Envoie un message à ma fille",
      "Chnouwa el météo demain?",
    ]
    
    // Random selection for demo
    const transcription = simulatedTranscriptions[Math.floor(Math.random() * simulatedTranscriptions.length)]
    
    // Create transcription result
    const transcriptionResult: TranscriptionResult = {
      text: transcription,
      language: /[\u0600-\u06FF]/.test(transcription) ? 'mixed' : 'fr',
      language_probability: 0.95,
      duration_seconds: 5.2,
      hesitations_detected: (transcription.match(/euh|uh|um/gi) || []).length
    }
    
    // Extract intent
    const intentResult = simulateIntentExtraction(transcription)
    
    // Final result
    const result: ProcessingResult = {
      success: true,
      transcription: transcriptionResult,
      intent: intentResult,
      timestamp: new Date().toISOString()
    }
    
    return NextResponse.json(result)
    
  } catch (error) {
    console.error('Processing error:', error)
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    )
  }
}

export async function GET() {
  return NextResponse.json({
    message: '🎤 Assistant Vocal Senior Tunisien API',
    version: '1.0.0',
    endpoints: {
      'POST /api/process': 'Process audio file and return transcription + intent'
    }
  })
}
