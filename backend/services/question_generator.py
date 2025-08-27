import random
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from config import Config
from services.gemini_service import GeminiService
from services.improved_question_generator import ImprovedQuestionGenerator
from services.fast_question_generator import FastQuestionGenerator

logger = logging.getLogger(__name__)

class QuestionGenerator:
    """Service for generating exam questions of different types"""
    
    def __init__(self):
        """Initialize the question generator"""
        self.gemini_service = GeminiService()
        self.improved_generator = ImprovedQuestionGenerator()
        self.fast_generator = FastQuestionGenerator()
        self.mcq_templates = self._load_mcq_templates()
        self.short_templates = self._load_short_templates()
        self.long_templates = self._load_long_templates()
    
    def generate_all_questions(self, text: str, entities: Dict[str, Any]) -> Dict[str, List[Dict]]:
        """
        Generate all types of questions from the given text and entities
        
        Args:
            text: Source text for question generation
            entities: Extracted entities and topics
            
        Returns:
            Dictionary containing lists of MCQ, short, and long questions
        """
        try:
            # Check if fast mode is enabled
            if getattr(Config, 'FAST_MODE', False):
                logger.info("Using FAST question generation pipeline")
                result = self.fast_generator.generate_questions_fast(text)
                
                # Extract questions from the fast result
                questions = result.get('questions', {})
                
                # Log performance information
                processing_info = result.get('processing_info', {})
                logger.info(f"Fast generation completed in {processing_info.get('processing_time_seconds', 0):.2f}s")
                
                return questions
            
            # Use improved question generator for quality
            elif self.improved_generator:
                logger.info("Using improved question generation pipeline")
                result = self.improved_generator.generate_high_quality_questions(text)
                
                # Extract questions from the improved result
                questions = result.get('questions', {})
                
                # Log quality information
                quality_report = result.get('quality_report', {})
                logger.info(f"Question quality score: {quality_report.get('overall_quality', 0):.2f}")
                
                return questions
            else:
                # Fallback to original method
                logger.info("Using original question generation method")
                return self._generate_original_questions(text, entities)
            
        except Exception as e:
            logger.error(f"Error generating questions: {str(e)}")
            return self._generate_original_questions(text, entities)
    
    def _generate_original_questions(self, text: str, entities: Dict[str, Any]) -> Dict[str, List[Dict]]:
        """
        Original question generation method as fallback
        """
        try:
            # Extract key topics for question generation
            from services.ner_service import NERService
            ner_service = NERService()
            question_topics = ner_service.get_question_topics(entities)
            
            # Generate different types of questions
            mcq_questions = self.generate_mcq_questions(text, question_topics)
            short_questions = self.generate_short_questions(text, question_topics)
            long_questions = self.generate_long_questions(text, question_topics)
            
            result = {
                'mcq': mcq_questions,
                'short': short_questions,
                'long': long_questions
            }
            
            logger.info(f"Generated {len(mcq_questions)} MCQ, {len(short_questions)} short, {len(long_questions)} long questions")
            return result
            
        except Exception as e:
            logger.error(f"Error in original question generation: {str(e)}")
            return {'mcq': [], 'short': [], 'long': []}
    
    def generate_mcq_questions(self, text: str, topics: List[str]) -> List[Dict[str, Any]]:
        """Generate multiple choice questions"""
        questions = []
        
        try:
            # Use Gemini API for question generation
            gemini_questions = self.gemini_service.generate_questions_with_gemini(
                text, "mcq", Config.MCQ_COUNT
            )
            
            if gemini_questions:
                questions.extend(gemini_questions)
            
            # If we don't have enough questions, generate using templates
            while len(questions) < Config.MCQ_COUNT and topics:
                template_question = self._generate_mcq_from_template(text, topics)
                if template_question:
                    questions.append(template_question)
            
            # Ensure we have exactly the required number of questions
            questions = questions[:Config.MCQ_COUNT]
            
            # Add question numbers and validate
            for i, question in enumerate(questions, 1):
                question['question_number'] = i
                question['type'] = 'mcq'
                question['marks'] = Config.MCQ_MARKS
                
                # Ensure all required fields are present
                if 'options' not in question:
                    question['options'] = {'A': 'Option A', 'B': 'Option B', 'C': 'Option C', 'D': 'Option D'}
                if 'correct_answer' not in question:
                    question['correct_answer'] = 'A'
                if 'explanation' not in question:
                    question['explanation'] = 'Explanation not provided'
            
            return questions
            
        except Exception as e:
            logger.error(f"Error generating MCQ questions: {str(e)}")
            return self._generate_fallback_mcq_questions(topics)
    
    def generate_short_questions(self, text: str, topics: List[str]) -> List[Dict[str, Any]]:
        """Generate short answer questions"""
        questions = []
        
        try:
            # Use Gemini API for question generation
            gemini_questions = self.gemini_service.generate_questions_with_gemini(
                text, "short", Config.SHORT_COUNT
            )
            
            if gemini_questions:
                questions.extend(gemini_questions)
            
            # If we don't have enough questions, generate using templates
            while len(questions) < Config.SHORT_COUNT and topics:
                template_question = self._generate_short_from_template(text, topics)
                if template_question:
                    questions.append(template_question)
            
            # Ensure we have exactly the required number of questions
            questions = questions[:Config.SHORT_COUNT]
            
            # Add question numbers and validate
            for i, question in enumerate(questions, 1):
                question['question_number'] = i
                question['type'] = 'short'
                question['marks'] = Config.SHORT_MARKS
                
                # Ensure all required fields are present
                if 'sample_answer' not in question:
                    question['sample_answer'] = 'Sample answer not provided'
                if 'key_points' not in question:
                    question['key_points'] = 'Key points not provided'
            
            return questions
            
        except Exception as e:
            logger.error(f"Error generating short questions: {str(e)}")
            return self._generate_fallback_short_questions(topics)
    
    def generate_long_questions(self, text: str, topics: List[str]) -> List[Dict[str, Any]]:
        """Generate long answer questions"""
        questions = []
        
        try:
            # Use Gemini API for question generation
            gemini_questions = self.gemini_service.generate_questions_with_gemini(
                text, "long", Config.LONG_COUNT
            )
            
            if gemini_questions:
                questions.extend(gemini_questions)
            
            # If we don't have enough questions, generate using templates
            while len(questions) < Config.LONG_COUNT and topics:
                template_question = self._generate_long_from_template(text, topics)
                if template_question:
                    questions.append(template_question)
            
            # Ensure we have exactly the required number of questions
            questions = questions[:Config.LONG_COUNT]
            
            # Add question numbers and validate
            for i, question in enumerate(questions, 1):
                question['question_number'] = i
                question['type'] = 'long'
                question['marks'] = Config.LONG_MARKS
                
                # Ensure all required fields are present
                if 'sample_answer' not in question:
                    question['sample_answer'] = 'Detailed answer not provided'
                if 'key_points' not in question:
                    question['key_points'] = 'Key points not provided'
            
            return questions
            
        except Exception as e:
            logger.error(f"Error generating long questions: {str(e)}")
            return self._generate_fallback_long_questions(topics)
    
    def _generate_mcq_from_template(self, text: str, topics: List[str]) -> Optional[Dict[str, Any]]:
        """Generate MCQ using templates"""
        if not topics:
            return None
        
        topic = random.choice(topics)
        template = random.choice(self.mcq_templates)
        
        # Find relevant sentences for the topic
        sentences = [s.strip() for s in text.split('.') if topic.lower() in s.lower()]
        if not sentences:
            return None
        
        relevant_sentence = random.choice(sentences)
        
        question_text = template.format(topic=topic, context=relevant_sentence[:100])
        
        return {
            'question': question_text,
            'options': {
                'A': f"Option A related to {topic}",
                'B': f"Option B related to {topic}",
                'C': f"Option C related to {topic}",
                'D': f"Option D related to {topic}"
            },
            'correct_answer': 'A',
            'explanation': f"This is the correct answer based on the context about {topic}",
            'marks': Config.MCQ_MARKS
        }
    
    def _generate_short_from_template(self, text: str, topics: List[str]) -> Optional[Dict[str, Any]]:
        """Generate short answer question using templates"""
        if not topics:
            return None
        
        topic = random.choice(topics)
        template = random.choice(self.short_templates)
        
        question_text = template.format(topic=topic)
        
        return {
            'question': question_text,
            'sample_answer': f"A concise answer about {topic} based on the provided content.",
            'key_points': f"Key aspects of {topic}, main concepts, practical applications",
            'marks': Config.SHORT_MARKS
        }
    
    def _generate_long_from_template(self, text: str, topics: List[str]) -> Optional[Dict[str, Any]]:
        """Generate long answer question using templates"""
        if not topics:
            return None
        
        topic = random.choice(topics)
        template = random.choice(self.long_templates)
        
        question_text = template.format(topic=topic)
        
        return {
            'question': question_text,
            'sample_answer': f"A comprehensive analysis of {topic} should include detailed explanation of concepts, examples, applications, and implications.",
            'key_points': f"Definition and overview, key characteristics, examples, applications, advantages/disadvantages, future prospects",
            'marks': Config.LONG_MARKS
        }
    
    def _load_mcq_templates(self) -> List[str]:
        """Load MCQ question templates"""
        return [
            "What is the primary characteristic of {topic}?",
            "Which of the following best describes {topic}?",
            "What is the main purpose of {topic}?",
            "Which statement about {topic} is correct?",
            "What distinguishes {topic} from other similar concepts?",
            "Which factor is most important for {topic}?",
            "What is the key principle behind {topic}?",
            "Which of the following is a feature of {topic}?",
            "What role does {topic} play in the given context?",
            "Which approach is commonly used for {topic}?"
        ]
    
    def _load_short_templates(self) -> List[str]:
        """Load short answer question templates"""
        return [
            "Explain the concept of {topic}.",
            "Describe the main features of {topic}.",
            "What is the significance of {topic}?",
            "How does {topic} work?",
            "What are the key characteristics of {topic}?",
            "Briefly explain the importance of {topic}.",
            "Describe the process involved in {topic}.",
            "What are the main components of {topic}?",
            "How is {topic} implemented or applied?",
            "What are the benefits of {topic}?"
        ]
    
    def _load_long_templates(self) -> List[str]:
        """Load long answer question templates"""
        return [
            "Discuss {topic} in detail, including its applications and implications.",
            "Analyze the concept of {topic} and explain its significance.",
            "Elaborate on {topic}, covering its principles, methods, and outcomes.",
            "Provide a comprehensive explanation of {topic} with relevant examples.",
            "Discuss the various aspects of {topic} and their interrelationships.",
            "Explain {topic} thoroughly, including its advantages and limitations.",
            "Analyze the implementation and impact of {topic}.",
            "Discuss the evolution and current state of {topic}.",
            "Provide a detailed analysis of {topic} and its practical applications.",
            "Explain the theoretical and practical aspects of {topic}."
        ]
    
    def _generate_fallback_mcq_questions(self, topics: List[str]) -> List[Dict[str, Any]]:
        """Generate fallback MCQ questions when other methods fail"""
        questions = []
        
        for i in range(Config.MCQ_COUNT):
            topic = topics[i % len(topics)] if topics else f"Topic {i+1}"
            
            questions.append({
                'question_number': i + 1,
                'question': f"What is the main characteristic of {topic}?",
                'options': {
                    'A': f"Primary feature of {topic}",
                    'B': f"Secondary aspect of {topic}",
                    'C': f"Alternative view of {topic}",
                    'D': f"Unrelated option to {topic}"
                },
                'correct_answer': 'A',
                'explanation': f"Option A correctly describes the main characteristic of {topic}",
                'type': 'mcq',
                'marks': Config.MCQ_MARKS
            })
        
        return questions
    
    def _generate_fallback_short_questions(self, topics: List[str]) -> List[Dict[str, Any]]:
        """Generate fallback short answer questions when other methods fail"""
        questions = []
        
        for i in range(Config.SHORT_COUNT):
            topic = topics[i % len(topics)] if topics else f"Topic {i+1}"
            
            questions.append({
                'question_number': i + 1,
                'question': f"Explain the concept of {topic}.",
                'sample_answer': f"The concept of {topic} involves key principles and applications as described in the source material.",
                'key_points': f"Definition, main features, significance, applications",
                'type': 'short',
                'marks': Config.SHORT_MARKS
            })
        
        return questions
    
    def _generate_fallback_long_questions(self, topics: List[str]) -> List[Dict[str, Any]]:
        """Generate fallback long answer questions when other methods fail"""
        questions = []
        
        for i in range(Config.LONG_COUNT):
            topic = topics[i % len(topics)] if topics else f"Topic {i+1}"
            
            questions.append({
                'question_number': i + 1,
                'question': f"Discuss {topic} in detail with relevant examples.",
                'sample_answer': f"A comprehensive discussion of {topic} should cover its fundamental concepts, practical applications, advantages, limitations, and future prospects.",
                'key_points': f"Introduction, detailed explanation, examples, analysis, conclusion",
                'type': 'long',
                'marks': Config.LONG_MARKS
            })
        
        return questions
    
    def format_exam_paper(self, questions: Dict[str, List[Dict]]) -> str:
        """Format questions into a complete exam paper"""
        paper_content = []
        
        # Header
        paper_content.append("=" * 60)
        paper_content.append("AI-GENERATED EXAMINATION PAPER")
        paper_content.append("=" * 60)
        paper_content.append(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        paper_content.append(f"Total Marks: 100")
        paper_content.append(f"Time: 3 Hours")
        paper_content.append("=" * 60)
        paper_content.append("")
        
        # Instructions
        paper_content.append("INSTRUCTIONS:")
        paper_content.append("1. Attempt all questions.")
        paper_content.append("2. All questions are compulsory.")
        paper_content.append("3. Write answers clearly and legibly.")
        paper_content.append("4. Time management is crucial.")
        paper_content.append("")
        paper_content.append("=" * 60)
        paper_content.append("")
        
        # Section A: MCQ
        paper_content.append("SECTION A: MULTIPLE CHOICE QUESTIONS")
        paper_content.append(f"(10 questions × 2 marks = 20 marks)")
        paper_content.append("-" * 40)
        paper_content.append("")
        
        for q in questions.get('mcq', []):
            paper_content.append(f"Q{q['question_number']}. {q['question']} ({q['marks']} marks)")
            for option_key, option_text in q['options'].items():
                paper_content.append(f"    {option_key}) {option_text}")
            paper_content.append("")
        
        # Section B: Short Answer
        paper_content.append("SECTION B: SHORT ANSWER QUESTIONS")
        paper_content.append(f"(5 questions × 4 marks = 20 marks)")
        paper_content.append("-" * 40)
        paper_content.append("")
        
        for q in questions.get('short', []):
            paper_content.append(f"Q{11 + q['question_number'] - 1}. {q['question']} ({q['marks']} marks)")
            paper_content.append("")
        
        # Section C: Long Answer
        paper_content.append("SECTION C: LONG ANSWER QUESTIONS")
        paper_content.append(f"(5 questions × 12 marks = 60 marks)")
        paper_content.append("-" * 40)
        paper_content.append("")
        
        for q in questions.get('long', []):
            paper_content.append(f"Q{16 + q['question_number'] - 1}. {q['question']} ({q['marks']} marks)")
            paper_content.append("")
        
        # Answer Key Section
        paper_content.append("=" * 60)
        paper_content.append("ANSWER KEY")
        paper_content.append("=" * 60)
        paper_content.append("")
        
        # MCQ Answers
        paper_content.append("SECTION A ANSWERS:")
        for q in questions.get('mcq', []):
            paper_content.append(f"Q{q['question_number']}: {q['correct_answer']} - {q.get('explanation', '')}")
        paper_content.append("")
        
        # Short Answer Key Points
        paper_content.append("SECTION B KEY POINTS:")
        for q in questions.get('short', []):
            paper_content.append(f"Q{11 + q['question_number'] - 1}: {q.get('key_points', '')}")
        paper_content.append("")
        
        # Long Answer Key Points
        paper_content.append("SECTION C KEY POINTS:")
        for q in questions.get('long', []):
            paper_content.append(f"Q{16 + q['question_number'] - 1}: {q.get('key_points', '')}")
        paper_content.append("")
        
        return "\n".join(paper_content)
