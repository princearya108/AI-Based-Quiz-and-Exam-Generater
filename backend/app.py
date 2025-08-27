from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import logging
from config import Config
from services.text_extraction import TextExtractionService
from services.gemini_service import GeminiService
from services.ner_service import NERService
from services.question_generator import QuestionGenerator
from services.topic_service import TopicService
from utils.file_handlers import allowed_file, save_uploaded_file
from utils.helpers import cleanup_temp_files

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app():
    """Application factory pattern"""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize extensions
    CORS(app)
    
    # Initialize app with config
    Config.init_app(app)
    
    return app

app = create_app()

# Initialize services
text_extractor = TextExtractionService()
gemini_service = GeminiService()
ner_service = NERService()
question_generator = QuestionGenerator()
topic_service = TopicService()

@app.route('/', methods=['GET'])
def home():
    """Health check endpoint"""
    return jsonify({
        'status': 'success',
        'message': 'AI Quiz & Exam Generator API is running',
        'version': '1.0.0'
    })

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file upload and text extraction"""
    try:
        # Check if file is present in request
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        text_input = request.form.get('text', '')
        
        if file.filename == '' and not text_input:
            return jsonify({'error': 'No file selected or text provided'}), 400
        
        extracted_text = text_input
        
        # Process uploaded file if present
        if file and file.filename != '':
            if not allowed_file(file.filename):
                return jsonify({'error': 'File type not supported'}), 400
            
            # Save uploaded file
            file_path = save_uploaded_file(file)
            
            # Extract text from file
            extracted_text += text_extractor.extract_text(file_path)
            
            # Clean up uploaded file
            cleanup_temp_files([file_path])
        
        if not extracted_text.strip():
            return jsonify({'error': 'No text could be extracted from the input'}), 400
        
        return jsonify({
            'status': 'success',
            'extracted_text': extracted_text,
            'message': 'Text extracted successfully'
        })
        
    except Exception as e:
        logger.error(f"Error in upload_file: {str(e)}")
        return jsonify({'error': f'Failed to process upload: {str(e)}'}), 500

@app.route('/api/generate-questions', methods=['POST'])
def generate_questions():
    """Generate exam questions from extracted text"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({'error': 'No text provided'}), 400
        
        input_text = data['text']
        
        if not input_text.strip():
            return jsonify({'error': 'Empty text provided'}), 400
        
        # Step 1: Expand text using Gemini
        logger.info("Expanding text using Gemini API...")
        expanded_text = gemini_service.expand_text(input_text)
        
        # Step 2: Extract entities using NER
        logger.info("Extracting entities using NER...")
        entities = ner_service.extract_entities(expanded_text)
        
        # Step 3: Generate questions
        logger.info("Generating questions...")
        questions = question_generator.generate_all_questions(
            expanded_text, entities
        )
        
        # Calculate marks distribution
        total_marks = (
            len(questions['mcq']) * Config.MCQ_MARKS +
            len(questions['short']) * Config.SHORT_MARKS +
            len(questions['long']) * Config.LONG_MARKS
        )
        
        response_data = {
            'status': 'success',
            'questions': questions,
            'entities': entities,
            'marks_distribution': {
                'mcq': len(questions['mcq']) * Config.MCQ_MARKS,
                'short': len(questions['short']) * Config.SHORT_MARKS,
                'long': len(questions['long']) * Config.LONG_MARKS,
                'total': total_marks
            },
            'expanded_text_preview': expanded_text[:500] + '...' if len(expanded_text) > 500 else expanded_text
        }
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Error in generate_questions: {str(e)}")
        return jsonify({'error': f'Failed to generate questions: {str(e)}'}), 500

@app.route('/api/export-paper', methods=['POST'])
def export_paper():
    """Export generated questions as a formatted exam paper"""
    try:
        data = request.get_json()
        
        if not data or 'questions' not in data:
            return jsonify({'error': 'No questions provided'}), 400
        
        # Generate formatted paper
        paper_content = question_generator.format_exam_paper(data['questions'])
        
        # Save to temporary file
        temp_file_path = 'static/temp_exam_paper.txt'
        with open(temp_file_path, 'w', encoding='utf-8') as f:
            f.write(paper_content)
        
        return send_file(
            temp_file_path,
            as_attachment=True,
            download_name='exam_paper.txt',
            mimetype='text/plain'
        )
        
    except Exception as e:
        logger.error(f"Error in export_paper: {str(e)}")
        return jsonify({'error': f'Failed to export paper: {str(e)}'}), 500

@app.route('/api/topics', methods=['GET'])
def get_topics():
    """Get available topics for topic-based quiz generation"""
    try:
        topics = topic_service.get_available_topics()
        return jsonify({
            'status': 'success',
            'topics': topics
        })
    except Exception as e:
        logger.error(f"Error getting topics: {str(e)}")
        return jsonify({'error': f'Failed to get topics: {str(e)}'}), 500

@app.route('/api/topics/<topic_id>', methods=['GET'])
def get_topic_details(topic_id):
    """Get detailed information about a specific topic"""
    try:
        topic_data = topic_service.get_topic_content(topic_id)
        
        if 'error' in topic_data:
            return jsonify({'error': topic_data['error']}), 404
        
        return jsonify({
            'status': 'success',
            'topic': topic_data
        })
    except Exception as e:
        logger.error(f"Error getting topic details: {str(e)}")
        return jsonify({'error': f'Failed to get topic details: {str(e)}'}), 500

@app.route('/api/topics/search', methods=['POST'])
def search_topics():
    """Search topics based on query"""
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({'error': 'Search query is required'}), 400
        
        query = data['query']
        results = topic_service.search_topics(query)
        
        return jsonify({
            'status': 'success',
            'query': query,
            'results': results
        })
    except Exception as e:
        logger.error(f"Error searching topics: {str(e)}")
        return jsonify({'error': f'Failed to search topics: {str(e)}'}), 500

@app.route('/api/generate-topic-questions', methods=['POST'])
def generate_topic_questions():
    """Generate questions based on selected topic and subtopics"""
    try:
        data = request.get_json()
        
        if not data or 'topic_id' not in data:
            return jsonify({'error': 'Topic ID is required'}), 400
        
        topic_id = data['topic_id']
        subtopics = data.get('subtopics', [])
        
        logger.info(f"Generating questions for topic: {topic_id}")
        if subtopics:
            logger.info(f"Selected subtopics: {subtopics}")
        
        # Generate topic-based questions
        result = topic_service.generate_topic_based_questions(topic_id, subtopics)
        
        if result['status'] == 'error':
            return jsonify({'error': result['error']}), 500
        
        # Calculate marks distribution
        questions = result['questions']
        total_marks = (
            len(questions['mcq']) * Config.MCQ_MARKS +
            len(questions['short']) * Config.SHORT_MARKS +
            len(questions['long']) * Config.LONG_MARKS
        )
        
        response_data = {
            'status': 'success',
            'topic': result['topic'],
            'selected_subtopics': result['selected_subtopics'],
            'questions': questions,
            'marks_distribution': {
                'mcq': len(questions['mcq']) * Config.MCQ_MARKS,
                'short': len(questions['short']) * Config.SHORT_MARKS,
                'long': len(questions['long']) * Config.LONG_MARKS,
                'total': total_marks
            },
            'content_source': result['content_source']
        }
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Error generating topic-based questions: {str(e)}")
        return jsonify({'error': f'Failed to generate topic-based questions: {str(e)}'}), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('static/uploads', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    # Run the application
    app.run(
        host=os.environ.get('FLASK_HOST', '127.0.0.1'),
        port=int(os.environ.get('FLASK_PORT', 5000)),
        debug=app.config['DEBUG']
    )
