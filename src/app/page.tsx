'use client'

import { useState, useRef, useEffect, useCallback } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { ScrollArea } from '@/components/ui/scroll-area'
import { 
  Mic, 
  Upload, 
  Play, 
  Square, 
  Loader2, 
  CheckCircle2, 
  AlertCircle,
  Calendar,
  Phone,
  Cloud,
  Clock,
  Pill,
  AlertTriangle,
  Users,
  MessageSquare,
  Radio,
  HelpCircle,
  Volume2,
  History,
  BarChart3,
  Trash2,
  Sparkles
} from 'lucide-react'

// Types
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

interface HistoryItem {
  id: string
  transcription: string
  intent: IntentResult
  timestamp: string
}

// Intent icons mapping
const intentIcons: Record<string, React.ReactNode> = {
  rappel_medical: <Calendar className="w-5 h-5" />,
  appel_telephonique: <Phone className="w-5 h-5" />,
  meteo: <Cloud className="w-5 h-5" />,
  heure: <Clock className="w-5 h-5" />,
  medicament: <Pill className="w-5 h-5" />,
  urgence: <AlertTriangle className="w-5 h-5" />,
  contact: <Users className="w-5 h-5" />,
  message: <MessageSquare className="w-5 h-5" />,
  radio: <Radio className="w-5 h-5" />,
  autre: <HelpCircle className="w-5 h-5" />
}

const intentColors: Record<string, string> = {
  rappel_medical: 'bg-blue-500',
  appel_telephonique: 'bg-green-500',
  meteo: 'bg-cyan-500',
  heure: 'bg-purple-500',
  medicament: 'bg-orange-500',
  urgence: 'bg-red-500',
  contact: 'bg-pink-500',
  message: 'bg-indigo-500',
  radio: 'bg-yellow-500',
  autre: 'bg-gray-500'
}

// Sample phrases for demo
const SAMPLE_PHRASES = [
  { text: "Euh... rappelle-moi... demain matin... le docteur... à 10h", intent: "rappel_medical" },
  { text: "Appelle mon fils s'il te plaît", intent: "appel_telephonique" },
  { text: "Quelle heure il est?", intent: "heure" },
  { text: "Donne-moi la météo de demain", intent: "meteo" },
  { text: "C'est quand mon médicament?", intent: "medicament" },
  { text: "Chnouwa el météo demain?", intent: "meteo" },
  { text: "Envoie un message à ma fille", intent: "message" },
  { text: "Mets la radio", intent: "radio" },
]

// Simulated intent extraction
const simulateIntentExtraction = (text: string): IntentResult => {
  const lowerText = text.toLowerCase()
  
  let intent = 'autre'
  let subject: string | null = null
  let time: string | null = null
  
  if (lowerText.includes('rappel') || lowerText.includes('docteur') || lowerText.includes('médecin') || lowerText.includes('rendez-vous')) {
    intent = 'rappel_medical'
    if (lowerText.includes('docteur') || lowerText.includes('médecin')) subject = 'docteur'
    if (lowerText.includes('demain')) time = 'demain'
  } else if (lowerText.includes('appelle') || lowerText.includes('téléphone') || lowerText.includes('jabni')) {
    intent = 'appel_telephonique'
    if (lowerText.includes('fils')) subject = 'fils'
    if (lowerText.includes('fille')) subject = 'fille'
  } else if (lowerText.includes('météo') || lowerText.includes('temps') || lowerText.includes('haoua')) {
    intent = 'meteo'
    if (lowerText.includes('demain')) time = 'demain'
  } else if (lowerText.includes('heure') || lowerText.includes('waqt')) {
    intent = 'heure'
    time = 'maintenant'
  } else if (lowerText.includes('médicament') || lowerText.includes('pilule') || lowerText.includes('dowa')) {
    intent = 'medicament'
    time = 'prochaine dose'
  } else if (lowerText.includes('urgence') || lowerText.includes('secours') || lowerText.includes('aide')) {
    intent = 'urgence'
  } else if (lowerText.includes('contact') || lowerText.includes('numéro')) {
    intent = 'contact'
  } else if (lowerText.includes('message') || lowerText.includes('sms')) {
    intent = 'message'
    if (lowerText.includes('fille')) subject = 'fille'
  } else if (lowerText.includes('radio') || lowerText.includes('musique')) {
    intent = 'radio'
  }
  
  const hasArabic = /[\u0600-\u06FF]/.test(text)
  const language = hasArabic ? 'mixed' : 'fr'
  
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
    confidence: `${Math.floor(Math.random() * 15) + 85}%`,
    language,
    action_to_execute: actions[intent]
  }
}

const getIntentDescription = (intent: string): string => {
  const descriptions: Record<string, string> = {
    rappel_medical: 'Créer un rappel médical',
    appel_telephonique: 'Passer un appel',
    meteo: 'Demander la météo',
    heure: "Demander l'heure",
    medicament: 'Rappel médicaments',
    urgence: "Appel d'urgence",
    contact: 'Gérer les contacts',
    message: 'Envoyer un message',
    radio: 'Écouter la radio',
    autre: 'Autre demande'
  }
  return descriptions[intent] || 'Intention non reconnue'
}

export default function Home() {
  // State
  const [isRecording, setIsRecording] = useState(false)
  const [isProcessing, setIsProcessing] = useState(false)
  const [audioUrl, setAudioUrl] = useState<string | null>(null)
  const [transcription, setTranscription] = useState<string>('')
  const [intentResult, setIntentResult] = useState<IntentResult | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [recordingTime, setRecordingTime] = useState(0)
  const [status, setStatus] = useState('Prêt')
  const [history, setHistory] = useState<HistoryItem[]>([])
  const [activeTab, setActiveTab] = useState('record')
  
  // Stats
  const [stats, setStats] = useState({
    totalProcessed: 0,
    byIntent: {} as Record<string, number>,
    avgConfidence: 0
  })
  
  // Refs
  const mediaRecorderRef = useRef<MediaRecorder | null>(null)
  const audioChunksRef = useRef<Blob[]>([])
  const timerRef = useRef<NodeJS.Timeout | null>(null)
  
  // Load history from localStorage
  useEffect(() => {
    const savedHistory = localStorage.getItem('voiceAssistantHistory')
    if (savedHistory) {
      try {
        setHistory(JSON.parse(savedHistory))
      } catch (e) {
        console.error('Failed to load history:', e)
      }
    }
  }, [])
  
  // Save history to localStorage
  useEffect(() => {
    if (history.length > 0) {
      localStorage.setItem('voiceAssistantHistory', JSON.stringify(history.slice(-50)))
    }
    // Update stats
    const byIntent: Record<string, number> = {}
    let totalConfidence = 0
    history.forEach(item => {
      byIntent[item.intent.intent] = (byIntent[item.intent.intent] || 0) + 1
      totalConfidence += parseInt(item.intent.confidence)
    })
    setStats({
      totalProcessed: history.length,
      byIntent,
      avgConfidence: history.length > 0 ? totalConfidence / history.length : 0
    })
  }, [history])
  
  // Start recording
  const startRecording = useCallback(async () => {
    try {
      setError(null)
      setTranscription('')
      setIntentResult(null)
      setAudioUrl(null)
      
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      const mediaRecorder = new MediaRecorder(stream, { mimeType: 'audio/webm' })
      
      mediaRecorderRef.current = mediaRecorder
      audioChunksRef.current = []
      
      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data)
        }
      }
      
      mediaRecorder.onstop = () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' })
        const url = URL.createObjectURL(audioBlob)
        setAudioUrl(url)
        stream.getTracks().forEach(track => track.stop())
      }
      
      mediaRecorder.start()
      setIsRecording(true)
      setStatus('Enregistrement en cours...')
      setRecordingTime(0)
      
      timerRef.current = setInterval(() => {
        setRecordingTime(prev => prev + 1)
      }, 1000)
      
    } catch (err) {
      setError('Impossible d\'accéder au microphone. Vérifiez les permissions.')
      console.error('Error accessing microphone:', err)
    }
  }, [])
  
  // Stop recording
  const stopRecording = useCallback(() => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop()
      setIsRecording(false)
      setStatus('Enregistrement terminé')
      
      if (timerRef.current) {
        clearInterval(timerRef.current)
      }
    }
  }, [isRecording])
  
  // Process audio
  const processAudio = useCallback(async () => {
    if (!audioUrl) return
    
    setIsProcessing(true)
    setError(null)
    setStatus('Traitement en cours...')
    
    try {
      const response = await fetch(audioUrl)
      const audioBlob = await response.blob()
      
      const formData = new FormData()
      formData.append('file', audioBlob, 'recording.webm')
      
      try {
        const apiResponse = await fetch('/api/process', {
          method: 'POST',
          body: formData
        })
        
        if (apiResponse.ok) {
          const result: ProcessingResult = await apiResponse.json()
          setTranscription(result.transcription.text)
          setIntentResult(result.intent)
          addToHistory(result.transcription.text, result.intent)
          setStatus('Traitement terminé ✓')
        } else {
          throw new Error('API non disponible')
        }
      } catch {
        // Fallback demo mode
        setStatus('Mode démo - Simulation...')
        await new Promise(resolve => setTimeout(resolve, 1500))
        
        const randomTranscription = SAMPLE_PHRASES[Math.floor(Math.random() * SAMPLE_PHRASES.length)].text
        setTranscription(randomTranscription)
        
        const intent = simulateIntentExtraction(randomTranscription)
        setIntentResult(intent)
        addToHistory(randomTranscription, intent)
        setStatus('Traitement terminé ✓ (mode démo)')
      }
      
    } catch (err) {
      setError('Erreur lors du traitement audio')
      console.error('Processing error:', err)
    } finally {
      setIsProcessing(false)
    }
  }, [audioUrl])
  
  // Try sample phrase
  const trySamplePhrase = useCallback((phrase: typeof SAMPLE_PHRASES[0]) => {
    setTranscription(phrase.text)
    const intent = simulateIntentExtraction(phrase.text)
    setIntentResult(intent)
    addToHistory(phrase.text, intent)
    setStatus('Exemple testé ✓')
  }, [])
  
  // Add to history
  const addToHistory = (text: string, intent: IntentResult) => {
    const newItem: HistoryItem = {
      id: Date.now().toString(),
      transcription: text,
      intent,
      timestamp: new Date().toISOString()
    }
    setHistory(prev => [...prev, newItem])
  }
  
  // Clear history
  const clearHistory = () => {
    setHistory([])
    localStorage.removeItem('voiceAssistantHistory')
  }
  
  // Handle file upload
  const handleFileUpload = useCallback(async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (!file) return
    
    setError(null)
    setTranscription('')
    setIntentResult(null)
    
    const url = URL.createObjectURL(file)
    setAudioUrl(url)
    setStatus('Fichier chargé')
  }, [])
  
  // Clean up on unmount
  useEffect(() => {
    return () => {
      if (timerRef.current) {
        clearInterval(timerRef.current)
      }
      if (audioUrl) {
        URL.revokeObjectURL(audioUrl)
      }
    }
  }, [audioUrl])
  
  // Format time
  const formatTime = (seconds: number): string => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
  }
  
  // Format date
  const formatDate = (isoString: string): string => {
    const date = new Date(isoString)
    return date.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' })
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-sm border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 bg-gradient-to-br from-blue-500 to-purple-600 rounded-xl flex items-center justify-center shadow-lg">
                <Volume2 className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">Assistant Vocal Senior</h1>
                <p className="text-sm text-gray-500">Tunisie - Derja/Français</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Badge variant="outline" className="text-sm py-1 px-3 hidden sm:flex">
                <Sparkles className="w-3 h-3 mr-1" /> Whisper + LLM
              </Badge>
              <Badge className="bg-gradient-to-r from-blue-500 to-purple-600 text-white text-sm py-1 px-3">
                Hackathon ENICARthage
              </Badge>
            </div>
          </div>
        </div>
      </header>
      
      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 py-8">
        {/* Hero Section */}
        <div className="text-center mb-8">
          <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
            🎤 Comprends-moi comme une grand-mère de 72 ans
          </h2>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Assistant vocal adapté aux personnes âgées tunisiennes. 
            Comprend les hésitations, le mélange Derja/Français, et les voix tremblantes.
          </p>
        </div>
        
        {/* Stats Bar */}
        {stats.totalProcessed > 0 && (
          <div className="mb-6 p-4 bg-gradient-to-r from-blue-500 to-purple-600 rounded-xl text-white">
            <div className="flex items-center justify-between flex-wrap gap-4">
              <div className="flex items-center gap-6">
                <div className="flex items-center gap-2">
                  <BarChart3 className="w-5 h-5" />
                  <span className="font-medium">{stats.totalProcessed} commandes analysées</span>
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-5 h-5" />
                  <span className="font-medium">{Math.round(stats.avgConfidence)}% confiance moyenne</span>
                </div>
              </div>
            </div>
          </div>
        )}
        
        {/* Error Display */}
        {error && (
          <Alert variant="destructive" className="mb-6">
            <AlertCircle className="h-4 w-4" />
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}
        
        {/* Main Interface */}
        <div className="grid lg:grid-cols-3 gap-6">
          {/* Left Column - Input */}
          <div className="lg:col-span-2 space-y-6">
            {/* Recording Card */}
            <Card className="overflow-hidden">
              <CardHeader className="bg-gradient-to-r from-blue-500 to-purple-600 text-white">
                <CardTitle className="flex items-center gap-2">
                  <Mic className="w-5 h-5" />
                  Entrée Audio
                </CardTitle>
                <CardDescription className="text-blue-100">
                  Enregistrez ou uploadez un fichier audio
                </CardDescription>
              </CardHeader>
              <CardContent className="p-6">
                <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
                  <TabsList className="grid w-full grid-cols-3 mb-6">
                    <TabsTrigger value="record" className="text-base py-3">
                      🎙️ Enregistrer
                    </TabsTrigger>
                    <TabsTrigger value="upload" className="text-base py-3">
                      📁 Uploader
                    </TabsTrigger>
                    <TabsTrigger value="examples" className="text-base py-3">
                      ✨ Exemples
                    </TabsTrigger>
                  </TabsList>
                  
                  {/* Record Tab */}
                  <TabsContent value="record" className="space-y-6">
                    <div className="flex flex-col items-center gap-6">
                      <button
                        onClick={isRecording ? stopRecording : startRecording}
                        disabled={isProcessing}
                        className={`
                          w-40 h-40 rounded-full flex items-center justify-center
                          transition-all duration-300 transform hover:scale-105
                          ${isRecording 
                            ? 'bg-red-500 hover:bg-red-600 animate-pulse' 
                            : 'bg-gradient-to-br from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700'
                          }
                          shadow-xl hover:shadow-2xl
                          disabled:opacity-50 disabled:cursor-not-allowed
                        `}
                      >
                        {isRecording ? (
                          <Square className="w-12 h-12 text-white" />
                        ) : (
                          <Mic className="w-16 h-16 text-white" />
                        )}
                      </button>
                      
                      {isRecording && (
                        <div className="text-center">
                          <p className="text-4xl font-mono text-red-500 font-bold">
                            {formatTime(recordingTime)}
                          </p>
                          <p className="text-sm text-gray-500 mt-1">Enregistrement en cours...</p>
                        </div>
                      )}
                      
                      <p className="text-lg text-gray-600 text-center font-medium">
                        {isRecording ? 'Cliquez pour arrêter' : 'Cliquez pour enregistrer'}
                      </p>
                    </div>
                  </TabsContent>
                  
                  {/* Upload Tab */}
                  <TabsContent value="upload" className="space-y-4">
                    <div className="border-2 border-dashed border-gray-300 rounded-xl p-12 text-center hover:border-blue-400 transition-colors">
                      <input
                        type="file"
                        accept="audio/*"
                        onChange={handleFileUpload}
                        className="hidden"
                        id="audio-upload"
                      />
                      <label htmlFor="audio-upload" className="cursor-pointer">
                        <Upload className="w-16 h-16 mx-auto text-gray-400 mb-4" />
                        <p className="text-xl font-medium text-gray-600">
                          Cliquez pour sélectionner un fichier
                        </p>
                        <p className="text-sm text-gray-400 mt-2">
                          Formats supportés: WAV, MP3, M4A, OGG, WEBM
                        </p>
                      </label>
                    </div>
                  </TabsContent>
                  
                  {/* Examples Tab */}
                  <TabsContent value="examples" className="space-y-3">
                    <p className="text-sm text-gray-500 mb-4">Cliquez sur un exemple pour le tester:</p>
                    <div className="grid gap-2">
                      {SAMPLE_PHRASES.map((phrase, index) => (
                        <button
                          key={index}
                          onClick={() => trySamplePhrase(phrase)}
                          className="flex items-center gap-3 p-4 bg-gray-50 hover:bg-blue-50 rounded-lg text-left transition-colors border border-gray-200 hover:border-blue-300"
                        >
                          <div className={`p-2 rounded-lg ${intentColors[phrase.intent]} text-white`}>
                            {intentIcons[phrase.intent]}
                          </div>
                          <span className="text-gray-700 italic">{phrase.text}</span>
                        </button>
                      ))}
                    </div>
                  </TabsContent>
                </Tabs>
                
                {/* Audio Preview */}
                {audioUrl && (
                  <div className="mt-6 p-4 bg-gray-50 rounded-lg">
                    <p className="text-sm font-medium text-gray-700 mb-2">Audio enregistré:</p>
                    <audio src={audioUrl} controls className="w-full" />
                  </div>
                )}
                
                {/* Process Button */}
                {audioUrl && !isProcessing && activeTab !== 'examples' && (
                  <Button
                    onClick={processAudio}
                    className="w-full mt-6 py-6 text-lg bg-gradient-to-r from-green-500 to-emerald-600 hover:from-green-600 hover:to-emerald-700 shadow-lg"
                  >
                    <Play className="w-5 h-5 mr-2" />
                    Analyser avec Whisper
                  </Button>
                )}
                
                {/* Processing Indicator */}
                {isProcessing && (
                  <div className="mt-6 text-center">
                    <Loader2 className="w-10 h-10 animate-spin mx-auto text-blue-500" />
                    <p className="mt-2 text-gray-600 font-medium">{status}</p>
                    <Progress value={66} className="mt-4" />
                  </div>
                )}
              </CardContent>
            </Card>
            
            {/* Results Section */}
            {(transcription || intentResult) && (
              <div className="grid md:grid-cols-2 gap-4">
                {/* Transcription Card */}
                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-lg flex items-center gap-2">
                      📝 Transcription
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="min-h-[80px] p-4 bg-gray-50 rounded-lg">
                      {transcription ? (
                        <p className="text-lg leading-relaxed">{transcription}</p>
                      ) : (
                        <p className="text-gray-400 italic">En attente...</p>
                      )}
                    </div>
                  </CardContent>
                </Card>
                
                {/* Intent Result Card */}
                <Card className={intentResult ? 'border-2 border-blue-300' : ''}>
                  <CardHeader className={intentResult ? 'bg-blue-50 pb-2' : 'pb-2'}>
                    <CardTitle className="text-lg flex items-center gap-2">
                      🎯 Intention
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    {intentResult ? (
                      <div className="space-y-3">
                        <div className="flex items-center gap-3">
                          <div className={`p-2 rounded-lg ${intentColors[intentResult.intent]} text-white`}>
                            {intentIcons[intentResult.intent]}
                          </div>
                          <div>
                            <Badge className="text-sm">
                              {intentResult.intent.replace('_', ' ').toUpperCase()}
                            </Badge>
                            <p className="text-xs text-gray-500 mt-1">{intentResult.intent_description}</p>
                          </div>
                        </div>
                        
                        <div className="p-3 bg-gradient-to-r from-green-50 to-emerald-50 rounded-lg border border-green-200">
                          <p className="text-sm text-green-800">{intentResult.action_to_execute}</p>
                        </div>
                        
                        <div className="grid grid-cols-3 gap-2 text-xs">
                          <div className="text-center p-2 bg-gray-50 rounded">
                            <p className="text-gray-500">Sujet</p>
                            <p className="font-medium">{intentResult.subject || '-'}</p>
                          </div>
                          <div className="text-center p-2 bg-gray-50 rounded">
                            <p className="text-gray-500">Temps</p>
                            <p className="font-medium">{intentResult.time || '-'}</p>
                          </div>
                          <div className="text-center p-2 bg-gray-50 rounded">
                            <p className="text-gray-500">Confiance</p>
                            <p className="font-medium text-green-600">{intentResult.confidence}</p>
                          </div>
                        </div>
                      </div>
                    ) : (
                      <p className="text-gray-400 italic text-center py-4">En attente...</p>
                    )}
                  </CardContent>
                </Card>
              </div>
            )}
            
            {/* JSON Output */}
            {intentResult && (
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm flex items-center gap-2">
                    💻 JSON Output
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <pre className="p-4 bg-gray-900 text-green-400 rounded-lg overflow-x-auto text-xs max-h-40">
                    {JSON.stringify(intentResult, null, 2)}
                  </pre>
                </CardContent>
              </Card>
            )}
          </div>
          
          {/* Right Column - History & Commands */}
          <div className="space-y-6">
            {/* Intent Categories */}
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">🎯 10 Commandes</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 gap-2">
                  {Object.entries(intentIcons).map(([intent, icon]) => (
                    <div
                      key={intent}
                      className={`
                        flex items-center gap-2 p-2 rounded-lg text-sm transition-colors
                        ${intentResult?.intent === intent ? 'bg-blue-100 border-2 border-blue-500' : 'bg-gray-50 hover:bg-gray-100'}
                      `}
                    >
                      <span className={intentColors[intent].replace('bg-', 'text-')}>{icon}</span>
                      <span className="capitalize truncate">{intent.replace('_', ' ')}</span>
                      {stats.byIntent[intent] > 0 && (
                        <Badge variant="secondary" className="ml-auto text-xs">
                          {stats.byIntent[intent]}
                        </Badge>
                      )}
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
            
            {/* History */}
            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-lg flex items-center gap-2">
                  <History className="w-5 h-5" />
                  Historique
                </CardTitle>
                {history.length > 0 && (
                  <Button variant="ghost" size="sm" onClick={clearHistory}>
                    <Trash2 className="w-4 h-4" />
                  </Button>
                )}
              </CardHeader>
              <CardContent>
                <ScrollArea className="h-64">
                  {history.length > 0 ? (
                    <div className="space-y-2">
                      {history.slice().reverse().map((item) => (
                        <div key={item.id} className="p-3 bg-gray-50 rounded-lg">
                          <div className="flex items-center gap-2 mb-1">
                            <div className={`p-1 rounded ${intentColors[item.intent.intent]} text-white`}>
                              <span className="w-3 h-3 block">{intentIcons[item.intent.intent]}</span>
                            </div>
                            <Badge variant="outline" className="text-xs">
                              {item.intent.intent.replace('_', ' ')}
                            </Badge>
                            <span className="text-xs text-gray-400 ml-auto">
                              {formatDate(item.timestamp)}
                            </span>
                          </div>
                          <p className="text-sm text-gray-600 truncate italic">
                            "{item.transcription}"
                          </p>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-gray-400 text-center py-8">
                      Aucun historique
                    </p>
                  )}
                </ScrollArea>
              </CardContent>
            </Card>
          </div>
        </div>
        
        {/* Footer */}
        <div className="mt-12 text-center">
          <Card className="inline-block">
            <CardContent className="py-4 px-6">
              <p className="text-sm text-gray-600">
                <strong>Équipe:</strong> ENICARthage | 
                <strong> Contact:</strong>{' '}
                <a href="mailto:marwa.rokbani@enicar.ucar.tn" className="text-blue-600 hover:underline">
                  marwa.rokbani@enicar.ucar.tn
                </a>
              </p>
            </CardContent>
          </Card>
        </div>
      </div>
    </main>
  )
}
