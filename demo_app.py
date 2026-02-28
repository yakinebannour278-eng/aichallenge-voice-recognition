import gradio as gr
import random
import time

DEMO_RESPONSES = {
    'sante': [
        'ان شاء الله خير، احنا موجودين لنساعدوك.',
        'ما عليك الا الراحة والشرب الكثير من الماء.',
        'ننصحك ترواح للطبيب.'
    ],
    'pharmacie': [
        'الصيدلية اقرب لك في شارع الحبيب بورقيبة.',
        'تلاقي صيدلية النور في الجهة اللولة.',
        'في صيدلية قريبة من بيتكم.'
    ],
    'urgence': [
        'نولو الخدمة الطارئة 190!',
        'امشى للمستشفى الاقرب.',
        'راك تطلق 190 للاسعاف.'
    ],
    'meteo': [
        'النهارجة الطقس حلو.',
        'الجمعة الجاية في مطر.',
        'الطقس اليوم مناسب.'
    ],
    'general': [
        'اهلا وسهلا!',
        'مرحبا بك.',
        'شكرا على الاتصال.'
    ]
}

def fake_transcribe(audio):
    time.sleep(1)
    demo_texts = [
        'صباح الخير، نحب نسال على صحة الوالدة',
        'وين اقرب صيدلية؟',
        'عندي الم في راسي',
        'كيفاش الطقس اليوم؟',
        'نحتاج مساعدة عاجلة'
    ]
    return random.choice(demo_texts)

def fake_classify_intent(text):
    time.sleep(0.5)
    if 'صيدلية' in text:
        return 'pharmacie'
    elif 'الم' in text or 'صحة' in text:
        return 'sante'
    elif 'عاجل' in text:
        return 'urgence'
    elif 'طقس' in text:
        return 'meteo'
    return 'general'

def fake_response(intent):
    time.sleep(1)
    return random.choice(DEMO_RESPONSES.get(intent, DEMO_RESPONSES['general']))

def process_audio(audio):
    if audio is None:
        return 'يرجى تسجيل صوتك', '', ''
    
    text = fake_transcribe(audio)
    intent = fake_classify_intent(text)
    response = fake_response(intent)
    
    labels = {
        'sante': 'الصحة',
        'pharmacie': 'الصيدلية',
        'urgence': 'طوارئ',
        'meteo': 'الطقس',
        'general': 'عام'
    }
    
    return text, labels.get(intent, intent), response

with gr.Blocks(title='مساعد كبار السن - Demo') as demo:
    gr.Markdown('# مساعد كبار السن التونسي - Demo')
    
    audio_in = gr.Audio(sources=['microphone', 'upload'], label='سجل صوتك')
    
    transcribed = gr.Textbox(label='النص')
    intent_out = gr.Textbox(label='القصد')
    response_out = gr.Textbox(label='الرد', lines=3)
    
    btn = gr.Button('معالجة', variant='primary')
    btn.click(process_audio, audio_in, [transcribed, intent_out, response_out])

if __name__ == '__main__':
    print('Starting Demo...')
    demo.launch(server_name='0.0.0.0', server_port=7860)