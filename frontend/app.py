"""
Frontend Web Application
Simple UI for data ingestion and visualization
"""
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from pathlib import Path
import sys
import json

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from server.config import *
from server.processors import (
    PDFProcessor, ExcelProcessor, JSONProcessor,
    WebProcessor, TextProcessor, DocProcessor
)
from core import MarkdownConverter, SemanticChunker, BGEEmbedder, MilvusStore

app = Flask(__name__)
CORS(app)

# Initialize components
markdown_converter = MarkdownConverter()
chunker = SemanticChunker(CHUNK_SIZE, CHUNK_OVERLAP, MIN_CHUNK_SIZE)
embedder = None  # Lazy load
vector_store = MilvusStore(MILVUS_HOST, MILVUS_PORT, MILVUS_COLLECTION)

processors = {
    'pdf': PDFProcessor(),
    'excel': ExcelProcessor(),
    'csv': ExcelProcessor(),
    'json': JSONProcessor(),
    'web': WebProcessor(),
    'txt': TextProcessor(),
    'doc': DocProcessor(),
    'docx': DocProcessor()
}


def get_embedder():
    """Lazy load embedder"""
    global embedder
    if embedder is None:
        embedder = BGEEmbedder(EMBEDDING_MODEL, BATCH_SIZE)
        embedder.load_model()
    return embedder


@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file upload"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save file
        file_path = UPLOAD_DIR / file.filename
        file.save(str(file_path))
        
        # Process file
        ext = Path(file.filename).suffix.lower().lstrip('.')
        processor = processors.get(ext)
        
        if not processor:
            return jsonify({'error': f'Unsupported file type: {ext}'}), 400
        
        chunks = processor.process(str(file_path))
        
        # Generate embeddings
        emb = get_embedder()
        contents = [chunk['content'] for chunk in chunks]
        embeddings = emb.embed_texts(contents)
        
        # Store in Milvus
        metadata_list = [chunk['metadata'] for chunk in chunks]
        vector_store.insert_embeddings(embeddings, contents, metadata_list)
        
        return jsonify({
            'success': True,
            'message': f'Successfully processed {len(chunks)} chunks',
            'chunks': chunks,
            'embeddings': embeddings.tolist()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/ingest_url', methods=['POST'])
def ingest_url():
    """Handle URL ingestion"""
    try:
        data = request.get_json()
        url = data.get('url')
        
        if not url:
            return jsonify({'error': 'No URL provided'}), 400
        
        # Process URL
        processor = processors['web']
        chunks = processor.process(url)
        
        # Generate embeddings
        emb = get_embedder()
        contents = [chunk['content'] for chunk in chunks]
        embeddings = emb.embed_texts(contents)
        
        # Store in Milvus
        metadata_list = [chunk['metadata'] for chunk in chunks]
        vector_store.insert_embeddings(embeddings, contents, metadata_list)
        
        return jsonify({
            'success': True,
            'message': f'Successfully processed {len(chunks)} chunks from URL',
            'chunks': chunks,
            'embeddings': embeddings.tolist()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/search', methods=['POST'])
def search():
    """Handle search"""
    try:
        data = request.get_json()
        query = data.get('query')
        top_k = data.get('top_k', 5)
        source_type = data.get('source_type')
        
        if not query:
            return jsonify({'error': 'No query provided'}), 400
        
        # Generate query embedding
        emb = get_embedder()
        query_embedding = emb.embed_single(query)
        
        # Build filter
        filter_expr = None
        if source_type:
            filter_expr = f'source_type == "{source_type}"'
        
        # Search
        results = vector_store.search(query_embedding, top_k, filter_expr)
        
        return jsonify({
            'success': True,
            'results': results
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/documents', methods=['GET'])
def list_documents():
    """List all documents"""
    try:
        limit = request.args.get('limit', 100, type=int)
        documents = vector_store.get_all_documents(limit)
        
        return jsonify({
            'success': True,
            'documents': documents,
            'count': len(documents)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get system stats"""
    try:
        documents = vector_store.get_all_documents(1000)
        
        # Count by source type
        type_counts = {}
        for doc in documents:
            source_type = doc['source_type']
            type_counts[source_type] = type_counts.get(source_type, 0) + 1
        
        return jsonify({
            'success': True,
            'total_documents': len(documents),
            'by_type': type_counts
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def init_app():
    """Initialize application"""
    print("Initializing Frontend Application...")
    
    # Connect to Milvus
    try:
        vector_store.connect()
        vector_store.create_collection()
        print("✓ Connected to Milvus")
    except Exception as e:
        print(f"✗ Error connecting to Milvus: {e}")
        print("Please ensure Milvus is running")
    
    print("✓ Frontend ready at http://localhost:5000")


if __name__ == '__main__':
    init_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
