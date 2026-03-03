# Voice4Farmers - AI Krishi Assistant Setup

## 🎯 Features

- 🎙️ Voice Recognition (Tamil, Hindi, English)
- 🤖 RAG Model with 250 crop deficiency entries
- 📞 Phone integration for button phones (Twilio)
- 💻 Modern web UI with push-to-talk mic
- 🌍 Auto-translation between languages

## 🚀 Quick Start

### Web Interface

```bash
# 1. Install dependencies
pip install -r requirements_rag.txt

# 2. Build RAG model
python build_rag_model.py

# 3. Start RAG API (Terminal 1)
python rag_api_server.py

# 4. Start web server (Terminal 2)
python -m http.server 8000

# 5. Open browser
# Visit: http://localhost:8000
```

### Phone Integration (Button Phones)

```bash
# Terminal 1 - RAG API
python rag_api_server.py

# Terminal 2 - IVR Service
python ivr_phone_service.py

# Terminal 3 - ngrok tunnel
ngrok http 5001

# Terminal 4 - Make demo call
python make_demo_call.py
```

## 📋 Requirements

- Python 3.8+
- sentence-transformers
- faiss-cpu
- flask
- twilio
- requests

Install all:
```bash
pip install -r requirements_rag.txt
```

## 🌐 API Endpoints

**POST /query**
```json
{
  "question": "What causes yellow leaves in paddy?",
  "session_id": "12345"
}
```

**GET /health**
- Returns model status and document count

## 📁 Project Structure

```
voice-krishi-web/
├── index.html              # Web UI
├── style.css               # Styling
├── script.js               # Frontend logic
├── build_rag_model.py      # RAG builder
├── rag_api_server.py       # Flask API
├── ivr_phone_service.py    # Twilio IVR
├── make_demo_call.py       # Demo script
├── crop_dataset_part*.txt  # 250 crop entries
├── rag_model/              # Saved embeddings
└── requirements_rag.txt    # Dependencies
```

## 🔧 Configuration

### Twilio Setup

1. Create account: https://www.twilio.com/try-twilio
2. Get phone number (free trial)
3. Configure webhook in Twilio console:
   - URL: `https://your-ngrok-url/incoming_call`
   - Method: POST

### Environment Variables

Create `.env` file:
```
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890
```

## 💡 Example Usage

**Web**: Select language → Press mic → Speak question → Get answer

**Phone**: Call number → Press 1/2/3 for language → Speak → Listen

## 🎉 Ready to Deploy!

All systems working:
- ✅ Web interface
- ✅ Phone IVR
- ✅ Multi-language support
- ✅ RAG model
- ✅ Translation

Happy Farming! 🌾
