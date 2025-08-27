import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for the Flask application"""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'
    DEBUG = os.environ.get('FLASK_ENV') == 'development'
    
    # API Keys
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')
    
    # File upload settings
    UPLOAD_FOLDER = 'static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'txt', 'pdf', 'docx', 'pptx', 'png', 'jpg', 'jpeg', 'gif'}
    
    # Question generation settings
    MCQ_COUNT = 10
    MCQ_MARKS = 2
    SHORT_COUNT = 5
    SHORT_MARKS = 4
    LONG_COUNT = 5
    LONG_MARKS = 12
    
    # NER settings
    SPACY_MODEL = 'en_core_web_sm'
    
    # Gemini settings (Optimized for Speed)
    GEMINI_MODEL = 'gemini-1.5-flash'  # Fast model
    MAX_TOKENS = 2048                   # Reduced for faster response
    TEMPERATURE = 0.5                   # Lower for more predictable/faster output
    
    # Quality Control Configuration (Optimized for Speed)
    ENABLE_ENHANCED_NER = True          # Keep for quality
    ENABLE_SMART_CHUNKING = False       # Disable for speed - use simple chunking
    ENABLE_DISTRACTOR_GENERATION = False # Disable for speed - use basic options
    ENABLE_QUALITY_VALIDATION = True   # Keep basic validation only
    
    # Text Processing Configuration (Optimized)
    MAX_CHUNK_SIZE = 2500               # Larger chunks = fewer API calls
    CHUNK_OVERLAP_SIZE = 100            # Reduced overlap for speed
    MIN_QUESTION_LENGTH = 10
    MAX_QUESTION_LENGTH = 200
    
    # Performance Optimization
    FAST_MODE = True                    # Enable fast mode
    MAX_TEXT_LENGTH = 5000              # Limit text processing for speed
    PARALLEL_PROCESSING = False         # Keep false for stability
    
    # Entity Filtering Configuration
    MIN_ENTITY_FREQUENCY = 2
    MIN_ENTITY_LENGTH = 3
    MAX_ENTITIES_PER_TYPE = 15
    
    # Quality Thresholds
    MIN_QUALITY_SCORE = 0.3
    TARGET_QUALITY_SCORE = 0.7
    MAX_FALLBACK_RATIO = 0.3
    
    # Distractor Generation Configuration
    MAX_DISTRACTORS_PER_QUESTION = 3
    MIN_DISTRACTOR_SIMILARITY = 0.3
    MAX_DISTRACTOR_SIMILARITY = 0.8
    
    @staticmethod
    def init_app(app):
        """Initialize the Flask app with configuration"""
        # Create upload directory if it doesn't exist
        upload_path = os.path.join(app.instance_path, Config.UPLOAD_FOLDER)
        os.makedirs(upload_path, exist_ok=True)
