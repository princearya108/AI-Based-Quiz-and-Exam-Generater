import logging
from typing import List, Dict, Any
from config import Config
from services.enhanced_ner_service import EnhancedNERService
from services.smart_text_processor import SmartTextProcessor
from services.gemini_service import GeminiService
from services.distractor_generator import DistractorGenerator
from services.question_quality_validator import QuestionQualityValidator

logger = logging.getLogger(__name__)

class ImprovedQuestionGenerator:
    """Complete improved pipeline for high-quality question generation"""
    
    def __init__(self):
        """Initialize all components of the improved pipeline"""
        self.text_processor = SmartTextProcessor() if Config.ENABLE_SMART_CHUNKING else None
        self.ner_service = EnhancedNERService() if Config.ENABLE_ENHANCED_NER else None
        self.gemini_service = GeminiService()
        self.distractor_generator = DistractorGenerator() if Config.ENABLE_DISTRACTOR_GENERATION else None
        self.validator = QuestionQualityValidator() if Config.ENABLE_QUALITY_VALIDATION else None
        
        logger.info("Improved question generator initialized with all quality components")
    
    def generate_high_quality_questions(self, text: str) -> Dict[str, Any]:
        """
        Complete improved pipeline for question generation
        """
        try:
            logger.info(f"Starting high-quality question generation for text of {len(text)} characters")
            
            # Step 1: Preprocess and clean text
            cleaned_text = self._preprocess_text(text)
            if not cleaned_text:
                logger.warning("No valid text content after preprocessing")
                return self._get_fallback_result()
            
            # Step 2: Intelligent text chunking (if enabled)
            if self.text_processor and Config.ENABLE_SMART_CHUNKING:
                chunks = self.text_processor.intelligent_chunk_text(cleaned_text)
                logger.info(f"Text chunked into {len(chunks)} segments")
            else:
                chunks = [{'content': cleaned_text, 'type': 'full_text', 'index': 0}]
            
            # Step 3: Process each chunk separately
            all_questions = {'mcq': [], 'short': [], 'long': []}
            
            for chunk in chunks:
                chunk_questions = self._process_single_chunk(chunk)
                
                # Merge chunk questions
                for q_type in chunk_questions:
                    all_questions[q_type].extend(chunk_questions[q_type])
            
            # Step 4: Post-processing and validation
            if self.validator and Config.ENABLE_QUALITY_VALIDATION:
                validated_questions = self.validator.validate_and_clean_questions(all_questions)
                quality_report = self.validator.generate_quality_report(validated_questions)
            else:
                validated_questions = all_questions
                quality_report = {'overall_quality': 0.5, 'message': 'Quality validation disabled'}
            
            # Step 5: Final selection and balancing
            final_questions = self._select_best_questions(validated_questions)
            
            # Step 6: Generate final result
            result = {
                'questions': final_questions,
                'quality_report': quality_report,
                'processing_info': {
                    'chunks_processed': len(chunks),
                    'total_generated': sum(len(q_list) for q_list in all_questions.values()),
                    'final_count': sum(len(q_list) for q_list in final_questions.values()),
                    'enhancement_enabled': {
                        'smart_chunking': Config.ENABLE_SMART_CHUNKING,
                        'enhanced_ner': Config.ENABLE_ENHANCED_NER,
                        'distractor_generation': Config.ENABLE_DISTRACTOR_GENERATION,
                        'quality_validation': Config.ENABLE_QUALITY_VALIDATION
                    }
                }
            }
            
            logger.info(f"Question generation completed successfully. Quality score: {quality_report.get('overall_quality', 0):.2f}")
            return result
            
        except Exception as e:
            logger.error(f"Error in improved question generation: {str(e)}")
            return self._get_error_result(str(e))
    
    def _preprocess_text(self, text: str) -> str:
        """
        Clean and preprocess text before processing
        """
        if not text or not text.strip():
            return ""
        
        try:
            if self.text_processor:
                return self.text_processor.preprocess_text(text)
            else:
                # Basic preprocessing
                import re
                text = re.sub(r'\s+', ' ', text)
                text = re.sub(r'[^\w\s\.\,\!\?\:\;\-\(\)]', ' ', text)
                return text.strip()
        except Exception as e:
            logger.error(f"Error preprocessing text: {str(e)}")
            return text.strip()
    
    def _process_single_chunk(self, chunk: Dict) -> Dict[str, List[Dict]]:
        """
        Process a single text chunk with enhanced NER and quality controls
        """
        content = chunk['content']
        
        try:
            # Enhanced entity extraction and filtering (if enabled)
            if self.ner_service and Config.ENABLE_ENHANCED_NER:
                entities_data = self.ner_service.extract_entities(content)
                filtered_entities = entities_data.get('named_entities', [])
                conceptual_topics = entities_data.get('conceptual_topics', [])
                
                # Combine entities and topics for question generation
                question_topics = filtered_entities[:5]  # Top entities
                question_topics.extend([topic['text'] for topic in conceptual_topics[:5]])  # Top concepts
            else:
                # Fallback to basic topic extraction
                question_topics = self._basic_topic_extraction(content)
            
            # Skip if no relevant content
            if not question_topics:
                logger.warning(f"No relevant topics found in chunk {chunk.get('index', 'unknown')}")
                return {'mcq': [], 'short': [], 'long': []}
            
            # Generate questions with improved prompts
            chunk_questions = {
                'mcq': self._generate_improved_mcq(content, question_topics),
                'short': self._generate_improved_short(content, question_topics),
                'long': self._generate_improved_long(content, question_topics)
            }
            
            # Enhance MCQ distractors (if enabled)
            if self.distractor_generator and Config.ENABLE_DISTRACTOR_GENERATION:
                for question in chunk_questions['mcq']:
                    enhanced_question = self.distractor_generator.improve_mcq_options(question, content)
                    chunk_questions['mcq'][chunk_questions['mcq'].index(question)] = enhanced_question
            
            return chunk_questions
            
        except Exception as e:
            logger.error(f"Error processing chunk: {str(e)}")
            return {'mcq': [], 'short': [], 'long': []}
    
    def _basic_topic_extraction(self, text: str) -> List[str]:
        """
        Basic topic extraction fallback when enhanced NER is disabled
        """
        import re
        
        # Extract capitalized terms and potential topics
        topics = set()
        
        # Find capitalized terms
        capitalized = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
        topics.update(capitalized)
        
        # Find quoted terms
        quoted = re.findall(r'"([^"]+)"', text)
        topics.update(quoted)
        
        # Find technical terms with specific patterns
        technical = re.findall(r'\b\w+(?:tion|sion|ment|ness|ity)\b', text)
        topics.update(technical)
        
        # Filter and limit
        filtered_topics = [topic for topic in topics if len(topic) > 3 and len(topic) < 50]
        return filtered_topics[:10]
    
    def _generate_improved_mcq(self, content: str, topics: List[str]) -> List[Dict[str, Any]]:
        """
        Generate improved MCQ questions using enhanced prompts
        """
        try:
            # Use enhanced Gemini service with improved prompts
            questions = self.gemini_service.generate_questions_with_gemini(
                content, "mcq", Config.MCQ_COUNT
            )
            
            # Add metadata and validate
            for i, question in enumerate(questions):
                question['question_number'] = i + 1
                question['type'] = 'mcq'
                question['marks'] = Config.MCQ_MARKS
                question['source_topics'] = topics[:3]  # Track which topics were used
                
                # Ensure required fields
                if 'options' not in question:
                    question['options'] = {'A': 'Option A', 'B': 'Option B', 'C': 'Option C', 'D': 'Option D'}
                if 'correct_answer' not in question:
                    question['correct_answer'] = 'A'
                if 'explanation' not in question:
                    question['explanation'] = 'Explanation based on provided content'
            
            return questions[:Config.MCQ_COUNT]
            
        except Exception as e:
            logger.error(f"Error generating improved MCQ: {str(e)}")
            return self._generate_fallback_mcq(topics)
    
    def _generate_improved_short(self, content: str, topics: List[str]) -> List[Dict[str, Any]]:
        """
        Generate improved short answer questions
        """
        try:
            questions = self.gemini_service.generate_questions_with_gemini(
                content, "short", Config.SHORT_COUNT
            )
            
            # Add metadata
            for i, question in enumerate(questions):
                question['question_number'] = i + 1
                question['type'] = 'short'
                question['marks'] = Config.SHORT_MARKS
                question['source_topics'] = topics[:3]
                
                # Ensure required fields
                if 'sample_answer' not in question:
                    question['sample_answer'] = 'Answer based on provided content'
                if 'key_points' not in question:
                    question['key_points'] = 'Key concepts from the material'
            
            return questions[:Config.SHORT_COUNT]
            
        except Exception as e:
            logger.error(f"Error generating improved short questions: {str(e)}")
            return self._generate_fallback_short(topics)
    
    def _generate_improved_long(self, content: str, topics: List[str]) -> List[Dict[str, Any]]:
        """
        Generate improved long answer questions
        """
        try:
            questions = self.gemini_service.generate_questions_with_gemini(
                content, "long", Config.LONG_COUNT
            )
            
            # Add metadata
            for i, question in enumerate(questions):
                question['question_number'] = i + 1
                question['type'] = 'long'
                question['marks'] = Config.LONG_MARKS
                question['source_topics'] = topics[:3]
                
                # Ensure required fields
                if 'sample_answer' not in question:
                    question['sample_answer'] = 'Comprehensive answer based on provided content'
                if 'key_points' not in question:
                    question['key_points'] = 'Detailed analysis of main concepts'
            
            return questions[:Config.LONG_COUNT]
            
        except Exception as e:
            logger.error(f"Error generating improved long questions: {str(e)}")
            return self._generate_fallback_long(topics)
    
    def _generate_fallback_mcq(self, topics: List[str]) -> List[Dict[str, Any]]:
        """Generate diverse fallback MCQ questions"""
        questions = []
        
        # Different question templates to avoid repetition
        templates = [
            {
                'question': 'What is a key characteristic of effective implementation?',
                'options': {
                    'A': 'Following systematic procedures',
                    'B': 'Ignoring established guidelines',
                    'C': 'Using random approaches',
                    'D': 'Avoiding documentation'
                },
                'correct_answer': 'A',
                'explanation': 'Systematic procedures ensure consistent and reliable results.'
            },
            {
                'question': 'Which factor is most important for project success?',
                'options': {
                    'A': 'Proper planning and coordination',
                    'B': 'Improvised decision making',
                    'C': 'Minimal stakeholder involvement',
                    'D': 'Avoiding quality checks'
                },
                'correct_answer': 'A',
                'explanation': 'Proper planning and coordination are essential for successful project outcomes.'
            },
            {
                'question': 'What determines the quality of the final output?',
                'options': {
                    'A': 'Adherence to standards and best practices',
                    'B': 'Rushing through processes',
                    'C': 'Skipping validation steps',
                    'D': 'Using outdated methodologies'
                },
                'correct_answer': 'A',
                'explanation': 'Following standards and best practices ensures high-quality outputs.'
            },
            {
                'question': 'Which approach leads to better outcomes?',
                'options': {
                    'A': 'Evidence-based decision making',
                    'B': 'Assumption-based choices',
                    'C': 'Random selection methods',
                    'D': 'Avoiding data analysis'
                },
                'correct_answer': 'A',
                'explanation': 'Evidence-based decisions are more likely to produce successful results.'
            },
            {
                'question': 'What is essential for maintaining system reliability?',
                'options': {
                    'A': 'Regular monitoring and maintenance',
                    'B': 'Neglecting system updates',
                    'C': 'Ignoring performance metrics',
                    'D': 'Avoiding backup procedures'
                },
                'correct_answer': 'A',
                'explanation': 'Regular monitoring and maintenance prevent system failures and ensure reliability.'
            }
        ]
        
        for i in range(min(Config.MCQ_COUNT, len(templates))):
            template = templates[i]
            questions.append({
                'question_number': i + 1,
                'question': template['question'],
                'options': template['options'],
                'correct_answer': template['correct_answer'],
                'explanation': template['explanation'],
                'type': 'mcq',
                'marks': Config.MCQ_MARKS,
                'fallback': True
            })
        
        return questions
    
    def _generate_fallback_short(self, topics: List[str]) -> List[Dict[str, Any]]:
        """Generate diverse fallback short questions"""
        questions = []
        
        # Different question templates
        templates = [
            {
                'question': 'Describe the main components and their interactions.',
                'sample_answer': 'The main components work together through defined interfaces and protocols to achieve the desired functionality.',
                'key_points': 'Component identification, interaction patterns, functional relationships'
            },
            {
                'question': 'Explain the process flow and key decision points.',
                'sample_answer': 'The process follows a structured flow with critical decision points that determine the path and outcomes.',
                'key_points': 'Process steps, decision criteria, flow control mechanisms'
            },
            {
                'question': 'What are the primary benefits and potential challenges?',
                'sample_answer': 'The approach offers significant benefits in efficiency and reliability, while challenges include implementation complexity and resource requirements.',
                'key_points': 'Advantages, limitations, implementation considerations'
            },
            {
                'question': 'How can quality and performance be ensured?',
                'sample_answer': 'Quality and performance are maintained through systematic monitoring, regular evaluation, and continuous improvement processes.',
                'key_points': 'Quality assurance, performance metrics, improvement strategies'
            },
            {
                'question': 'Discuss the role of stakeholders in successful implementation.',
                'sample_answer': 'Stakeholders play crucial roles in planning, execution, and validation phases, contributing expertise and ensuring alignment with requirements.',
                'key_points': 'Stakeholder roles, responsibilities, collaboration mechanisms'
            }
        ]
        
        for i in range(min(Config.SHORT_COUNT, len(templates))):
            template = templates[i]
            questions.append({
                'question_number': i + 1,
                'question': template['question'],
                'sample_answer': template['sample_answer'],
                'key_points': template['key_points'],
                'type': 'short',
                'marks': Config.SHORT_MARKS,
                'fallback': True
            })
        
        return questions
    
    def _generate_fallback_long(self, topics: List[str]) -> List[Dict[str, Any]]:
        """Generate diverse fallback long questions"""
        questions = []
        
        # Different question templates
        templates = [
            {
                'question': 'Provide a comprehensive analysis of the system architecture, including its design principles and implementation strategies.',
                'sample_answer': 'The system architecture follows modular design principles with clear separation of concerns, scalable components, and robust integration mechanisms. Implementation strategies focus on incremental development, thorough testing, and continuous refinement.',
                'key_points': 'Architectural design, modularity, scalability, implementation approach, testing strategies'
            },
            {
                'question': 'Examine the lifecycle management process, discussing each phase and its critical success factors.',
                'sample_answer': 'The lifecycle management process encompasses planning, development, deployment, and maintenance phases. Each phase has specific objectives, deliverables, and success criteria that must be carefully managed to ensure overall project success.',
                'key_points': 'Lifecycle phases, planning strategies, development practices, deployment considerations, maintenance requirements'
            },
            {
                'question': 'Evaluate the benefits, challenges, and best practices for effective implementation in different contexts.',
                'sample_answer': 'Implementation benefits include improved efficiency and standardization, while challenges involve resource constraints and change management. Best practices emphasize stakeholder engagement, iterative development, and continuous monitoring.',
                'key_points': 'Benefits analysis, challenge identification, best practices, contextual considerations, success strategies'
            },
            {
                'question': 'Analyze the impact of emerging technologies and discuss future development possibilities.',
                'sample_answer': 'Emerging technologies are transforming traditional approaches by enabling automation, improving accuracy, and expanding capabilities. Future developments will likely focus on integration, intelligence, and user experience enhancements.',
                'key_points': 'Technology impact, transformation opportunities, future trends, development potential, strategic implications'
            },
            {
                'question': 'Discuss the governance framework and quality assurance mechanisms required for sustained success.',
                'sample_answer': 'Effective governance requires clear policies, defined roles, and accountability mechanisms. Quality assurance involves systematic monitoring, regular audits, and continuous improvement processes to maintain standards and performance.',
                'key_points': 'Governance structure, policy framework, quality standards, monitoring mechanisms, improvement processes'
            }
        ]
        
        for i in range(min(Config.LONG_COUNT, len(templates))):
            template = templates[i]
            questions.append({
                'question_number': i + 1,
                'question': template['question'],
                'sample_answer': template['sample_answer'],
                'key_points': template['key_points'],
                'type': 'long',
                'marks': Config.LONG_MARKS,
                'fallback': True
            })
        
        return questions
    
    def _select_best_questions(self, questions: Dict) -> Dict:
        """
        Select the best questions to meet requirements
        """
        final_questions = {'mcq': [], 'short': [], 'long': []}
        
        # Target counts
        target_counts = {
            'mcq': Config.MCQ_COUNT, 
            'short': Config.SHORT_COUNT, 
            'long': Config.LONG_COUNT
        }
        
        for q_type, target_count in target_counts.items():
            available_questions = questions.get(q_type, [])
            
            if not available_questions:
                continue
            
            # Sort by quality score if available
            if any(q.get('quality_score') for q in available_questions):
                available_questions.sort(key=lambda x: x.get('quality_score', 0), reverse=True)
            
            # Select top questions
            selected = available_questions[:target_count]
            final_questions[q_type] = selected
        
        return final_questions
    
    def _get_fallback_result(self) -> Dict[str, Any]:
        """Return fallback result when processing fails"""
        return {
            'questions': {
                'mcq': self._generate_fallback_mcq([]),
                'short': self._generate_fallback_short([]),
                'long': self._generate_fallback_long([])
            },
            'quality_report': {
                'overall_quality': 0.3,
                'message': 'Generated fallback questions due to processing issues'
            },
            'processing_info': {
                'status': 'fallback',
                'error': 'Text processing failed'
            }
        }
    
    def _get_error_result(self, error_message: str) -> Dict[str, Any]:
        """Return error result"""
        return {
            'questions': {'mcq': [], 'short': [], 'long': []},
            'quality_report': {
                'overall_quality': 0.0,
                'message': f'Generation failed: {error_message}'
            },
            'processing_info': {
                'status': 'error',
                'error': error_message
            }
        }
