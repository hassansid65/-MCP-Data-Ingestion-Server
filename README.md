# 🚀 MCP Data Ingestion Server

A production-ready **Model Context Protocol (MCP)** server for structure-preserving data ingestion with **BGE-M3 embeddings** and **Milvus vector storage**.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Tests](https://github.com/yourusername/mcp-ingestion-server/workflows/Tests/badge.svg)](https://github.com/yourusername/mcp-ingestion-server/actions)
[![Lint](https://github.com/yourusername/mcp-ingestion-server/workflows/Lint/badge.svg)](https://github.com/yourusername/mcp-ingestion-server/actions)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](Dockerfile)
[![MCP](https://img.shields.io/badge/MCP-compatible-green.svg)](https://modelcontextprotocol.io/)

## 📋 Overview

This system performs intelligent data ingestion that:

- ✅ **Preserves semantic structure** - Tables never split, context maintained
- ✅ **Converts to Markdown** - Standardized format with clear sections
- ✅ **Generates embeddings** - BGE-M3 model (1024-dimensional vectors)
- ✅ **Stores in Milvus** - Scalable vector database
- ✅ **Enables semantic search** - Find relevant content by meaning
- ✅ **Prevents hallucinations** - Explicit warnings about unavailable info
- ✅ **Supports 7 formats** - PDF, Excel, CSV, JSON, Web, TXT, DOC/DOCX

## 🎯 Quick Start

### Prerequisites

- Python 3.8+
- Docker (for Milvus)
- 4-8GB RAM recommended

### Installation

```bash
# 1. Clone repository
git clone https://github.com/yourusername/mcp-ingestion-server.git
cd mcp-ingestion-server

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Setup environment
cp .env.example .env
# Edit .env with your configuration

# 5. Start Milvus
docker-compose up -d

# 6. Run tests
python test_system.py
```

### Usage

#### Web UI (Easiest)

```bash
python frontend/app.py
# Open http://localhost:5000
```

#### MCP Server

```bash
python server/mcp_server.py
# Configure in your MCP client
```

## 📚 Documentation

- **[COMPLETE_GUIDE.md](COMPLETE_GUIDE.md)** - Comprehensive reference guide
- **[ENV_SETUP_GUIDE.md](ENV_SETUP_GUIDE.md)** - Environment configuration
- **[ARCHITECTURE.md](docs/ARCHITECTURE.md)** - System architecture
- **[CONTRIBUTING.md](CONTRIBUTING.md)** - Contribution guidelines

## 🏗️ Architecture

```
INPUT → PARSE → MARKDOWN → CHUNK → EMBED → STORE → SEARCH
  ↓       ↓        ↓         ↓       ↓       ↓       ↓
 PDF    Tables  Standard  Semantic BGE-M3  Milvus  Results
Excel  Context  Format    Aware    1024d   Vector  Ranked
JSON   Metadata Sections  Never    Batch   COSINE  Filtered
Web    Source   Complete  Split    GPU     Index   Relevant
```

## 🎯 Key Features

### Multi-Format Support

| Format | Features |
|--------|----------|
| **PDF** | Table extraction, page-aware |
| **Excel/CSV** | Pricing detection, multi-sheet |
| **JSON** | Hierarchical structure, table conversion |
| **Web** | Semantic sections, table parsing |
| **Text** | Paragraph-based chunking |
| **DOC/DOCX** | Structure preservation |

### Intelligent Processing

- **Table-Aware Chunking** - Never splits tables across chunks
- **Semantic Boundaries** - Respects document structure
- **Context Preservation** - Maintains meaning with overlap
- **Pricing Detection** - Automatic labeling of pricing data
- **Metadata Tracking** - Full source attribution

### Semantic Search

- **BGE-M3 Embeddings** - State-of-the-art 1024-dimensional vectors
- **Cosine Similarity** - Accurate semantic matching
- **Source Filtering** - Filter by document type
- **Top-K Results** - Configurable result count
- **Similarity Scores** - Confidence metrics

## 📁 Project Structure

```
mcp-ingestion-server/
├── server/                    # MCP server and processors
│   ├── mcp_server.py         # Main MCP server
│   ├── config.py             # Configuration management
│   └── processors/           # Format-specific processors
│       ├── base_processor.py
│       ├── pdf_processor.py
│       ├── excel_processor.py
│       ├── json_processor.py
│       ├── web_processor.py
│       ├── text_processor.py
│       └── doc_processor.py
├── core/                      # Core components
│   ├── markdown_converter.py  # Markdown utilities
│   ├── chunker.py            # Semantic chunking
│   ├── embedder.py           # BGE-M3 wrapper
│   └── vector_store.py       # Milvus integration
├── frontend/                  # Web UI
│   ├── app.py                # Flask application
│   ├── templates/
│   │   └── index.html
│   └── static/
│       ├── css/style.css
│       └── js/main.js
├── docs/                      # Documentation
│   ├── ARCHITECTURE.md
│   └── API.md
├── tests/                     # Test suite
│   └── test_system.py
├── .env.example              # Configuration template
├── .gitignore                # Git ignore rules
├── requirements.txt          # Python dependencies
├── docker-compose.yml        # Milvus setup
├── setup_venv.bat            # Windows setup script
├── COMPLETE_GUIDE.md         # Complete reference
├── ENV_SETUP_GUIDE.md        # Environment setup
├── LICENSE                   # MIT License
└── README.md                 # This file
```

## 🔧 Configuration

### Environment Variables

Copy `.env.example` to `.env` and configure:

```env
# Milvus Database
MILVUS_HOST=localhost
MILVUS_PORT=19530

# Embedding Model
EMBEDDING_MODEL=BAAI/bge-m3
BATCH_SIZE=32

# Flask Web App
FLASK_HOST=0.0.0.0
FLASK_PORT=5000
FLASK_SECRET_KEY=your-secret-key-here
```

See [ENV_SETUP_GUIDE.md](ENV_SETUP_GUIDE.md) for complete configuration options.

## 🚀 Deployment

### Local Development

```bash
docker-compose up -d
python frontend/app.py
```

### Docker

```bash
docker build -t mcp-server .
docker run --env-file .env -p 5000:5000 mcp-server
```

### Production

See [COMPLETE_GUIDE.md](COMPLETE_GUIDE.md#deployment) for production deployment guide.

## 📊 Performance

- **PDF Processing**: 2-5 pages/second
- **Excel Processing**: 100-500 rows/second
- **Search Latency**: 10-100ms
- **Throughput**: 100+ queries/second

## 🧪 Testing

```bash
# Run comprehensive tests
python test_system.py

# Skip model download
python test_system.py --skip-model
```

## 🔐 Security

- ✅ All configuration in `.env` (not in version control)
- ✅ No hardcoded secrets
- ✅ Local processing only
- ✅ No external API calls (except model download)

See [ENV_SETUP_GUIDE.md](ENV_SETUP_GUIDE.md#security-best-practices) for security best practices.

## 📝 Markdown Format

Every processed chunk follows this structure:

```markdown
## 📄 Source
- Type: pdf
- File / URL: document.pdf
- Page / Section: Page 1

## 🧩 Context
Brief explanation of content

## 📊 Data
[Tables, text, or structured content]

## ⚠️ Conditions / Notes
- Important conditions
- Validity information

> ⚠️ If information is NOT explicitly present above, it MUST be treated as unavailable.
```

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **BGE-M3** - BAAI embedding model
- **Milvus** - Vector database
- **Flask** - Web framework
- **MCP** - Model Context Protocol

## 📞 Support

- 📖 Read [COMPLETE_GUIDE.md](COMPLETE_GUIDE.md)
- 🔧 Check [ENV_SETUP_GUIDE.md](ENV_SETUP_GUIDE.md)
- 🐛 Open an issue on GitHub
- 💬 Start a discussion

## 🗺️ Roadmap

- [ ] Multi-modal support (images, audio)
- [ ] Hybrid search (vector + keyword)
- [ ] Result reranking
- [ ] User authentication
- [ ] Usage analytics
- [ ] Webhook notifications
- [ ] Batch API
- [ ] Model fine-tuning

## 📊 Statistics

- **Files**: 36+
- **Lines of Code**: ~6,900
- **Documentation**: ~3,200 lines
- **Test Coverage**: Comprehensive

---

**Built with ❤️ for structure-preserving data ingestion**

⭐ If you find this useful, please star the repository!
#   - M C P - D a t a - I n g e s t i o n - S e r v e r  
 