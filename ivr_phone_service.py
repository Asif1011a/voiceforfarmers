"""
IVR Phone Service for Button Phones (Feature Phones)
Works with Exotel/Twilio for voice calls
"""

from flask import Flask, request, Response
import requests
import json

app = Flask(__name__)

# RAG API endpoint
RAG_API = "http://localhost:5000/query"

# Language mapping
LANGUAGES = {
    '1': 'ta',  # Tamil
    '2': 'hi',  # Hindi
    '3': 'en'   # English
}

# Store session data
sessions = {}

def translate_text(text, target_lang):
    """Translate using Google Translate API"""
    if target_lang == 'en':
        return text
    
    url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl={target_lang}&dt=t&q={text}"
    response = requests.get(url)
    if response.status_code == 200:
        result = response.json()
        return result[0][0][0]
    return text

def generate_twiml_response(text, next_action=None):
    """Generate TwiML response for Twilio"""
    twiml = f'<?xml version="1.0" encoding="UTF-8"?><Response>'
    twiml += f'<Say language="hi-IN">{text}</Say>'
    
    if next_action == 'gather_language':
        twiml += '<Gather numDigits="1" action="/language_selected" method="POST"><Say language="hi-IN">Press 1 for Tamil, 2 for Hindi, 3 for English</Say></Gather>'
    elif next_action == 'record_question':
        twiml += '<Record maxLength="30" action="/process_question" method="POST" transcribe="true" transcribeCallback="/transcription"/>'
    elif next_action == 'continue':
        twiml += '<Gather numDigits="1" action="/continue_call" method="POST"><Say language="hi-IN">Press 1 to ask another question, Press 2 to end call</Say></Gather>'
    
    twiml += '</Response>'
    return twiml

@app.route('/incoming_call', methods=['POST'])
def incoming_call():
    """Handle incoming phone call"""
    caller = request.form.get('From')
    
    # Initialize session
    sessions[caller] = {
        'language': None,
        'context': {}
    }
    
    welcome = "Welcome to Voice4Farmers. Krishi Sahayak mein aapka swagat hai."
    return Response(generate_twiml_response(welcome, 'gather_language'), mimetype='text/xml')

@app.route('/language_selected', methods=['POST'])
def language_selected():
    """Handle language selection"""
    caller = request.form.get('From')
    digit = request.form.get('Digits')
    
    if digit in LANGUAGES:
        if caller not in sessions:
            sessions[caller] = {'context': {}}
        sessions[caller]['language'] = LANGUAGES[digit]
        
        messages = {
            'ta': 'Tamil selected. Please ask your question after the beep.',
            'hi': 'Hindi selected. Beep ke baad apna sawal puchiye.',
            'en': 'English selected. Please ask your question after the beep.'
        }
        
        lang = LANGUAGES[digit]
        msg = messages[lang]
        
        # Map language to Twilio voice codes
        voice_map = {
            'ta': 'en-IN',  # Tamil (use Indian English voice)
            'hi': 'hi-IN',  # Hindi
            'en': 'en-US'   # English
        }
        
        # Map language to speech recognition language
        speech_lang_map = {
            'ta': 'ta-IN',  # Tamil
            'hi': 'hi-IN',  # Hindi
            'en': 'en-US'   # English
        }
        
        voice = voice_map[lang]
        speech_lang = speech_lang_map[lang]
        
        # Use Gather with speech input with proper language
        twiml = f'<?xml version="1.0" encoding="UTF-8"?><Response>'
        twiml += f'<Say language="{voice}">{msg}</Say>'
        twiml += f'<Gather input="speech" language="{speech_lang}" timeout="5" action="/process_speech" method="POST" speechTimeout="auto">'
        twiml += f'<Say language="{voice}">Please speak now</Say>'
        twiml += '</Gather>'
        twiml += f'<Say language="{voice}">I did not hear anything. Goodbye.</Say>'
        twiml += '</Response>'
        
        return Response(twiml, mimetype='text/xml')
    else:
        return Response(generate_twiml_response("Invalid selection. Please try again.", 'gather_language'), mimetype='text/xml')

@app.route('/process_speech', methods=['POST'])
def process_speech():
    """Handle speech input from Gather"""
    caller = request.form.get('From')
    speech_result = request.form.get('SpeechResult')
    
    print(f"\n📞 Call from: {caller}")
    print(f"🎤 Speech: {speech_result}")
    
    if not speech_result or caller not in sessions:
        twiml = '<?xml version="1.0" encoding="UTF-8"?><Response>'
        twiml += '<Say language="en-US">Sorry, I could not understand. Please try again.</Say>'
        twiml += '<Gather input="speech" timeout="5" action="/process_speech" method="POST" speechTimeout="auto">'
        twiml += '<Say language="en-US">Please speak your question</Say>'
        twiml += '</Gather>'
        twiml += '</Response>'
        return Response(twiml, mimetype='text/xml')
    
    # Get language
    lang = sessions[caller].get('language', 'en')
    
    # Translate speech to English if needed
    if lang != 'en':
        # Translate from Tamil/Hindi to English
        url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl={lang}&tl=en&dt=t&q={speech_result}"
        try:
            trans_response = requests.get(url)
            if trans_response.status_code == 200:
                english_question = trans_response.json()[0][0][0]
                print(f"🔄 Translated to English: {english_question}")
            else:
                english_question = speech_result
        except:
            english_question = speech_result
    else:
        english_question = speech_result
    
    # Query RAG with English question
    try:
        print(f"🤖 Querying RAG with: {english_question}")
        response = requests.post(RAG_API, json={
            'question': speech_result,
            'session_id': caller
        }, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            answer = result.get('answer', 'No answer available')
            
            print(f"✅ RAG Answer: {answer[:100]}...")
            
            # Simplify answer for speech (first 200 chars)
            answer_short = answer[:200] + "..." if len(answer) > 200 else answer
            
            # Translate if needed
            if lang != 'en':
                answer_short = translate_text(answer_short, lang)
                print(f"🔄 Translated answer: {answer_short[:100]}...")
            
            # Map language to voice
            voice_map = {
                'ta': 'en-IN',  # Tamil (use Indian English)
                'hi': 'hi-IN',  # Hindi
                'en': 'en-US'   # English
            }
            voice = voice_map[lang]
            
            # Generate response
            twiml = '<?xml version="1.0" encoding="UTF-8"?><Response>'
            twiml += f'<Say language="{voice}">{answer_short}</Say>'
            twiml += '<Gather numDigits="1" timeout="10" action="/continue_call" method="POST">'
            twiml += f'<Say language="{voice}">Press 1 to ask another question. Press 2 to end call.</Say>'
            twiml += '</Gather>'
            twiml += f'<Say language="{voice}">Thank you. Goodbye.</Say>'
            twiml += '</Response>'
            
            return Response(twiml, mimetype='text/xml')
        else:
            print(f"❌ RAG API Error: {response.status_code}")
            twiml = '<?xml version="1.0" encoding="UTF-8"?><Response>'
            twiml += '<Say language="en-US">Sorry, I could not get an answer. Please try again later.</Say>'
            twiml += '</Response>'
            return Response(twiml, mimetype='text/xml')
    
    except Exception as e:
        print(f"❌ Error: {e}")
        twiml = '<?xml version="1.0" encoding="UTF-8"?><Response>'
        twiml += '<Say language="en-US">Technical error occurred. Please try again later.</Say>'
        twiml += '</Response>'
        return Response(twiml, mimetype='text/xml')

@app.route('/continue_call', methods=['POST'])
def continue_call():
    """Handle continue or end call"""
    caller = request.form.get('From')
    digit = request.form.get('Digits')
    
    # Get language for voice
    lang = sessions.get(caller, {}).get('language', 'en')
    voice_map = {
        'ta': 'en-IN',
        'hi': 'hi-IN',
        'en': 'en-US'
    }
    speech_lang_map = {
        'ta': 'ta-IN',
        'hi': 'hi-IN',
        'en': 'en-US'
    }
    voice = voice_map[lang]
    speech_lang = speech_lang_map[lang]
    
    if digit == '1':
        twiml = '<?xml version="1.0" encoding="UTF-8"?><Response>'
        twiml += f'<Say language="{voice}">Please ask your next question</Say>'
        twiml += f'<Gather input="speech" language="{speech_lang}" timeout="5" action="/process_speech" method="POST" speechTimeout="auto">'
        twiml += f'<Say language="{voice}">Speak now</Say>'
        twiml += '</Gather>'
        twiml += '</Response>'
        return Response(twiml, mimetype='text/xml')
    else:
        twiml = '<?xml version="1.0" encoding="UTF-8"?><Response>'
        twiml += f'<Say language="{voice}">Thank you for using Voice 4 Farmers. Goodbye.</Say>'
        twiml += '</Response>'
        return Response(twiml, mimetype='text/xml')

if __name__ == '__main__':
    print("🎙️ IVR Phone Service Starting...")
    print("📞 Supports button phones (feature phones)")
    print("🌐 Running on http://localhost:5001")
    app.run(port=5001, debug=True)
