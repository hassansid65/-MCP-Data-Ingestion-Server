"""
Configuration for MCP Ingestion Server
Loads configuration from .env file
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)
else:
    # Try .env.example as fallback
    env_example_path = Path(__file__).parent.parent / ".env.example"
    if env_example_path.exists():
        load_dotenv(env_example_path)

# Base paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = Path(os.getenv("DATA_DIR", str(BASE_DIR / "data")))
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", str(DATA_DIR / "uploads")))
PROCESSED_DIR = Path(os.getenv("PROCESSED_DIR", str(DATA_DIR / "processed")))

# Create directories
for dir_path in [DATA_DIR, UPLOAD_DIR, PROCESSED_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# ============================================================================
# MILVUS CONFIGURATION
# ============================================================================
MILVUS_HOST = os.getenv("MILVUS_HOST", "localhost")
MILVUS_PORT = os.getenv("MILVUS_PORT", "19530")
MILVUS_COLLECTION = os.getenv("MILVUS_COLLECTION", "document_embeddings")
MILVUS_USERNAME = os.getenv("MILVUS_USERNAME", None)
MILVUS_PASSWORD = os.getenv("MILVUS_PASSWORD", None)

# ============================================================================
# EMBEDDING CONFIGURATION
# ============================================================================
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3")
EMBEDDING_DIM = int(os.getenv("EMBEDDING_DIM", "1024"))
BATCH_SIZE = int(os.getenv("BATCH_SIZE", "32"))
HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY", None)
EMBEDDING_API_ENDPOINT = os.getenv("EMBEDDING_API_ENDPOINT", None)

# ============================================================================
# CHUNKING CONFIGURATION
# ============================================================================
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))
MIN_CHUNK_SIZE = int(os.getenv("MIN_CHUNK_SIZE", "100"))

# ============================================================================
# WEB SCRAPING CONFIGURATION
# ============================================================================
WEB_USER_AGENT = os.getenv("WEB_USER_AGENT", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
WEB_PROXY = os.getenv("WEB_PROXY", None)
WEB_TIMEOUT = int(os.getenv("WEB_TIMEOUT", "30"))

# ============================================================================
# FLASK CONFIGURATION
# ============================================================================
FLASK_HOST = os.getenv("FLASK_HOST", "0.0.0.0")
FLASK_PORT = int(os.getenv("FLASK_PORT", "5000"))
FLASK_DEBUG = os.getenv("FLASK_DEBUG", "True").lower() == "true"
FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "change-me-in-production")
MAX_UPLOAD_SIZE_MB = int(os.getenv("MAX_UPLOAD_SIZE_MB", "100"))

# ============================================================================
# MCP SERVER CONFIGURATION
# ============================================================================
MCP_SERVER_NAME = os.getenv("MCP_SERVER_NAME", "data-ingestion-server")
MCP_SERVER_VERSION = os.getenv("MCP_SERVER_VERSION", "1.0.0")

# ============================================================================
# SECURITY CONFIGURATION
# ============================================================================
CORS_ENABLED = os.getenv("CORS_ENABLED", "True").lower() == "true"
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5000,http://localhost:3000").split(",")
API_KEY = os.getenv("API_KEY", None)
JWT_SECRET = os.getenv("JWT_SECRET", None)

# ============================================================================
# PERFORMANCE CONFIGURATION
# ============================================================================
WORKER_THREADS = int(os.getenv("WORKER_THREADS", "4"))
CACHE_SIZE_MB = int(os.getenv("CACHE_SIZE_MB", "512"))
USE_GPU = os.getenv("USE_GPU", "True").lower() == "true"

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", None)

# ============================================================================
# EXTERNAL API KEYS
# ============================================================================
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", None)
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", None)
COHERE_API_KEY = os.getenv("COHERE_API_KEY", None)

# ============================================================================
# BACKUP CONFIGURATION
# ============================================================================
BACKUP_ENABLED = os.getenv("BACKUP_ENABLED", "False").lower() == "true"
BACKUP_INTERVAL_HOURS = int(os.getenv("BACKUP_INTERVAL_HOURS", "24"))
BACKUP_DIR = Path(os.getenv("BACKUP_DIR", str(BASE_DIR / "backups")))

# ============================================================================
# MONITORING CONFIGURATION
# ============================================================================
METRICS_ENABLED = os.getenv("METRICS_ENABLED", "False").lower() == "true"
METRICS_PORT = int(os.getenv("METRICS_PORT", "8000"))

# ============================================================================
# ENVIRONMENT CONFIGURATION
# ============================================================================
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
VERBOSE = os.getenv("VERBOSE", "True").lower() == "true"
TEST_MODE = os.getenv("TEST_MODE", "False").lower() == "true"

# ============================================================================
# SUPPORTED FILE TYPES
# ============================================================================
SUPPORTED_EXTENSIONS = {
    'pdf': ['.pdf'],
    'excel': ['.xlsx', '.xls'],
    'csv': ['.csv'],
    'json': ['.json'],
    'text': ['.txt'],
    'doc': ['.doc', '.docx'],
    'web': []  # URLs
}
