# Voice4Farmers RAG Model Setup Guide 🌾

## 📋 Prerequisites

- Python 3.8 or higher
- pip package manager

## 🚀 Installation Steps

### Step 1: Install Dependencies

```bash
pip install -r requirements_rag.txt
```

This will install:
- Flask (Web API)
- sentence-transformers (Text embeddings)
- faiss-cpu (Vector similarity search)
- numpy (Numerical operations)
- torch (Deep learning backend)

### Step 2: Build the RAG Model

```bash
python build_rag_model.py
```

This will:
- Load all 8 dataset files (250 crop deficiency entries)
- Create vector embeddings using sentence-transformers
- Build FAISS index for fast similarity search
- Save the model to `rag_model/` folder

Expected output:
```
🌾 Initializing Crop RAG Model...
📂 Loading dataset files...
✅ Loaded 250 crop deficiency entries
🔄 Creating embeddings...
✅ Created 250 embeddings
🔨 Building FAISS index...
✅ FAISS index built successfully
💾 Saving model to rag_model...
✅ Model saved successfully
🎉 RAG Model is ready!
```

### Step 3: Start the RAG API Server

```bash
python rag_api_server.py
```

The server will start on `http://localhost:5000`

### Step 4: Start the Web Server

Open a new terminal:
```bash
python -m http.server 8000
```

### Step 5: Open in Browser

Visit: `http://localhost:8000`

## 🎯 How It Works

### RAG Architecture:

```
User Question
    ↓
Voice Recognition
    ↓
RAG API (localhost:5000)
    ↓
1. Convert question to vector embedding
2. Search FAISS index for similar entries
3. Retrieve top 3 matching documents
4. Format and return answer
    ↓
Text-to-Speech
    ↓
User hears answer
```

### API Endpoints:

**POST /query**
```json
Request:
{
  "question": "What are symptoms of nitrogen deficiency in paddy?",
  "session_id": "12345"
}

Response:
{
  "answer": "Paddy (Rice) - Nitrogen Deficiency\n\nSymptoms: ...\n\nSolutions:\n1. ...",
  "session_id": "12345",
  "status": "success"
}
```

**GET /health**
```json
Response:
{
  "status": "healthy",
  "model": "Voice4Farmers RAG",
  "documents": 250
}
```

## 🧪 Testing the RAG Model

### Test with Python:

```python
from build_rag_model import CropRAGModel

# Load model
rag = CropRAGModel()
rag.load_model('rag_model')

# Query
answer = rag.query("How to treat nitrogen deficiency in wheat?")
print(answer)
```

### Test with cURL:

```bash
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What causes yellow leaves in tomato?", "session_id": "test123"}'
```

## 📊 Model Details

- **Embedding Model**: all-MiniLM-L6-v2 (384 dimensions)
- **Vector Database**: FAISS (Facebook AI Similarity Search)
- **Dataset Size**: 250 entries (50 crops × 5 deficiencies)
- **Languages Supported**: Tamil, Hindi, English (via voice recognition)
- **Response Time**: < 100ms per query

## 🔧 Troubleshooting

### Issue: "Module not found"
```bash
pip install -r requirements_rag.txt
```

### Issue: "FAISS not working"
For GPU support:
```bash
pip uninstall faiss-cpu
pip install faiss-gpu
```

### Issue: "Model files not found"
Run:
```bash
python build_rag_model.py
```

### Issue: "Port already in use"
Change port in `rag_api_server.py`:
```python
app.run(host='0.0.0.0', port=5001, debug=True)
```

## 📁 Project Structure

```
voice-krishi-web/
├── crop_dataset_part1.txt to part8.txt  # Dataset files
├── build_rag_model.py                   # RAG model builder
├── rag_api_server.py                    # Flask API server
├── requirements_rag.txt                 # Python dependencies
├── rag_model/                           # Saved model files
│   ├── documents.json                   # Structured documents
│   ├── embeddings.npy                   # Vector embeddings
│   └── faiss.index                      # FAISS index
├── index.html                           # Frontend UI
├── script.js                            # Frontend logic
└── style.css                            # Styling

```

## 🎉 You're All Set!

Your Voice4Farmers RAG model is now running locally with:
- ✅ 250 crop deficiency entries
- ✅ Fast vector similarity search
- ✅ Multi-language voice support
- ✅ Beautiful modern UI
- ✅ Real-time responses

Ask questions like:
- "What are symptoms of nitrogen deficiency in paddy?"
- "How to treat potassium deficiency in tomato?"
- "My wheat has yellow leaves, what should I do?"
- "Best fertilizer for cotton nitrogen deficiency"

Happy Farming! 🌾🚜
