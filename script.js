const RAG_API_URL = "http://localhost:5000/query";
const ELEVENLABS_API_KEY = "YOUR_ELEVENLABS_API_KEY_HERE"; // Replace with your API key

let sessionId = null;
let selectedLanguage = null;
let selectedLangCode = null;
let recognition = null;
let isCallActive = false;
let conversationHistory = [];
let currentContext = null;
let isProcessing = false;
let isListening = false;

const languages = {
  ta: { name: 'தமிழ்', code: 'ta-IN', welcome: 'உங்கள் கேள்வியைக் கேளுங்கள்' },
  hi: { name: 'हिंदी', code: 'hi-IN', welcome: 'अपना सवाल पूछें' },
  en: { name: 'English', code: 'en-IN', welcome: 'Ask your question' }
};

document.addEventListener('DOMContentLoaded', () => {
  setupLanguageSelection();
  setupEndCallButton();
  setupMicButton();
  
  if ('speechSynthesis' in window) {
    speechSynthesis.onvoiceschanged = () => {
      const voices = speechSynthesis.getVoices();
      console.log('Available voices:', voices.length);
    };
    speechSynthesis.getVoices();
  }
});

function setupLanguageSelection() {
  const langButtons = document.querySelectorAll('.lang-btn');
  langButtons.forEach(btn => {
    btn.addEventListener('click', () => {
      selectedLanguage = btn.dataset.lang;
      selectedLangCode = btn.dataset.code;
      langButtons.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      startCall();
    });
  });
}

function setupEndCallButton() {
  document.getElementById('endCallBtn').addEventListener('click', endCall);
}

function setupMicButton() {
  const micBtn = document.getElementById('micButton');
  micBtn.addEventListener('click', toggleMic);
}

async function startCall() {
  sessionId = Date.now().toString();
  isCallActive = true;
  
  document.getElementById('languageSelection').style.display = 'none';
  document.getElementById('callControls').style.display = 'flex';
  document.getElementById('selectedLang').textContent = `Speaking in ${languages[selectedLanguage].name}`;
  document.querySelector('.welcome-message').style.display = 'none';
  document.getElementById('inputArea').classList.remove('hidden');
  
  if ('speechSynthesis' in window) {
    const voices = speechSynthesis.getVoices();
    if (voices.length === 0) {
      await new Promise(resolve => {
        speechSynthesis.onvoiceschanged = resolve;
        setTimeout(resolve, 1000);
      });
    }
  }
  
  await speakInChunks(languages[selectedLanguage].welcome, selectedLangCode);
  
  if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
    alert('Speech recognition not supported in this browser');
    return;
  }
  
  recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
  recognition.lang = selectedLangCode;
  recognition.continuous = false;
  recognition.interimResults = false;
  
  recognition.onresult = async (event) => {
    const transcript = event.results[0][0].transcript;
    console.log('User said:', transcript);
    stopListening();
    addMessage(transcript, 'user');
    await processQuestion(transcript);
  };
  
  recognition.onerror = (event) => {
    console.error('Speech error:', event.error);
    stopListening();
  };
  
  recognition.onend = () => {
    if (isListening) {
      stopListening();
    }
  };
}

function toggleMic() {
  if (isProcessing) return;
  
  if (isListening) {
    stopListening();
  } else {
    startListening();
  }
}

function startListening() {
  if (!recognition || isProcessing) return;
  
  isListening = true;
  const micBtn = document.getElementById('micButton');
  const micText = micBtn.querySelector('.mic-text');
  
  micBtn.classList.add('listening');
  micText.textContent = 'Listening... (Press to Stop)';
  
  try {
    recognition.start();
    console.log('Mic started');
  } catch (e) {
    console.error('Start error:', e);
    stopListening();
  }
}

function stopListening() {
  isListening = false;
  const micBtn = document.getElementById('micButton');
  const micText = micBtn.querySelector('.mic-text');
  
  micBtn.classList.remove('listening');
  micText.textContent = 'Press to Speak';
  
  if (recognition) {
    try {
      recognition.stop();
      console.log('Mic stopped');
    } catch (e) {
      console.log('Stop error:', e);
    }
  }
}

async function processQuestion(userQuestion) {
  isProcessing = true;
  
  try {
    const isFollowUp = checkIfFollowUp(userQuestion);
    
    let questionInEnglish = userQuestion;
    if (selectedLanguage !== 'en') {
      questionInEnglish = await translateText(userQuestion, selectedLanguage, 'en');
      console.log('Translated to English:', questionInEnglish);
    }
    
    let rawAnswer;
    if (isFollowUp && currentContext) {
      console.log('Follow-up question detected, using context');
      rawAnswer = answerFromContext(questionInEnglish, currentContext);
    } else {
      const ragResponse = await fetch(RAG_API_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          question: questionInEnglish,
          session_id: sessionId
        })
      });
      
      if (!ragResponse.ok) {
        throw new Error('RAG API error');
      }
      
      const ragData = await ragResponse.json();
      rawAnswer = ragData.answer;
      currentContext = parseContext(rawAnswer);
      console.log('New context stored:', currentContext);
    }
    
    console.log('RAG answer:', rawAnswer);
    
    let friendlyAnswer = convertToConversational(rawAnswer, questionInEnglish, isFollowUp);
    console.log('Friendly answer:', friendlyAnswer);
    
    let finalAnswer = friendlyAnswer;
    if (selectedLanguage !== 'en') {
      finalAnswer = await translateText(friendlyAnswer, 'en', selectedLanguage);
      console.log('Translated answer:', finalAnswer);
    }
    
    conversationHistory.push({
      question: userQuestion,
      answer: finalAnswer,
      timestamp: Date.now()
    });
    
    addMessage(finalAnswer, 'assistant');
    await speakInChunks(finalAnswer, selectedLangCode);
    
  } catch (error) {
    console.error('Error processing question:', error);
    const errorMsg = selectedLanguage === 'ta' ? 'மன்னிக்கவும், பிழை ஏற்பட்டது. மீண்டும் முயற்சிக்கவும்.' :
                     selectedLanguage === 'hi' ? 'क्षमा करें, त्रुटि हुई। कृपया पुनः प्रयास करें।' :
                     'Sorry, an error occurred. Please try again.';
    addMessage(errorMsg, 'assistant');
    await speakInChunks(errorMsg, selectedLangCode);
  } finally {
    isProcessing = false;
  }
}

function checkIfFollowUp(question) {
  const followUpWords = ['how', 'what', 'when', 'why', 'more', 'explain', 'tell', 'about', 'that', 'this', 'it'];
  const lowerQ = question.toLowerCase();
  
  if (!currentContext) return false;
  
  const wordCount = question.split(' ').length;
  if (wordCount <= 8) {
    return followUpWords.some(word => lowerQ.includes(word));
  }
  
  return false;
}

function parseContext(ragAnswer) {
  const lines = ragAnswer.split('\n').map(l => l.trim()).filter(l => l);
  let context = {
    crop: '',
    deficiency: '',
    symptoms: '',
    solutions: [],
    fullAnswer: ragAnswer
  };
  
  for (let line of lines) {
    if (line.includes(' - ') && line.includes('Deficiency')) {
      const parts = line.split(' - ');
      context.crop = parts[0].trim();
      context.deficiency = parts[1].trim();
    } else if (line.startsWith('Symptoms:')) {
      context.symptoms = line.replace('Symptoms:', '').trim();
    } else if (line.match(/^\d+\./) || line.startsWith('-')) {
      const sol = line.replace(/^\d+\./, '').replace(/^-/, '').trim();
      if (sol) context.solutions.push(sol);
    }
  }
  
  return context;
}

function answerFromContext(question, context) {
  const lowerQ = question.toLowerCase();
  
  if (lowerQ.includes('how') || lowerQ.includes('apply') || lowerQ.includes('use')) {
    return `For ${context.crop} ${context.deficiency}, here are the detailed solutions:\n\n` +
           context.solutions.map((s, i) => `${i + 1}. ${s}`).join('\n');
  } else if (lowerQ.includes('why') || lowerQ.includes('cause') || lowerQ.includes('reason')) {
    return `The ${context.deficiency} in ${context.crop} is caused by insufficient nutrients in the soil. ` +
           `The symptoms include: ${context.symptoms}`;
  } else if (lowerQ.includes('what') || lowerQ.includes('symptom') || lowerQ.includes('sign')) {
    return `The symptoms of ${context.deficiency} in ${context.crop} are: ${context.symptoms}`;
  } else {
    return context.fullAnswer;
  }
}

function convertToConversational(ragAnswer, question, isFollowUp = false) {
  if (!ragAnswer || ragAnswer.includes('not available')) {
    return "I'm sorry, I couldn't find specific information about that in my database. Could you please ask about common crop issues like yellowing leaves, stunted growth, or nutrient deficiencies in crops like paddy, wheat, or tomato?";
  }
  
  const lines = ragAnswer.split('\n').map(l => l.trim()).filter(l => l);
  let cropName = '';
  let deficiency = '';
  let symptoms = '';
  let solutions = [];
  
  for (let line of lines) {
    if (line.includes(' - ') && line.includes('Deficiency')) {
      const parts = line.split(' - ');
      cropName = parts[0].trim();
      deficiency = parts[1].trim();
    } else if (line.startsWith('Symptoms:')) {
      symptoms = line.replace('Symptoms:', '').trim();
    } else if (line.match(/^\d+\./) || line.startsWith('-')) {
      const sol = line.replace(/^\d+\./, '').replace(/^-/, '').trim();
      if (sol) solutions.push(sol);
    }
  }
  
  let response = '';
  
  if (isFollowUp) {
    response = ragAnswer;
  } else {
    response += `I understand your concern about your ${cropName.toLowerCase()} crop. `;
    response += `Based on the symptoms you described, it appears to be ${deficiency.toLowerCase()}. `;
    
    if (symptoms) {
      response += `\n\nTypical signs include: ${symptoms.toLowerCase()} `;
    }
    
    if (solutions.length > 0) {
      response += `\n\nHere's what you should do to fix this:\n\n`;
      solutions.forEach((sol, i) => {
        response += `${i + 1}. ${sol}\n`;
      });
      response += `\nThese treatments should help your crop recover. Apply them as soon as possible for best results. Feel free to ask if you need more details about any solution.`;
    }
  }
  
  return response;
}

async function speakInChunks(text, lang) {
  // Use ElevenLabs for Tamil and Hindi
  if (lang === 'ta-IN' || lang === 'hi-IN') {
    try {
      await speakWithElevenLabs(text, lang);
      return;
    } catch (error) {
      console.error('ElevenLabs error:', error);
      // Fallback to native speech
      await speak(text, lang);
      return;
    }
  }
  
  // For English, use native speech
  const sentences = text.split(/[.!?]\n/).filter(s => s.trim());
  for (let sentence of sentences) {
    if (sentence.trim()) {
      await speak(sentence.trim() + '.', lang);
      await new Promise(resolve => setTimeout(resolve, 300));
    }
  }
}

async function speakWithElevenLabs(text, lang) {
  const voiceId = lang === 'ta-IN' ? 'pNInz6obpgDQGcFmaJgB' : 'nPczCjzI2devNBz1zQrb'; // Tamil: Adam, Hindi: Antoni
  
  console.log('Using ElevenLabs for', lang);
  
  const response = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${voiceId}`, {
    method: 'POST',
    headers: {
      'Accept': 'audio/mpeg',
      'Content-Type': 'application/json',
      'xi-api-key': ELEVENLABS_API_KEY
    },
    body: JSON.stringify({
      text: text,
      model_id: 'eleven_multilingual_v2',
      voice_settings: {
        stability: 0.5,
        similarity_boost: 0.75
      }
    })
  });
  
  if (!response.ok) {
    throw new Error(`ElevenLabs API error: ${response.status}`);
  }
  
  const audioBlob = await response.blob();
  const audioUrl = URL.createObjectURL(audioBlob);
  const audio = new Audio(audioUrl);
  
  return new Promise((resolve, reject) => {
    audio.onended = () => {
      URL.revokeObjectURL(audioUrl);
      console.log('ElevenLabs speech finished');
      resolve();
    };
    audio.onerror = reject;
    audio.play();
  });
}

async function translateText(text, fromLang, toLang) {
  try {
    console.log(`Translating from ${fromLang} to ${toLang}:`, text.substring(0, 100));
    
    // Split long text into sentences for better translation
    const sentences = text.split(/(?<=[.!?])\s+/);
    const translatedSentences = [];
    
    for (let sentence of sentences) {
      if (!sentence.trim()) continue;
      
      const url = `https://translate.googleapis.com/translate_a/single?client=gtx&sl=${fromLang}&tl=${toLang}&dt=t&q=${encodeURIComponent(sentence)}`;
      const response = await fetch(url);
      
      if (!response.ok) {
        console.error('Translation API error:', response.status);
        translatedSentences.push(sentence);
        continue;
      }
      
      const data = await response.json();
      const translated = data[0].map(item => item[0]).join('');
      translatedSentences.push(translated);
      
      // Small delay to avoid rate limiting
      await new Promise(resolve => setTimeout(resolve, 100));
    }
    
    const finalTranslation = translatedSentences.join(' ');
    console.log('Translated result:', finalTranslation.substring(0, 100));
    return finalTranslation;
  } catch (error) {
    console.error('Translation error:', error);
    return text;
  }
}

function speak(text, lang) {
  return new Promise((resolve) => {
    speechSynthesis.cancel();
    
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 0.85;
    utterance.pitch = 1.0;
    utterance.volume = 1.0;
    
    const voices = speechSynthesis.getVoices();
    let selectedVoice = null;
    
    if (lang === 'ta-IN') {
      // Try Tamil voice first
      selectedVoice = voices.find(v => v.lang === 'ta-IN' || v.lang === 'ta');
      if (!selectedVoice) {
        // Fallback to English Indian voice for Tamil text
        selectedVoice = voices.find(v => v.lang === 'en-IN');
        utterance.lang = 'en-IN';
        console.log('No Tamil voice, using English-IN for Tamil text');
      } else {
        utterance.lang = lang;
      }
    } else if (lang === 'hi-IN') {
      selectedVoice = voices.find(v => v.lang === 'hi-IN' || v.lang === 'hi');
      if (!selectedVoice) {
        selectedVoice = voices.find(v => v.lang === 'en-IN');
        utterance.lang = 'en-IN';
        console.log('No Hindi voice, using English-IN for Hindi text');
      } else {
        utterance.lang = lang;
      }
    } else {
      utterance.lang = lang;
      selectedVoice = voices.find(v => v.lang === 'en-IN' || v.lang === 'en-US' || v.lang.startsWith('en'));
    }
    
    if (selectedVoice) {
      utterance.voice = selectedVoice;
      console.log('Using voice:', selectedVoice.name, selectedVoice.lang);
    } else {
      console.log('Using default voice');
    }
    
    utterance.onend = () => {
      console.log('Speech finished');
      resolve();
    };
    
    utterance.onerror = (event) => {
      console.error('Speech error:', event.error);
      resolve();
    };
    
    setTimeout(() => {
      speechSynthesis.speak(utterance);
    }, 100);
  });
}

function addMessage(text, type) {
  const chatContainer = document.getElementById('chatContainer');
  
  const messageDiv = document.createElement('div');
  messageDiv.className = `message ${type}`;
  
  const avatar = document.createElement('div');
  avatar.className = 'message-avatar';
  avatar.textContent = type === 'user' ? '👤' : '🤖';
  
  const bubble = document.createElement('div');
  bubble.className = 'message-bubble';
  bubble.textContent = text;
  
  const time = document.createElement('div');
  time.className = 'message-time';
  time.textContent = new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
  bubble.appendChild(time);
  
  messageDiv.appendChild(avatar);
  messageDiv.appendChild(bubble);
  
  chatContainer.appendChild(messageDiv);
  chatContainer.scrollTop = chatContainer.scrollHeight;
}

function endCall() {
  isCallActive = false;
  isProcessing = false;
  isListening = false;
  
  if (recognition) {
    recognition.stop();
    recognition = null;
  }
  
  speechSynthesis.cancel();
  
  document.getElementById('languageSelection').style.display = 'block';
  document.getElementById('callControls').style.display = 'none';
  document.getElementById('inputArea').classList.add('hidden');
  
  document.querySelectorAll('.lang-btn').forEach(btn => btn.classList.remove('active'));
  
  const endMsg = selectedLanguage === 'ta' ? 'அழைப்பு முடிந்தது. நன்றி!' :
                 selectedLanguage === 'hi' ? 'कॉल समाप्त हुई। धन्यवाद!' :
                 'Call ended. Thank you!';
  addMessage(endMsg, 'assistant');
  
  selectedLanguage = null;
  selectedLangCode = null;
  sessionId = null;
  currentContext = null;
  conversationHistory = [];
  
  console.log('Call ended, context cleared');
}
