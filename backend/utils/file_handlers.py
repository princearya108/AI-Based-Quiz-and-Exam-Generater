import os
import uuid
import time
from werkzeug.utils import secure_filename
from werkzeug.datastructures import FileStorage
from config import Config
import logging

logger = logging.getLogger(__name__)

def allowed_file(filename: str) -> bool:
    """
    Check if the uploaded file has an allowed extension
    
    Args:
        filename: Name of the uploaded file
        
    Returns:
        True if file extension is allowed, False otherwise
    """
    if not filename:
        return False
    
    return ('.' in filename and 
            filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS)

def save_uploaded_file(file: FileStorage) -> str:
    """
    Save uploaded file to the designated upload folder
    
    Args:
        file: Uploaded file object
        
    Returns:
        Path to the saved file
        
    Raises:
        ValueError: If file is invalid or cannot be saved
    """
    if not file or not file.filename:
        raise ValueError("No file provided")
    
    if not allowed_file(file.filename):
        raise ValueError(f"File type not allowed: {file.filename}")
    
    try:
        # Create upload directory if it doesn't exist
        upload_dir = Config.UPLOAD_FOLDER
        os.makedirs(upload_dir, exist_ok=True)
        
        # Generate unique filename to avoid conflicts
        original_filename = secure_filename(file.filename)
        file_extension = os.path.splitext(original_filename)[1]
        unique_filename = f"{uuid.uuid4().hex}{file_extension}"
        
        # Full path for the file
        file_path = os.path.join(upload_dir, unique_filename)
        
        # Save the file
        file.save(file_path)
        
        logger.info(f"File saved successfully: {file_path}")
        return file_path
        
    except Exception as e:
        logger.error(f"Error saving file: {str(e)}")
        raise ValueError(f"Failed to save file: {str(e)}")

def get_file_info(file_path: str) -> dict:
    """
    Get information about a file
    
    Args:
        file_path: Path to the file
        
    Returns:
        Dictionary containing file information
    """
    try:
        if not os.path.exists(file_path):
            return {'exists': False, 'error': 'File not found'}
        
        file_stats = os.stat(file_path)
        file_size = file_stats.st_size
        
        # Get file size in human-readable format
        def format_size(size_bytes):
            if size_bytes == 0:
                return "0 B"
            size_names = ["B", "KB", "MB", "GB"]
            i = 0
            while size_bytes >= 1024.0 and i < len(size_names) - 1:
                size_bytes /= 1024.0
                i += 1
            return f"{size_bytes:.1f} {size_names[i]}"
        
        return {
            'exists': True,
            'path': file_path,
            'filename': os.path.basename(file_path),
            'size_bytes': file_size,
            'size_formatted': format_size(file_size),
            'extension': os.path.splitext(file_path)[1].lower(),
            'modified_time': file_stats.st_mtime
        }
        
    except Exception as e:
        logger.error(f"Error getting file info: {str(e)}")
        return {'exists': False, 'error': str(e)}

def validate_file_size(file: FileStorage) -> bool:
    """
    Validate that the uploaded file size is within limits
    
    Args:
        file: Uploaded file object
        
    Returns:
        True if file size is valid, False otherwise
    """
    if not file:
        return False
    
    try:
        # Get file size by seeking to end
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Reset to beginning
        
        return file_size <= Config.MAX_CONTENT_LENGTH
        
    except Exception as e:
        logger.error(f"Error validating file size: {str(e)}")
        return False

def get_file_type_category(filename: str) -> str:
    """
    Categorize file type based on extension
    
    Args:
        filename: Name of the file
        
    Returns:
        Category of the file (text, image, document)
    """
    if not filename:
        return 'unknown'
    
    extension = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    
    image_extensions = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff'}
    document_extensions = {'pdf', 'docx', 'pptx'}
    text_extensions = {'txt'}
    
    if extension in image_extensions:
        return 'image'
    elif extension in document_extensions:
        return 'document'
    elif extension in text_extensions:
        return 'text'
    else:
        return 'unknown'

def create_temp_file(content: str, extension: str = '.txt') -> str:
    """
    Create a temporary file with given content
    
    Args:
        content: Content to write to the file
        extension: File extension (default: .txt)
        
    Returns:
        Path to the created temporary file
    """
    try:
        # Create temp directory if it doesn't exist
        temp_dir = os.path.join(Config.UPLOAD_FOLDER, 'temp')
        os.makedirs(temp_dir, exist_ok=True)
        
        # Generate unique filename
        unique_filename = f"temp_{uuid.uuid4().hex}{extension}"
        temp_file_path = os.path.join(temp_dir, unique_filename)
        
        # Write content to file
        with open(temp_file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"Temporary file created: {temp_file_path}")
        return temp_file_path
        
    except Exception as e:
        logger.error(f"Error creating temporary file: {str(e)}")
        raise ValueError(f"Failed to create temporary file: {str(e)}")

def cleanup_old_files(directory: str, max_age_hours: int = 24) -> int:
    """
    Clean up old files from a directory
    
    Args:
        directory: Directory to clean
        max_age_hours: Maximum age of files to keep (in hours)
        
    Returns:
        Number of files deleted
    """
    if not os.path.exists(directory):
        return 0
    
    deleted_count = 0
    current_time = time.time()
    max_age_seconds = max_age_hours * 3600
    
    try:
        for filename in os.listdir(directory):
            file_path = os.path.join(directory, filename)
            
            if os.path.isfile(file_path):
                file_age = current_time - os.path.getmtime(file_path)
                
                if file_age > max_age_seconds:
                    os.remove(file_path)
                    deleted_count += 1
                    logger.info(f"Deleted old file: {file_path}")
        
        return deleted_count
        
    except Exception as e:
        logger.error(f"Error cleaning up old files: {str(e)}")
        return 0
