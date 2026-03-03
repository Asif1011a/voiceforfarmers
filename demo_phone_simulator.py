"""
Phone Call Simulator for Hackathon Demo
Simulates button phone interaction without actual phone service
"""

import requests
import time
from gtts import gTTS
import os
import pygame

RAG_API = "http://localhost:5000/query"

def speak(text, lang='hi'):
    """Text to speech"""
    print(f"\n🔊 SPEAKING: {text}\n")
    tts = gTTS(text=text, lang=lang)
    tts.save("temp_audio.mp3")
    
    pygame.mixer.init()
    pygame.mixer.music.load("temp_audio.mp3")
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        time.sleep(0.1)
    
    os.remove("temp_audio.mp3")

def translate(text, target_lang):
    """Translate text"""
    if target_lang == 'en':
        return text
    url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl={target_lang}&dt=t&q={text}"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()[0][0][0]
    return text

def simulate_phone_call():
    """Simulate complete phone call flow"""
    print("\n" + "="*60)
    print("📞 SIMULATING BUTTON PHONE CALL")
    print("="*60)
    
    # Welcome message
    speak("Welcome to Voice4Farmers. Krishi Sahayak mein aapka swagat hai.", 'hi')
    
    # Language selection
    speak("Press 1 for Tamil, 2 for Hindi, 3 for English", 'en')
    print("\n🔢 BUTTON PRESSED: 2 (Hindi)")
    time.sleep(1)
    
    speak("Hindi selected. Beep ke baad apna sawal puchiye.", 'hi')
    time.sleep(1)
    print("\n🎤 BEEP... Farmer speaking...")
    
    # Farmer's question (simulated)
    farmer_question_hindi = "गेहूं में पत्तियां पीली हो रही हैं क्या करूं"
    print(f"\n👨‍🌾 FARMER SPEAKS (Hindi): {farmer_question_hindi}")
    time.sleep(2)
    
    # Translate to English
    english_question = translate(farmer_question_hindi, 'en')
    print(f"\n🔄 TRANSLATED TO ENGLISH: {english_question}")
    
    # Query RAG
    print("\n🤖 QUERYING RAG MODEL...")
    try:
        response = requests.post(RAG_API, json={
            'question': english_question,
            'session_id': 'demo123'
        })
        
        if response.status_code == 200:
            result = response.json()
            answer_english = result['answer']
            print(f"\n✅ RAG ANSWER (English):\n{answer_english[:200]}...")
            
            # Translate back to Hindi
            answer_hindi = translate(answer_english, 'hi')
            print(f"\n🔄 TRANSLATED TO HINDI:\n{answer_hindi[:200]}...")
            
            # Speak answer
            speak(answer_hindi[:300], 'hi')  # First 300 chars for demo
            
        else:
            print("❌ RAG API Error")
            speak("Maaf kijiye, technical error hai", 'hi')
    
    except Exception as e:
        print(f"❌ Error: {e}")
        speak("Maaf kijiye, technical error hai", 'hi')
    
    # Continue or end
    speak("Press 1 for another question, Press 2 to end call", 'en')
    print("\n🔢 BUTTON PRESSED: 2 (End Call)")
    time.sleep(1)
    
    speak("Thank you for using Voice4Farmers. Dhanyavaad.", 'hi')
    
    print("\n" + "="*60)
    print("📞 CALL ENDED")
    print("="*60)

if __name__ == '__main__':
    print("\n🎬 HACKATHON DEMO - Button Phone Simulation")
    print("This simulates a farmer calling from a button phone\n")
    
    input("Press ENTER to start demo call...")
    
    simulate_phone_call()
    
    print("\n✅ Demo completed!")
    print("\nThis shows how farmers with button phones can:")
    print("  1. Call a phone number")
    print("  2. Press buttons to select language")
    print("  3. Speak their question")
    print("  4. Hear AI answer in their language")
