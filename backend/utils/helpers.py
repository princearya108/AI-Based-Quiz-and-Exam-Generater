import os
import re
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

def cleanup_temp_files(file_paths: List[str]) -> int:
    """
    Clean up temporary files
    
    Args:
        file_paths: List of file paths to delete
        
    Returns:
        Number of files successfully deleted
    """
    deleted_count = 0
    
    for file_path in file_paths:
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                deleted_count += 1
                logger.info(f"Deleted temporary file: {file_path}")
        except Exception as e:
            logger.error(f"Error deleting file {file_path}: {str(e)}")
    
    return deleted_count

def sanitize_text(text: str) -> str:
    """
    Sanitize text by removing unwanted characters and formatting
    
    Args:
        text: Input text to sanitize
        
    Returns:
        Sanitized text
    """
    if not text:
        return ""
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove non-printable characters except newlines and tabs
    text = ''.join(char for char in text if char.isprintable() or char in '\n\t')
    
    # Remove excessive newlines
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Remove leading/trailing whitespace
    text = text.strip()
    
    return text

def extract_keywords(text: str, max_keywords: int = 20) -> List[str]:
    """
    Extract keywords from text using simple frequency analysis
    
    Args:
        text: Input text
        max_keywords: Maximum number of keywords to return
        
    Returns:
        List of keywords
    """
    if not text:
        return []
    
    # Convert to lowercase and split into words
    words = re.findall(r'\b\w+\b', text.lower())
    
    # Common stop words to exclude
    stop_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
        'of', 'with', 'by', 'from', 'up', 'about', 'into', 'through', 'during',
        'before', 'after', 'above', 'below', 'is', 'are', 'was', 'were', 'be',
        'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
        'would', 'should', 'could', 'can', 'may', 'might', 'this', 'that',
        'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me',
        'him', 'her', 'us', 'them', 'my', 'your', 'his', 'its', 'our', 'their'
    }
    
    # Filter out stop words and short words
    filtered_words = [word for word in words if len(word) > 3 and word not in stop_words]
    
    # Count frequency
    word_freq = {}
    for word in filtered_words:
        word_freq[word] = word_freq.get(word, 0) + 1
    
    # Sort by frequency and return top keywords
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    keywords = [word for word, freq in sorted_words if freq > 1]  # Only words that appear more than once
    
    return keywords[:max_keywords]

def format_timestamp(timestamp: Optional[float] = None) -> str:
    """
    Format timestamp into readable string
    
    Args:
        timestamp: Unix timestamp (default: current time)
        
    Returns:
        Formatted timestamp string
    """
    if timestamp is None:
        timestamp = datetime.now().timestamp()
    
    dt = datetime.fromtimestamp(timestamp)
    return dt.strftime("%Y-%m-%d %H:%M:%S")

def validate_question_structure(question: Dict[str, Any], question_type: str) -> bool:
    """
    Validate that a question has the required structure
    
    Args:
        question: Question dictionary to validate
        question_type: Type of question (mcq, short, long)
        
    Returns:
        True if question structure is valid, False otherwise
    """
    if not isinstance(question, dict):
        return False
    
    # Common required fields
    required_fields = ['question', 'marks']
    
    # Type-specific required fields
    if question_type == 'mcq':
        required_fields.extend(['options', 'correct_answer'])
    elif question_type in ['short', 'long']:
        required_fields.extend(['sample_answer'])
    
    # Check if all required fields are present
    for field in required_fields:
        if field not in question:
            logger.warning(f"Missing required field '{field}' in {question_type} question")
            return False
    
    # Validate MCQ specific fields
    if question_type == 'mcq':
        options = question.get('options', {})
        if not isinstance(options, dict) or len(options) != 4:
            logger.warning("MCQ question must have exactly 4 options")
            return False
        
        required_options = {'A', 'B', 'C', 'D'}
        if set(options.keys()) != required_options:
            logger.warning("MCQ options must be labeled A, B, C, D")
            return False
        
        correct_answer = question.get('correct_answer', '')
        if correct_answer not in required_options:
            logger.warning("MCQ correct_answer must be one of A, B, C, D")
            return False
    
    return True

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 100) -> List[str]:
    """
    Split text into overlapping chunks
    
    Args:
        text: Text to chunk
        chunk_size: Size of each chunk in characters
        overlap: Number of characters to overlap between chunks
        
    Returns:
        List of text chunks
    """
    if not text or chunk_size <= 0:
        return []
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        
        # If this is not the last chunk, try to break at a sentence boundary
        if end < len(text):
            # Look for sentence endings within the last 200 characters
            search_start = max(end - 200, start)
            sentence_end = -1
            
            for i in range(end - 1, search_start - 1, -1):
                if text[i] in '.!?':
                    sentence_end = i + 1
                    break
            
            if sentence_end > start:
                end = sentence_end
        
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        
        # Move start position with overlap
        start = max(start + chunk_size - overlap, end)
        
        # Prevent infinite loop
        if start >= len(text):
            break
    
    return chunks

def calculate_readability_score(text: str) -> Dict[str, float]:
    """
    Calculate basic readability metrics for text
    
    Args:
        text: Input text
        
    Returns:
        Dictionary with readability metrics
    """
    if not text:
        return {'sentences': 0, 'words': 0, 'avg_words_per_sentence': 0}
    
    # Count sentences (rough approximation)
    sentences = len(re.findall(r'[.!?]+', text))
    if sentences == 0:
        sentences = 1  # Avoid division by zero
    
    # Count words
    words = len(re.findall(r'\b\w+\b', text))
    
    # Calculate average words per sentence
    avg_words_per_sentence = words / sentences if sentences > 0 else 0
    
    return {
        'sentences': sentences,
        'words': words,
        'avg_words_per_sentence': round(avg_words_per_sentence, 2),
        'readability_level': 'Easy' if avg_words_per_sentence < 15 else 'Medium' if avg_words_per_sentence < 25 else 'Hard'
    }

def generate_unique_id(prefix: str = '') -> str:
    """
    Generate a unique identifier
    
    Args:
        prefix: Optional prefix for the ID
        
    Returns:
        Unique identifier string
    """
    import uuid
    unique_part = str(uuid.uuid4()).replace('-', '')[:8]
    timestamp_part = str(int(datetime.now().timestamp()))[-6:]
    
    if prefix:
        return f"{prefix}_{timestamp_part}_{unique_part}"
    else:
        return f"{timestamp_part}_{unique_part}"

def safe_filename(filename: str) -> str:
    """
    Create a safe filename by removing/replacing problematic characters
    
    Args:
        filename: Original filename
        
    Returns:
        Safe filename
    """
    if not filename:
        return "untitled"
    
    # Remove or replace problematic characters
    safe_name = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Remove multiple underscores
    safe_name = re.sub(r'_+', '_', safe_name)
    
    # Remove leading/trailing dots and spaces
    safe_name = safe_name.strip('. ')
    
    # Ensure filename is not empty
    if not safe_name:
        safe_name = "untitled"
    
    return safe_name

def estimate_reading_time(text: str, words_per_minute: int = 200) -> Dict[str, Any]:
    """
    Estimate reading time for text
    
    Args:
        text: Input text
        words_per_minute: Average reading speed
        
    Returns:
        Dictionary with reading time estimates
    """
    if not text:
        return {'words': 0, 'minutes': 0, 'seconds': 0}
    
    word_count = len(re.findall(r'\b\w+\b', text))
    total_minutes = word_count / words_per_minute
    
    minutes = int(total_minutes)
    seconds = int((total_minutes - minutes) * 60)
    
    return {
        'words': word_count,
        'minutes': minutes,
        'seconds': seconds,
        'total_seconds': int(total_minutes * 60),
        'readable_time': f"{minutes}m {seconds}s" if minutes > 0 else f"{seconds}s"
    }
