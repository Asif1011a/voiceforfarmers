from flask import Flask, request, jsonify
from flask_cors import CORS
from build_rag_model import CropRAGModel
import os

app = Flask(__name__)
CORS(app)

# Initialize RAG model
print("🚀 Starting Voice4Farmers RAG API...")
rag_model = CropRAGModel()

# Load pre-built model if exists, otherwise build new one
if os.path.exists('rag_model'):
    rag_model.load_model('rag_model')
else:
    print("Building new RAG model...")
    rag_model.load_dataset()
    rag_model.create_embeddings()
    rag_model.build_index()
    rag_model.save_model()

print("✅ RAG Model loaded and ready!")

@app.route('/query', methods=['POST', 'OPTIONS'])
def query():
    if request.method == 'OPTIONS':
        return '', 200
    
    try:
        data = request.get_json()
        question = data.get('question', '')
        session_id = data.get('session_id', '')
        
        if not question:
            return jsonify({"error": "No question provided"}), 400
        
        print(f"\n📥 Query: {question}")
        print(f"Session: {session_id}")
        
        # Get answer from RAG model
        answer = rag_model.query(question, top_k=3)
        
        print(f"📤 Answer: {answer[:100]}...")
        
        return jsonify({
            "answer": answer,
            "session_id": session_id,
            "status": "success"
        }), 200
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        "status": "healthy",
        "model": "Voice4Farmers RAG",
        "documents": len(rag_model.documents)
    }), 200

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🌾 Voice4Farmers RAG API Server")
    print("="*60)
    print(f"📊 Loaded {len(rag_model.documents)} crop deficiency entries")
    print("🌐 Server running on http://localhost:5000")
    print("📡 Endpoint: POST /query")
    print("="*60 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=False)
