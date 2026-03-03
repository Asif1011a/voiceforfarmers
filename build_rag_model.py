import os
import json
import re
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

class CropRAGModel:
    def __init__(self):
        print("🌾 Initializing Crop RAG Model...")
        # Use local model cache to avoid network issues
        self.model = SentenceTransformer('all-MiniLM-L6-v2', device='cpu', cache_folder='.cache')
        self.documents = []
        self.embeddings = None
        self.index = None
        self.keyword_index = {}  # For keyword-based search
        
    def load_dataset(self, folder_path='.'):
        """Load all crop dataset files"""
        print("📂 Loading dataset files...")
        dataset_files = [
            'crop_dataset_part1.txt',
            'crop_dataset_part2.txt',
            'crop_dataset_part3.txt',
            'crop_dataset_part4.txt',
            'crop_dataset_part5.txt',
            'crop_dataset_part6.txt',
            'crop_dataset_part7.txt',
            'crop_dataset_part8.txt'
        ]
        
        for file in dataset_files:
            filepath = os.path.join(folder_path, file)
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                    self._parse_content(content)
        
        print(f"✅ Loaded {len(self.documents)} crop deficiency entries")
        self._build_keyword_index()
        
    def _parse_content(self, content):
        """Parse dataset content into structured documents with better chunking"""
        entries = content.split('\n\n')
        current_entry = {}
        
        for entry in entries:
            if not entry.strip():
                continue
                
            lines = entry.strip().split('\n')
            
            for line in lines:
                if line.startswith('==='):
                    continue
                elif ' - ' in line and 'Deficiency' in line:
                    if current_entry and 'title' in current_entry:
                        self.documents.append(current_entry)
                    current_entry = {'title': line.strip()}
                    # Extract crop name and deficiency type
                    parts = line.split(' - ')
                    if len(parts) == 2:
                        current_entry['crop'] = parts[0].strip()
                        current_entry['deficiency'] = parts[1].strip()
                elif line.startswith('Symptoms:'):
                    current_entry['symptoms'] = line.replace('Symptoms:', '').strip()
                elif line.startswith('Cause:'):
                    current_entry['cause'] = line.replace('Cause:', '').strip()
                elif line.startswith('Solutions:'):
                    current_entry['solutions'] = []
                elif line.startswith('- '):
                    if 'solutions' in current_entry:
                        current_entry['solutions'].append(line[2:].strip())
        
        if current_entry and 'title' in current_entry:
            self.documents.append(current_entry)
    
    def _build_keyword_index(self):
        """Build keyword index for better matching"""
        print("🔍 Building keyword index...")
        for idx, doc in enumerate(self.documents):
            # Extract keywords from crop name, deficiency, and symptoms
            keywords = set()
            
            if 'crop' in doc:
                keywords.update(self._extract_keywords(doc['crop']))
            if 'deficiency' in doc:
                keywords.update(self._extract_keywords(doc['deficiency']))
            if 'symptoms' in doc:
                keywords.update(self._extract_keywords(doc['symptoms']))
            
            for keyword in keywords:
                if keyword not in self.keyword_index:
                    self.keyword_index[keyword] = []
                self.keyword_index[keyword].append(idx)
        
        print(f"✅ Built keyword index with {len(self.keyword_index)} keywords")
    
    def _extract_keywords(self, text):
        """Extract meaningful keywords from text with crop name aliases"""
        # Convert to lowercase and remove special characters
        text = text.lower()
        text = re.sub(r'[^a-z0-9\s]', ' ', text)
        
        # Crop name aliases for better matching
        crop_aliases = {
            'paddy': ['rice', 'paddy', 'dhan'],
            'rice': ['rice', 'paddy', 'dhan'],
            'tomato': ['tomato', 'tamatar'],
            'potato': ['potato', 'aloo'],
            'wheat': ['wheat', 'gehun'],
            'maize': ['maize', 'corn', 'makka'],
            'corn': ['maize', 'corn', 'makka'],
            'onion': ['onion', 'pyaz'],
            'garlic': ['garlic', 'lehsun'],
            'chilli': ['chilli', 'chili', 'pepper', 'mirch'],
            'pepper': ['chilli', 'chili', 'pepper', 'mirch'],
            'brinjal': ['brinjal', 'eggplant', 'baingan'],
            'eggplant': ['brinjal', 'eggplant', 'baingan'],
            'cabbage': ['cabbage', 'patta gobi'],
            'cauliflower': ['cauliflower', 'phool gobi'],
            'grape': ['grape', 'grapes', 'angur'],
            'grapes': ['grape', 'grapes', 'angur'],
            'mango': ['mango', 'aam'],
            'banana': ['banana', 'kela'],
            'sugarcane': ['sugarcane', 'ganna'],
            'cotton': ['cotton', 'kapas'],
            'groundnut': ['groundnut', 'peanut', 'moongphali'],
            'peanut': ['groundnut', 'peanut', 'moongphali'],
            'soybean': ['soybean', 'soya'],
            'sunflower': ['sunflower', 'surajmukhi'],
            'mustard': ['mustard', 'sarson'],
            'chickpea': ['chickpea', 'chana', 'gram'],
            'gram': ['chickpea', 'chana', 'gram'],
            'pigeon pea': ['pigeon pea', 'arhar', 'tur'],
            'lentil': ['lentil', 'masoor', 'dal'],
            'carrot': ['carrot', 'gajar'],
            'radish': ['radish', 'mooli'],
            'beetroot': ['beetroot', 'beet', 'chukandar'],
            'cucumber': ['cucumber', 'kheera'],
            'pumpkin': ['pumpkin', 'kaddu'],
            'watermelon': ['watermelon', 'tarbooz'],
            'papaya': ['papaya', 'papita'],
            'guava': ['guava', 'amrud'],
            'pomegranate': ['pomegranate', 'anar'],
            'orange': ['orange', 'santra'],
            'lemon': ['lemon', 'nimbu'],
            'coconut': ['coconut', 'nariyal'],
            'turmeric': ['turmeric', 'haldi'],
            'ginger': ['ginger', 'adrak'],
            'coriander': ['coriander', 'dhaniya'],
            'cumin': ['cumin', 'jeera'],
            'fenugreek': ['fenugreek', 'methi'],
            'sorghum': ['sorghum', 'jowar'],
            'jowar': ['sorghum', 'jowar'],
            'pearl millet': ['pearl millet', 'bajra'],
            'bajra': ['pearl millet', 'bajra'],
            'finger millet': ['finger millet', 'ragi'],
            'ragi': ['finger millet', 'ragi'],
            'oats': ['oats', 'jai']
        }
        
        # Split into words
        words = text.split()
        
        # Filter out common words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
                      'of', 'with', 'by', 'from', 'as', 'is', 'are', 'was', 'were', 'be', 'my', 'has', 'have'}
        
        keywords = set()
        for w in words:
            if w not in stop_words and len(w) > 2:
                keywords.add(w)
                # Add aliases if this is a crop name
                if w in crop_aliases:
                    keywords.update(crop_aliases[w])
        
        return list(keywords)
    
    def create_embeddings(self):
        """Create vector embeddings for all documents with enhanced text"""
        print("🔄 Creating embeddings...")
        texts = []
        for doc in self.documents:
            # Create rich text representation for better semantic matching
            text_parts = []
            
            if 'crop' in doc:
                text_parts.append(f"Crop: {doc['crop']}")
            if 'deficiency' in doc:
                text_parts.append(f"Deficiency: {doc['deficiency']}")
            if 'symptoms' in doc:
                text_parts.append(f"Symptoms: {doc['symptoms']}")
            if 'cause' in doc:
                text_parts.append(f"Cause: {doc['cause']}")
            
            text = '. '.join(text_parts)
            texts.append(text)
        
        self.embeddings = self.model.encode(texts, show_progress_bar=True)
        print(f"✅ Created {len(self.embeddings)} embeddings")
        
    def build_index(self):
        """Build FAISS index for fast similarity search"""
        print("🔨 Building FAISS index...")
        dimension = self.embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(self.embeddings.astype('float32'))
        print("✅ FAISS index built successfully")
        
    def query(self, question, top_k=5):
        """Query the RAG model with enhanced matching"""
        # Step 1: Keyword-based filtering
        keyword_matches = self._keyword_search(question)
        
        # Step 2: Semantic search
        query_embedding = self.model.encode([question])
        distances, indices = self.index.search(query_embedding.astype('float32'), top_k * 2)
        
        # Step 3: Combine and rank results
        combined_results = self._combine_results(keyword_matches, indices[0], distances[0])
        
        # Get top results
        top_results = combined_results[:top_k]
        
        if not top_results:
            return "Information not available in knowledge base. Please ask about crop deficiencies, symptoms, or fertilizer recommendations."
        
        return self._format_answer(question, top_results)
    
    def _keyword_search(self, question):
        """Search using keywords with strict crop name priority"""
        keywords = self._extract_keywords(question)
        matches = {}
        question_lower = question.lower()
        
        # STEP 1: Find exact crop name matches (HIGHEST PRIORITY)
        crop_matched_indices = []
        for idx, doc in enumerate(self.documents):
            if 'crop' in doc:
                crop_name = doc['crop'].lower()
                crop_words = crop_name.split()
                
                # Check if any crop word is in the question
                for crop_word in crop_words:
                    if crop_word in question_lower:
                        matches[idx] = matches.get(idx, 0) + 100  # Very high priority
                        crop_matched_indices.append(idx)
                        break
        
        # STEP 2: If crop matched, only consider those documents
        if crop_matched_indices:
            # Filter to only crop-matched documents
            filtered_matches = {idx: score for idx, score in matches.items() if idx in crop_matched_indices}
            
            # Add deficiency/symptom keywords only to crop-matched docs
            for keyword in keywords:
                if keyword in self.keyword_index:
                    for doc_idx in self.keyword_index[keyword]:
                        if doc_idx in crop_matched_indices:
                            filtered_matches[doc_idx] = filtered_matches.get(doc_idx, 0) + 5
            
            sorted_matches = sorted(filtered_matches.items(), key=lambda x: x[1], reverse=True)
            return [idx for idx, _ in sorted_matches[:5]]
        
        # STEP 3: If no crop match, use general keyword search
        for keyword in keywords:
            if keyword in self.keyword_index:
                for doc_idx in self.keyword_index[keyword]:
                    matches[doc_idx] = matches.get(doc_idx, 0) + 1
        
        sorted_matches = sorted(matches.items(), key=lambda x: x[1], reverse=True)
        return [idx for idx, _ in sorted_matches[:10]]
    
    def _combine_results(self, keyword_matches, semantic_matches, distances):
        """Combine keyword and semantic search results"""
        result_scores = {}
        
        # Score keyword matches (higher weight)
        for rank, idx in enumerate(keyword_matches):
            result_scores[idx] = result_scores.get(idx, 0) + (10 - rank) * 2
        
        # Score semantic matches
        for rank, (idx, dist) in enumerate(zip(semantic_matches, distances)):
            # Lower distance = better match
            semantic_score = (10 - rank) * (1 / (1 + dist))
            result_scores[idx] = result_scores.get(idx, 0) + semantic_score
        
        # Sort by combined score
        sorted_results = sorted(result_scores.items(), key=lambda x: x[1], reverse=True)
        return [self.documents[idx] for idx, _ in sorted_results]
    
    def _format_answer(self, question, results):
        """Format the answer from retrieved documents"""
        if not results:
            return "Information not available in knowledge base."
        
        best_match = results[0]
        answer = f"{best_match['title']}\n\n"
        
        if 'symptoms' in best_match:
            answer += f"Symptoms: {best_match['symptoms']}\n\n"
        
        if 'cause' in best_match:
            answer += f"Cause: {best_match['cause']}\n\n"
        
        if 'solutions' in best_match and best_match['solutions']:
            answer += "Solutions:\n"
            for i, solution in enumerate(best_match['solutions'], 1):
                answer += f"{i}. {solution}\n"
        
        return answer
    
    def save_model(self, save_path='rag_model'):
        """Save the model and index"""
        print(f"💾 Saving model to {save_path}...")
        os.makedirs(save_path, exist_ok=True)
        
        # Save documents
        with open(f'{save_path}/documents.json', 'w', encoding='utf-8') as f:
            json.dump(self.documents, f, ensure_ascii=False, indent=2)
        
        # Save keyword index
        with open(f'{save_path}/keyword_index.json', 'w', encoding='utf-8') as f:
            json.dump(self.keyword_index, f, ensure_ascii=False, indent=2)
        
        # Save embeddings
        np.save(f'{save_path}/embeddings.npy', self.embeddings)
        
        # Save FAISS index
        faiss.write_index(self.index, f'{save_path}/faiss.index')
        
        print("✅ Model saved successfully")
    
    def load_model(self, load_path='rag_model'):
        """Load saved model"""
        print(f"📥 Loading model from {load_path}...")
        
        # Load documents
        with open(f'{load_path}/documents.json', 'r', encoding='utf-8') as f:
            self.documents = json.load(f)
        
        # Load keyword index
        with open(f'{load_path}/keyword_index.json', 'r', encoding='utf-8') as f:
            self.keyword_index = json.load(f)
        
        # Load embeddings
        self.embeddings = np.load(f'{load_path}/embeddings.npy')
        
        # Load FAISS index
        self.index = faiss.read_index(f'{load_path}/faiss.index')
        
        print("✅ Model loaded successfully")

# Main execution
if __name__ == "__main__":
    # Initialize RAG model
    rag = CropRAGModel()
    
    # Load dataset
    rag.load_dataset()
    
    # Create embeddings
    rag.create_embeddings()
    
    # Build index
    rag.build_index()
    
    # Save model
    rag.save_model()
    
    print("\n🎉 RAG Model is ready!")
    print("\nTest queries:")
    
    # Test queries
    test_questions = [
        "What are the symptoms of nitrogen deficiency in paddy?",
        "How to treat potassium deficiency in tomato?",
        "My wheat crop has yellow leaves, what should I do?",
        "Paddy leaves turning yellow",
        "Tomato blossom end rot"
    ]
    
    for question in test_questions:
        print(f"\n❓ Question: {question}")
        answer = rag.query(question)
        print(f"💡 Answer:\n{answer}")
        print("-" * 80)
