"""
Voice4Farmers - Twilio Phone Integration
Allows farmers to call a phone number and get voice assistance
"""

from flask import Flask, request, Response
from twilio.twiml.voice_response import VoiceResponse, Gather
from twilio.rest import Client
import requests
import os

app = Flask(__name__)

# Twilio Configuration
TWILIO_ACCOUNT_SID = 'YOUR_TWILIO_ACCOUNT_SID'
TWILIO_AUTH_TOKEN = 'YOUR_TWILIO_AUTH_TOKEN'
TWILIO_PHONE_NUMBER = 'YOUR_TWILIO_PHONE_NUMBER'

# RAG API
RAG_API_URL = "http://localhost:5000/query"

# Google Translate API for translation
def translate_text(text, from_lang, to_lang):
    """Translate text using Google Translate"""
    try:
        url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl={from_lang}&tl={to_lang}&dt=t&q={text}"
        response = requests.get(url)
        data = response.json()
        return data[0][0][0]
    except:
        return text

@app.route("/voice/incoming", methods=['GET', 'POST'])
def incoming_call():
    """Handle incoming phone calls"""
    response = VoiceResponse()
    
    # Welcome message with language selection
    gather = Gather(
        num_digits=1,
        action='/voice/language',
        method='POST',
        timeout=5
    )
    
    gather.say(
        "Welcome to Voice 4 Farmers. "
        "Press 1 for Tamil, Press 2 for Hindi, Press 3 for English.",
        voice='alice',
        language='en-IN'
    )
    
    response.append(gather)
    response.say("We didn't receive your selection. Please call again.")
    
    return Response(str(response), mimetype='text/xml')

@app.route("/voice/language", methods=['POST'])
def select_language():
    """Handle language selection"""
    digit = request.values.get('Digits', '3')
    
    # Map digit to language
    language_map = {
        '1': {'code': 'ta', 'name': 'Tamil', 'tts_lang': 'ta-IN'},
        '2': {'code': 'hi', 'name': 'Hindi', 'tts_lang': 'hi-IN'},
        '3': {'code': 'en', 'name': 'English', 'tts_lang': 'en-IN'}
    }
    
    selected_lang = language_map.get(digit, language_map['3'])
    
    response = VoiceResponse()
    
    # Store language in session
    response.redirect(f'/voice/listen?lang={selected_lang["code"]}&tts={selected_lang["tts_lang"]}')
    
    return Response(str(response), mimetype='text/xml')

@app.route("/voice/listen", methods=['GET', 'POST'])
def listen_question():
    """Listen to farmer's question"""
    lang_code = request.args.get('lang', 'en')
    tts_lang = request.args.get('tts', 'en-IN')
    
    response = VoiceResponse()
    
    # Prompt for question
    prompts = {
        'ta': 'உங்கள் கேள்வியைக் கேளுங்கள்',
        'hi': 'अपना सवाल पूछें',
        'en': 'Please ask your farming question'
    }
    
    response.say(prompts.get(lang_code, prompts['en']), voice='alice', language=tts_lang)
    
    # Record the question
    response.record(
        action=f'/voice/process?lang={lang_code}&tts={tts_lang}',
        method='POST',
        max_length=30,
        transcribe=True,
        transcribe_callback=f'/voice/transcribe?lang={lang_code}&tts={tts_lang}',
        play_beep=True
    )
    
    return Response(str(response), mimetype='text/xml')

@app.route("/voice/transcribe", methods=['POST'])
def transcribe_callback():
    """Handle transcription and provide answer"""
    lang_code = request.args.get('lang', 'en')
    tts_lang = request.args.get('tts', 'en-IN')
    
    # Get transcribed text
    transcription = request.values.get('TranscriptionText', '')
    
    if not transcription:
        response = VoiceResponse()
        response.say("Sorry, I couldn't hear you. Please try again.", voice='alice', language='en-IN')
        response.redirect(f'/voice/listen?lang={lang_code}&tts={tts_lang}')
        return Response(str(response), mimetype='text/xml')
    
    print(f"Transcribed: {transcription}")
    
    # Translate to English if needed
    question_in_english = transcription
    if lang_code != 'en':
        question_in_english = translate_text(transcription, lang_code, 'en')
    
    print(f"English: {question_in_english}")
    
    # Query RAG model
    try:
        rag_response = requests.post(
            RAG_API_URL,
            json={'question': question_in_english, 'session_id': request.values.get('CallSid')}
        )
        answer = rag_response.json().get('answer', 'Information not available')
    except:
        answer = "Sorry, I couldn't process your question. Please try again."
    
    print(f"RAG Answer: {answer}")
    
    # Translate answer back to user's language
    if lang_code != 'en':
        answer = translate_text(answer, 'en', lang_code)
    
    print(f"Translated Answer: {answer}")
    
    # Speak the answer
    response = VoiceResponse()
    
    # Split long answers into chunks
    chunks = [answer[i:i+500] for i in range(0, len(answer), 500)]
    for chunk in chunks:
        response.say(chunk, voice='alice', language=tts_lang)
    
    # Ask if they want to ask another question
    gather = Gather(
        num_digits=1,
        action=f'/voice/continue?lang={lang_code}&tts={tts_lang}',
        method='POST',
        timeout=5
    )
    
    continue_prompts = {
        'ta': 'மற்றொரு கேள்வி கேட்க 1 ஐ அழுத்தவும். முடிக்க 2 ஐ அழுத்தவும்.',
        'hi': 'दूसरा सवाल पूछने के लिए 1 दबाएं। समाप्त करने के लिए 2 दबाएं।',
        'en': 'Press 1 to ask another question. Press 2 to end the call.'
    }
    
    gather.say(continue_prompts.get(lang_code, continue_prompts['en']), voice='alice', language=tts_lang)
    response.append(gather)
    
    return Response(str(response), mimetype='text/xml')

@app.route("/voice/continue", methods=['POST'])
def continue_call():
    """Handle continue or end call"""
    digit = request.values.get('Digits', '2')
    lang_code = request.args.get('lang', 'en')
    tts_lang = request.args.get('tts', 'en-IN')
    
    response = VoiceResponse()
    
    if digit == '1':
        # Ask another question
        response.redirect(f'/voice/listen?lang={lang_code}&tts={tts_lang}')
    else:
        # End call
        goodbye = {
            'ta': 'நன்றி. வணக்கம்.',
            'hi': 'धन्यवाद। नमस्ते।',
            'en': 'Thank you for calling Voice 4 Farmers. Goodbye.'
        }
        response.say(goodbye.get(lang_code, goodbye['en']), voice='alice', language=tts_lang)
        response.hangup()
    
    return Response(str(response), mimetype='text/xml')

if __name__ == '__main__':
    print("🌾 Voice4Farmers Phone Service Starting...")
    print(f"📞 Farmers can call: {TWILIO_PHONE_NUMBER}")
    app.run(host='0.0.0.0', port=8080, debug=True)
