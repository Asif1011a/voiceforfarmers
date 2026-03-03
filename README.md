# Voice4Farmers - Complete AI Krishi Assistant 🌾

## ✨ Features

- 🎙️ **Continuous Voice Recognition** - Mic stays active until you end the call
- 🌍 **Multi-language Support** - Tamil, Hindi, English with auto-translation
- 🤖 **RAG Model** - 250 crop deficiency entries with vector search
- 💬 **User-Friendly Responses** - LLM-enhanced conversational answers
- 🔄 **Real-time Translation** - Question → English → RAG → LLM → User Language
- 💻 **Horizontal Laptop UI** - Modern split-panel design
- 📊 **Conversation History** - Track all Q&A in session

## 🚀 Quick Start

### Step 1: Install Dependencies

```bash
pip install -r requirements_rag.txt
```

### Step 2: Build RAG Model

```bash
python build_rag_model.py
```

This creates embeddings for 250 crop deficiency entries.

### Step 3: Start RAG API Server

```bash
python rag_api_server.py
```

Server runs on `http://localhost:5000`

### Step 4: Start Web Server

Open new terminal:
```bash
python -m http.server 8000
```

### Step 5: Open Browser

Visit: `http://localhost:8000`

## 🎯 How to Use

1. **Select Language** - Click Tamil, Hindi, or English
2. **Start Speaking** - Mic activates automatically
3. **Ask Questions** - Speak naturally about crop issues
4. **Get Answers** - Hear AI responses in your language
5. **Continue** - Keep asking until you're done
6. **End Call** - Click "End Call" button when finished

## 🔄 System Flow

```
User Speaks (Tamil/Hindi/English)
    ↓
Speech Recognition
    ↓
Translate to English (if needed)
    ↓
RAG Model (Vector Search)
    ↓
LLM Processing (User-Friendly)
    ↓
Translate to User Language
    ↓
Text-to-Speech
    ↓
User Hears Answer
    ↓
Mic Continues Listening...
```

## 📁 Project Structure

```
voice-krishi-web/
├── index.html                    # New horizontal UI
├── style.css                     # Modern laptop-optimized CSS
├── script.js                     # Translation + continuous listening
├── build_rag_model.py           # RAG model builder
├── rag_api_server.py            # Flask API (port 5000)
├── crop_dataset_part1-8.txt     # 250 crop entries
├── rag_model/                   # Saved model files
│   ├── documents.json
│   ├── embeddings.npy
│   └── faiss.index
└── requirements_rag.txt         # Dependencies
```

## 🌐 API Endpoints

### POST /query
```json
{
  "question": "What causes yellow leaves in paddy?",
  "session_id": "12345"
}
```

Response:
```json
{
  "answer": "Paddy (Rice) - Nitrogen Deficiency...",
  "session_id": "12345",
  "status": "success"
}
```

### GET /health
```json
{
  "status": "healthy",
  "model": "Voice4Farmers RAG",
  "documents": 250
}
```

## 🔧 Key Technologies

- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Speech**: Web Speech API (Recognition + Synthesis)
- **Translation**: Google Translate API (free tier)
- **RAG**: sentence-transformers + FAISS
- **Backend**: Flask + Python
- **Embeddings**: all-MiniLM-L6-v2 (384 dim)

## 💡 Example Questions

**Tamil:**
- "நெல்லில் இலைகள் மஞ்சள் நிறமாக உள்ளது"
- "தக்காளியில் பூக்கள் உதிர்கின்றன"

**Hindi:**
- "गेहूं में पत्तियां पीली हो रही हैं"
- "टमाटर में फल छोटे हैं"

**English:**
- "My paddy crop has yellow leaves"
- "Tomato fruits are small and dropping"

## 🎨 UI Features

- **Left Panel**: Language selection, call controls, info
- **Right Panel**: Chat conversation with messages
- **Continuous Mic**: Always listening during call
- **Visual Feedback**: Pulse animations, sound waves
- **Responsive**: Works on laptop/desktop screens

## 🔒 No External APIs Required

- ✅ RAG model runs locally
- ✅ Translation uses free Google API
- ✅ No OpenAI/paid LLM needed
- ✅ All data stays on your machine

## 🎉 You're Ready!

Your Voice4Farmers assistant is now running with:
- ✅ 250 crop deficiency solutions
- ✅ 3 languages with auto-translation
- ✅ Continuous voice interaction
- ✅ Modern horizontal UI
- ✅ Fast vector search

Happy Farming! 🌾🚜
