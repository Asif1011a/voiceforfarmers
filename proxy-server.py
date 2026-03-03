from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

TARGET_API = "https://voice4farmers-api.onrender.com/query"

@app.route('/query', methods=['POST', 'OPTIONS'])
def proxy_query():
    if request.method == 'OPTIONS':
        return '', 200
    
    try:
        data = request.get_json()
        print(f"\n📤 Sending to backend: {data}")
        
        response = requests.post(TARGET_API, json=data, timeout=30)
        result = response.json()
        
        print(f"📥 Received from backend: {result}")
        print(f"Status Code: {response.status_code}\n")
        
        return jsonify(result), response.status_code
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("✅ CORS Proxy running on http://localhost:3000")
    print(f"📡 Forwarding requests to {TARGET_API}")
    app.run(port=3000, debug=True)
