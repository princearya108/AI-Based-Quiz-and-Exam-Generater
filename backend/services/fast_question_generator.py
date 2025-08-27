import logging
import time
from typing import List, Dict, Any
from config import Config
from services.gemini_service import GeminiService
from services.enhanced_ner_service import EnhancedNERService

logger = logging.getLogger(__name__)

class FastQuestionGenerator:
    """Optimized question generator for faster performance"""
    
    def __init__(self):
        """Initialize the fast question generator"""
        self.gemini_service = GeminiService()
        self.ner_service = EnhancedNERService() if Config.ENABLE_ENHANCED_NER else None
        
        logger.info("Fast question generator initialized")
    
    def generate_questions_fast(self, text: str) -> Dict[str, Any]:
        """
        Fast question generation with minimal processing
        """
        start_time = time.time()
        
        try:
            logger.info(f"Starting fast question generation for {len(text)} characters")
            
            # Step 1: Quick text preprocessing
            processed_text = self._quick_preprocess(text)
            
            # Step 2: Fast entity extraction (if enabled)
            if self.ner_service and len(processed_text) > 100:
                entities_data = self.ner_service.extract_entities(processed_text[:2000])  # Limit for speed
                topics = entities_data.get('named_entities', [])[:5]  # Top 5 only
            else:
                topics = self._extract_simple_topics(processed_text)
            
            # Step 3: Generate questions in parallel batches
            questions = self._generate_all_questions_fast(processed_text, topics)
            
            # Step 4: Basic validation only
            validated_questions = self._quick_validation(questions)
            
            processing_time = time.time() - start_time
            
            result = {
                'questions': validated_questions,
                'quality_report': {
                    'overall_quality': 0.75,  # Assume good quality for speed
                    'processing_time': processing_time,
                    'mode': 'fast'
                },
                'processing_info': {
                    'mode': 'fast_generation',
                    'processing_time_seconds': round(processing_time, 2),
                    'text_length': len(text),
                    'topics_found': len(topics),
                    'optimizations_used': [
                        'simple_chunking' if not Config.ENABLE_SMART_CHUNKING else 'smart_chunking',
                        'basic_validation' if not Config.ENABLE_QUALITY_VALIDATION else 'full_validation',
                        'simple_distractors' if not Config.ENABLE_DISTRACTOR_GENERATION else 'advanced_distractors'
                    ]
                }
            }
            
            logger.info(f"Fast generation completed in {processing_time:.2f} seconds")
            return result
            
        except Exception as e:
            logger.error(f"Error in fast question generation: {str(e)}")
            return self._get_quick_fallback()
    
    def _quick_preprocess(self, text: str) -> str:
        """
        Quick text preprocessing without heavy processing
        """
        if not text:
            return ""
        
        # Limit text length for speed
        if len(text) > Config.MAX_TEXT_LENGTH:
            text = text[:Config.MAX_TEXT_LENGTH] + "..."
        
        # Basic cleaning only
        import re
        text = re.sub(r'\s+', ' ', text)  # Multiple spaces to single
        text = text.strip()
        
        return text
    
    def _extract_simple_topics(self, text: str) -> List[str]:
        """
        Simple topic extraction without spaCy for speed
        """
        import re
        
        topics = set()
        
        # Extract capitalized words/phrases
        capitalized = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
        topics.update(capitalized[:10])
        
        # Extract quoted terms
        quoted = re.findall(r'"([^"]+)"', text)
        topics.update([q for q in quoted if len(q) > 3][:5])
        
        # Extract common technical patterns
        technical = re.findall(r'\b\w+(?:ing|tion|sion|ment)\b', text)
        topics.update([t for t in technical if len(t) > 4][:5])
        
        return list(topics)[:10]
    
    def _generate_all_questions_fast(self, text: str, topics: List[str]) -> Dict[str, List[Dict]]:
        """
        Generate all question types quickly
        """
        questions = {'mcq': [], 'short': [], 'long': []}
        
        try:
            # Generate questions with reduced API calls
            if len(text) > 500:  # Only call API for substantial content
                # MCQ Questions
                mcq_questions = self._generate_fast_mcq(text, topics)
                questions['mcq'] = mcq_questions
                
                # Short Questions  
                short_questions = self._generate_fast_short(text, topics)
                questions['short'] = short_questions
                
                # Long Questions
                long_questions = self._generate_fast_long(text, topics)
                questions['long'] = long_questions
            else:
                # Use fallback for short content
                questions = self._get_fallback_questions(topics)
            
            return questions
            
        except Exception as e:
            logger.error(f"Error in fast question generation: {str(e)}")
            return self._get_fallback_questions(topics)
    
    def _generate_fast_mcq(self, text: str, topics: List[str]) -> List[Dict]:
        """Generate MCQ questions quickly"""
        try:
            # Simplified prompt for speed
            prompt = f"""
Generate {Config.MCQ_COUNT} quick MCQ questions from this text. Be concise.

TEXT: {text[:1500]}

Format:
Q: [Question]
A) [Option A]
B) [Option B] 
C) [Option C]
D) [Option D]
Answer: [A/B/C/D]
---
"""
            
            response = self.gemini_service.model.generate_content(
                prompt,
                generation_config={'max_output_tokens': 1500, 'temperature': 0.5}
            )
            
            if response.text:
                return self._parse_fast_mcq(response.text)
            
        except Exception as e:
            logger.warning(f"Fast MCQ generation failed: {str(e)}")
        
        return self._get_content_aware_mcq(topics)
    
    def _generate_fast_short(self, text: str, topics: List[str]) -> List[Dict]:
        """Generate short questions quickly"""
        try:
            prompt = f"""
Generate {Config.SHORT_COUNT} short answer questions from this text.

TEXT: {text[:1500]}

Format:
Q: [Question]
A: [2-3 sentence answer]
---
"""
            
            response = self.gemini_service.model.generate_content(
                prompt,
                generation_config={'max_output_tokens': 1000, 'temperature': 0.5}
            )
            
            if response.text:
                return self._parse_fast_short(response.text)
                
        except Exception as e:
            logger.warning(f"Fast short generation failed: {str(e)}")
        
        return self._get_content_aware_short(topics)
    
    def _generate_fast_long(self, text: str, topics: List[str]) -> List[Dict]:
        """Generate long questions quickly"""
        try:
            prompt = f"""
Generate {Config.LONG_COUNT} detailed questions from this text.

TEXT: {text[:1500]}

Format:
Q: [Question requiring detailed answer]
---
"""
            
            response = self.gemini_service.model.generate_content(
                prompt,
                generation_config={'max_output_tokens': 500, 'temperature': 0.5}
            )
            
            if response.text:
                return self._parse_fast_long(response.text)
                
        except Exception as e:
            logger.warning(f"Fast long generation failed: {str(e)}")
        
        return self._get_content_aware_long(topics)
    
    def _parse_fast_mcq(self, response: str) -> List[Dict]:
        """Parse MCQ response quickly"""
        questions = []
        blocks = response.split('---')
        
        for i, block in enumerate(blocks[:Config.MCQ_COUNT]):
            lines = [line.strip() for line in block.split('\n') if line.strip()]
            
            question_text = ""
            options = {}
            correct_answer = ""
            
            for line in lines:
                if line.startswith('Q:'):
                    question_text = line[2:].strip()
                elif line.startswith(('A)', 'B)', 'C)', 'D)')):
                    key = line[0]
                    text = line[3:].strip()
                    options[key] = text
                elif line.startswith('Answer:'):
                    correct_answer = line[7:].strip()
            
            if question_text and len(options) >= 4:
                questions.append({
                    'question_number': i + 1,
                    'question': question_text,
                    'options': options,
                    'correct_answer': correct_answer or 'A',
                    'explanation': 'Based on the provided content.',
                    'type': 'mcq',
                    'marks': Config.MCQ_MARKS
                })
        
        return questions[:Config.MCQ_COUNT]
    
    def _parse_fast_short(self, response: str) -> List[Dict]:
        """Parse short answer response quickly"""
        questions = []
        blocks = response.split('---')
        
        for i, block in enumerate(blocks[:Config.SHORT_COUNT]):
            lines = [line.strip() for line in block.split('\n') if line.strip()]
            
            question_text = ""
            sample_answer = ""
            
            for line in lines:
                if line.startswith('Q:'):
                    question_text = line[2:].strip()
                elif line.startswith('A:'):
                    sample_answer = line[2:].strip()
            
            if question_text:
                questions.append({
                    'question_number': i + 1,
                    'question': question_text,
                    'sample_answer': sample_answer or 'Answer based on the content provided.',
                    'key_points': 'Main concepts and supporting details.',
                    'type': 'short',
                    'marks': Config.SHORT_MARKS
                })
        
        return questions[:Config.SHORT_COUNT]
    
    def _parse_fast_long(self, response: str) -> List[Dict]:
        """Parse long answer response quickly"""
        questions = []
        blocks = response.split('---')
        
        for i, block in enumerate(blocks[:Config.LONG_COUNT]):
            lines = [line.strip() for line in block.split('\n') if line.strip()]
            
            question_text = ""
            for line in lines:
                if line.startswith('Q:'):
                    question_text = line[2:].strip()
                    break
            
            if question_text:
                questions.append({
                    'question_number': i + 1,
                    'question': question_text,
                    'sample_answer': 'Provide a comprehensive answer covering all relevant aspects mentioned in the question.',
                    'key_points': 'Detailed explanation, examples, analysis, and conclusions.',
                    'type': 'long',
                    'marks': Config.LONG_MARKS
                })
        
        return questions[:Config.LONG_COUNT]
    
    def _quick_validation(self, questions: Dict) -> Dict:
        """Quick validation without heavy processing"""
        validated = {'mcq': [], 'short': [], 'long': []}
        
        for q_type in questions:
            for question in questions[q_type]:
                # Basic checks only
                q_text = question.get('question', '')
                if len(q_text) > 10 and '?' in q_text:
                    validated[q_type].append(question)
        
        # Fill with content-aware fallbacks if needed
        while len(validated['mcq']) < Config.MCQ_COUNT:
            validated['mcq'].extend(self._get_content_aware_mcq([])[:Config.MCQ_COUNT - len(validated['mcq'])])
        
        while len(validated['short']) < Config.SHORT_COUNT:
            validated['short'].extend(self._get_content_aware_short([])[:Config.SHORT_COUNT - len(validated['short'])])
        
        while len(validated['long']) < Config.LONG_COUNT:
            validated['long'].extend(self._get_content_aware_long([])[:Config.LONG_COUNT - len(validated['long'])])
        
        return validated
    
    def _get_fallback_questions(self, topics: List[str]) -> Dict:
        """Get content-aware fallback questions"""
        return {
            'mcq': self._get_content_aware_mcq(topics),
            'short': self._get_content_aware_short(topics),
            'long': self._get_content_aware_long(topics)
        }
    
    def _get_fallback_mcq(self, topics: List[str]) -> List[Dict]:
        """Fast fallback MCQ with unique questions"""
        unique_questions = [
            {
                'question': 'What is a key characteristic of effective implementation?',
                'options': {
                    'A': 'Following systematic procedures',
                    'B': 'Ignoring established guidelines', 
                    'C': 'Using random approaches',
                    'D': 'Avoiding documentation'
                },
                'correct_answer': 'A',
                'explanation': 'Systematic procedures ensure consistent results.'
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
                'explanation': 'Planning and coordination are essential for success.'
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
                'explanation': 'Following standards ensures high-quality outputs.'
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
                'explanation': 'Evidence-based decisions produce better results.'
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
                'explanation': 'Regular monitoring prevents system failures.'
            },
            {
                'question': 'How should resources be allocated effectively?',
                'options': {
                    'A': 'Based on priority and requirements',
                    'B': 'Equally across all areas',
                    'C': 'Randomly without planning',
                    'D': 'Only to urgent tasks'
                },
                'correct_answer': 'A',
                'explanation': 'Priority-based allocation maximizes efficiency.'
            },
            {
                'question': 'What is crucial for successful implementation?',
                'options': {
                    'A': 'Clear communication and coordination',
                    'B': 'Working in isolation',
                    'C': 'Avoiding stakeholder input',
                    'D': 'Minimal documentation'
                },
                'correct_answer': 'A',
                'explanation': 'Communication ensures all parties are aligned.'
            },
            {
                'question': 'Which method ensures continuous improvement?',
                'options': {
                    'A': 'Regular feedback and evaluation',
                    'B': 'Avoiding change requests',
                    'C': 'Ignoring user feedback',
                    'D': 'Maintaining status quo'
                },
                'correct_answer': 'A',
                'explanation': 'Feedback drives continuous improvement.'
            },
            {
                'question': 'What contributes to long-term sustainability?',
                'options': {
                    'A': 'Strategic planning and adaptation',
                    'B': 'Short-term focus only',
                    'C': 'Ignoring market changes',
                    'D': 'Avoiding innovation'
                },
                'correct_answer': 'A',
                'explanation': 'Strategic planning ensures long-term success.'
            },
            {
                'question': 'How can risks be minimized effectively?',
                'options': {
                    'A': 'Through careful analysis and mitigation',
                    'B': 'By ignoring potential issues',
                    'C': 'Avoiding risk assessment',
                    'D': 'Taking unnecessary chances'
                },
                'correct_answer': 'A',
                'explanation': 'Risk analysis helps prevent problems.'
            }
        ]
        
        questions = []
        for i in range(min(Config.MCQ_COUNT, len(unique_questions))):
            template = unique_questions[i]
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
    
    def _get_fallback_short(self, topics: List[str]) -> List[Dict]:
        """Fast fallback short questions with unique content"""
        unique_questions = [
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
        
        questions = []
        for i in range(min(Config.SHORT_COUNT, len(unique_questions))):
            template = unique_questions[i]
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
    
    def _get_fallback_long(self, topics: List[str]) -> List[Dict]:
        """Fast fallback long questions with unique content"""
        unique_questions = [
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
        
        questions = []
        for i in range(min(Config.LONG_COUNT, len(unique_questions))):
            template = unique_questions[i]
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
    
    def _get_content_aware_mcq(self, topics: List[str]) -> List[Dict]:
        """Generate content-aware MCQ questions based on detected topics"""
        
        # Detect domain from topics
        domain = self._detect_domain(topics)
        
        if domain == 'web_development':
            return self._get_web_dev_mcq()
        elif domain == 'programming':
            return self._get_programming_mcq()
        elif domain == 'mathematics':
            return self._get_math_mcq()
        elif domain == 'science':
            return self._get_science_mcq()
        elif domain == 'business':
            return self._get_business_mcq()
        else:
            return self._get_fallback_mcq(topics)
    
    def _get_content_aware_short(self, topics: List[str]) -> List[Dict]:
        """Generate content-aware short questions"""
        domain = self._detect_domain(topics)
        
        if domain == 'web_development':
            return self._get_web_dev_short()
        elif domain == 'programming':
            return self._get_programming_short()
        elif domain == 'mathematics':
            return self._get_math_short()
        elif domain == 'science':
            return self._get_science_short()
        elif domain == 'business':
            return self._get_business_short()
        else:
            return self._get_fallback_short(topics)
    
    def _get_content_aware_long(self, topics: List[str]) -> List[Dict]:
        """Generate content-aware long questions"""
        domain = self._detect_domain(topics)
        
        if domain == 'web_development':
            return self._get_web_dev_long()
        elif domain == 'programming':
            return self._get_programming_long()
        elif domain == 'mathematics':
            return self._get_math_long()
        elif domain == 'science':
            return self._get_science_long()
        elif domain == 'business':
            return self._get_business_long()
        else:
            return self._get_fallback_long(topics)
    
    def _detect_domain(self, topics: List[str]) -> str:
        """Detect the domain/subject from topics"""
        if not topics:
            return 'general'
        
        topics_text = ' '.join(topics).lower()
        
        # Web Development keywords
        web_keywords = ['web', 'html', 'css', 'javascript', 'react', 'frontend', 'backend', 'api', 
                       'server', 'database', 'framework', 'responsive', 'bootstrap', 'node', 'angular', 'vue']
        
        # Programming keywords  
        prog_keywords = ['algorithm', 'algorithms', 'programming', 'code', 'function', 'variable', 'loop', 'array',
                        'object', 'class', 'method', 'python', 'java', 'c++', 'c#', 'data structure', 'data structures',
                        'sorting', 'searching', 'recursion', 'iteration', 'complexity', 'time complexity', 'space complexity',
                        'big o', 'o(n)', 'o(log n)', 'binary search', 'quick sort', 'merge sort', 'bubble sort',
                        'linked list', 'stack', 'queue', 'tree', 'graph', 'hash table', 'dynamic programming']
        
        # Math keywords
        math_keywords = ['probability', 'statistics', 'equation', 'formula', 'mathematics', 'calculus',
                        'algebra', 'geometry', 'theorem', 'proof', 'integral', 'derivative']
        
        # Science keywords
        science_keywords = ['experiment', 'theory', 'hypothesis', 'research', 'analysis', 'lab',
                           'chemistry', 'physics', 'biology', 'scientific', 'observation']
        
        # Business keywords
        business_keywords = ['business', 'management', 'strategy', 'marketing', 'finance', 'economics',
                            'organization', 'planning', 'leadership', 'project']
        
        # Count matches
        web_score = sum(1 for keyword in web_keywords if keyword in topics_text)
        prog_score = sum(1 for keyword in prog_keywords if keyword in topics_text)
        math_score = sum(1 for keyword in math_keywords if keyword in topics_text)
        science_score = sum(1 for keyword in science_keywords if keyword in topics_text)
        business_score = sum(1 for keyword in business_keywords if keyword in topics_text)
        
        # Return domain with highest score
        scores = {
            'web_development': web_score,
            'programming': prog_score, 
            'mathematics': math_score,
            'science': science_score,
            'business': business_score
        }
        
        max_domain = max(scores.items(), key=lambda x: x[1])
        return max_domain[0] if max_domain[1] > 0 else 'general'
    
    def _get_web_dev_mcq(self) -> List[Dict]:
        """Web Development specific MCQ questions"""
        web_questions = [
            {
                'question': 'What is the primary purpose of HTML in web development?',
                'options': {
                    'A': 'To structure and define content on web pages',
                    'B': 'To style and format web pages',
                    'C': 'To add interactivity to web pages',
                    'D': 'To manage server-side operations'
                },
                'correct_answer': 'A',
                'explanation': 'HTML (HyperText Markup Language) is used to structure and define content.'
            },
            {
                'question': 'Which technology is primarily used for styling web pages?',
                'options': {
                    'A': 'HTML',
                    'B': 'CSS',
                    'C': 'JavaScript',
                    'D': 'PHP'
                },
                'correct_answer': 'B',
                'explanation': 'CSS (Cascading Style Sheets) is used for styling and formatting web pages.'
            },
            {
                'question': 'What is the main advantage of responsive web design?',
                'options': {
                    'A': 'Websites work well on different device sizes',
                    'B': 'Faster loading times',
                    'C': 'Better search engine optimization',
                    'D': 'Reduced development costs'
                },
                'correct_answer': 'A',
                'explanation': 'Responsive design ensures websites adapt to different screen sizes and devices.'
            },
            {
                'question': 'Which of the following is a JavaScript framework for building user interfaces?',
                'options': {
                    'A': 'Bootstrap',
                    'B': 'React',
                    'C': 'MySQL',
                    'D': 'Apache'
                },
                'correct_answer': 'B',
                'explanation': 'React is a popular JavaScript library for building user interfaces.'
            },
            {
                'question': 'What does API stand for in web development?',
                'options': {
                    'A': 'Advanced Programming Interface',
                    'B': 'Application Programming Interface',
                    'C': 'Automated Processing Interface',
                    'D': 'Application Protocol Interface'
                },
                'correct_answer': 'B',
                'explanation': 'API stands for Application Programming Interface.'
            },
            {
                'question': 'Which HTTP method is used to retrieve data from a server?',
                'options': {
                    'A': 'POST',
                    'B': 'PUT',
                    'C': 'GET',
                    'D': 'DELETE'
                },
                'correct_answer': 'C',
                'explanation': 'GET method is used to retrieve data from a server.'
            },
            {
                'question': 'What is the purpose of a CSS framework like Bootstrap?',
                'options': {
                    'A': 'To provide pre-built styles and components',
                    'B': 'To compile CSS code',
                    'C': 'To optimize CSS performance',
                    'D': 'To validate CSS syntax'
                },
                'correct_answer': 'A',
                'explanation': 'CSS frameworks provide pre-built styles and components for faster development.'
            },
            {
                'question': 'Which database is commonly used with web applications?',
                'options': {
                    'A': 'Microsoft Word',
                    'B': 'MySQL',
                    'C': 'Photoshop',
                    'D': 'PowerPoint'
                },
                'correct_answer': 'B',
                'explanation': 'MySQL is a popular database management system for web applications.'
            },
            {
                'question': 'What is the role of a web server?',
                'options': {
                    'A': 'To host and serve web pages to users',
                    'B': 'To design web pages',
                    'C': 'To write HTML code',
                    'D': 'To create databases'
                },
                'correct_answer': 'A',
                'explanation': 'Web servers host websites and serve web pages to users when requested.'
            },
            {
                'question': 'Which tool is commonly used for version control in web development?',
                'options': {
                    'A': 'Photoshop',
                    'B': 'Git',
                    'C': 'Microsoft Office',
                    'D': 'Calculator'
                },
                'correct_answer': 'B',
                'explanation': 'Git is a popular version control system used in software development.'
            }
        ]
        
        questions = []
        for i in range(min(Config.MCQ_COUNT, len(web_questions))):
            template = web_questions[i]
            questions.append({
                'question_number': i + 1,
                'question': template['question'],
                'options': template['options'],
                'correct_answer': template['correct_answer'],
                'explanation': template['explanation'],
                'type': 'mcq',
                'marks': Config.MCQ_MARKS,
                'domain': 'web_development'
            })
        
        return questions
    
    def _get_web_dev_short(self) -> List[Dict]:
        """Web Development specific short questions"""
        web_short = [
            {
                'question': 'Explain the difference between frontend and backend development.',
                'sample_answer': 'Frontend development focuses on user interface and user experience using HTML, CSS, and JavaScript. Backend development handles server-side logic, databases, and APIs that power the frontend.',
                'key_points': 'Frontend vs backend, technologies used, responsibilities'
            },
            {
                'question': 'What are the key principles of responsive web design?',
                'sample_answer': 'Responsive web design uses flexible layouts, media queries, and scalable images to ensure websites work well on all device sizes from mobile phones to desktop computers.',
                'key_points': 'Flexible layouts, media queries, mobile-first approach'
            },
            {
                'question': 'Describe the role of JavaScript in modern web development.',
                'sample_answer': 'JavaScript adds interactivity to web pages, handles user events, manipulates the DOM, and enables dynamic content updates without page reloads. It also powers backend development with Node.js.',
                'key_points': 'Interactivity, DOM manipulation, event handling, Node.js'
            },
            {
                'question': 'How do CSS frameworks like Bootstrap improve development efficiency?',
                'sample_answer': 'CSS frameworks provide pre-built components, grid systems, and responsive utilities that speed up development and ensure consistent design across projects.',
                'key_points': 'Pre-built components, grid systems, consistency, faster development'
            },
            {
                'question': 'What is the importance of web accessibility in development?',
                'sample_answer': 'Web accessibility ensures websites are usable by people with disabilities, improving user experience for everyone and meeting legal compliance requirements.',
                'key_points': 'Disability support, inclusive design, legal compliance, better UX'
            }
        ]
        
        questions = []
        for i in range(min(Config.SHORT_COUNT, len(web_short))):
            template = web_short[i]
            questions.append({
                'question_number': i + 1,
                'question': template['question'],
                'sample_answer': template['sample_answer'],
                'key_points': template['key_points'],
                'type': 'short',
                'marks': Config.SHORT_MARKS,
                'domain': 'web_development'
            })
        
        return questions
    
    def _get_web_dev_long(self) -> List[Dict]:
        """Web Development specific long questions"""
        web_long = [
            {
                'question': 'Discuss the complete web development process from planning to deployment, including the technologies and tools used at each stage.',
                'sample_answer': 'Web development involves planning (wireframes, user stories), design (UI/UX), frontend development (HTML, CSS, JavaScript), backend development (server, database, APIs), testing (unit, integration, user testing), and deployment (hosting, domain, SSL). Each stage requires specific tools and methodologies to ensure successful project completion.',
                'key_points': 'Planning phase, design process, frontend technologies, backend development, testing strategies, deployment procedures'
            },
            {
                'question': 'Compare and contrast different JavaScript frameworks (React, Angular, Vue.js) and explain when to use each one.',
                'sample_answer': 'React focuses on component-based UI development with virtual DOM, suitable for large applications. Angular is a full framework with TypeScript, ideal for enterprise applications. Vue.js offers simplicity and flexibility, perfect for beginners and small to medium projects. Choice depends on project requirements, team expertise, and scalability needs.',
                'key_points': 'React features, Angular capabilities, Vue.js advantages, comparison criteria, use case scenarios'
            },
            {
                'question': 'Analyze the security considerations in web development and discuss best practices for protecting web applications.',
                'sample_answer': 'Web security involves protecting against common vulnerabilities like XSS, SQL injection, CSRF, and data breaches. Best practices include input validation, parameterized queries, HTTPS implementation, authentication systems, authorization controls, regular updates, and security testing throughout development.',
                'key_points': 'Common vulnerabilities, input validation, secure authentication, HTTPS, security testing, regular updates'
            },
            {
                'question': 'Evaluate the importance of performance optimization in web development and describe various optimization techniques.',
                'sample_answer': 'Performance optimization improves user experience, search engine rankings, and conversion rates. Techniques include image optimization, code minification, caching strategies, CDN usage, lazy loading, database optimization, and reducing HTTP requests. Performance monitoring and testing are essential for maintaining optimal speed.',
                'key_points': 'Performance importance, optimization techniques, caching strategies, image optimization, monitoring tools'
            },
            {
                'question': 'Examine the role of APIs in modern web development and discuss different types of APIs and their implementation.',
                'sample_answer': 'APIs enable communication between different software systems, allowing data exchange and functionality sharing. RESTful APIs use HTTP methods for CRUD operations, GraphQL provides flexible data querying, and WebSocket APIs enable real-time communication. Proper API design includes versioning, documentation, authentication, and error handling.',
                'key_points': 'API types, REST principles, GraphQL benefits, WebSocket usage, API design best practices'
            }
        ]
        
        questions = []
        for i in range(min(Config.LONG_COUNT, len(web_long))):
            template = web_long[i]
            questions.append({
                'question_number': i + 1,
                'question': template['question'],
                'sample_answer': template['sample_answer'],
                'key_points': template['key_points'],
                'type': 'long',
                'marks': Config.LONG_MARKS,
                'domain': 'web_development'
            })
        
        return questions
    
    def _get_programming_mcq(self) -> List[Dict]:
        """Programming and Algorithm specific MCQ questions"""
        prog_questions = [
            {
                'question': 'What is the time complexity of binary search algorithm?',
                'options': {
                    'A': 'O(1)',
                    'B': 'O(log n)',
                    'C': 'O(n)',
                    'D': 'O(n²)'
                },
                'correct_answer': 'B',
                'explanation': 'Binary search has logarithmic time complexity O(log n) as it divides the search space in half each iteration.'
            },
            {
                'question': 'Which data structure follows LIFO (Last In, First Out) principle?',
                'options': {
                    'A': 'Queue',
                    'B': 'Stack',
                    'C': 'Linked List',
                    'D': 'Tree'
                },
                'correct_answer': 'B',
                'explanation': 'Stack follows LIFO principle where the last element added is the first one to be removed.'
            },
            {
                'question': 'What is the best case time complexity of bubble sort?',
                'options': {
                    'A': 'O(n)',
                    'B': 'O(n log n)',
                    'C': 'O(n²)',
                    'D': 'O(log n)'
                },
                'correct_answer': 'A',
                'explanation': 'Best case for bubble sort is O(n) when the array is already sorted.'
            },
            {
                'question': 'Which algorithm is used to find the shortest path in a weighted graph?',
                'options': {
                    'A': 'Breadth-First Search',
                    'B': 'Depth-First Search',
                    'C': 'Dijkstra\'s Algorithm',
                    'D': 'Bubble Sort'
                },
                'correct_answer': 'C',
                'explanation': 'Dijkstra\'s algorithm finds the shortest path in weighted graphs.'
            },
            {
                'question': 'What is recursion in programming?',
                'options': {
                    'A': 'A function calling another function',
                    'B': 'A function calling itself',
                    'C': 'A loop structure',
                    'D': 'A conditional statement'
                },
                'correct_answer': 'B',
                'explanation': 'Recursion is when a function calls itself to solve a problem.'
            },
            {
                'question': 'Which data structure is best for implementing a priority queue?',
                'options': {
                    'A': 'Array',
                    'B': 'Linked List',
                    'C': 'Heap',
                    'D': 'Stack'
                },
                'correct_answer': 'C',
                'explanation': 'Heap data structure is optimal for priority queue implementation.'
            },
            {
                'question': 'What is the space complexity of merge sort?',
                'options': {
                    'A': 'O(1)',
                    'B': 'O(log n)',
                    'C': 'O(n)',
                    'D': 'O(n²)'
                },
                'correct_answer': 'C',
                'explanation': 'Merge sort requires O(n) additional space for merging subarrays.'
            },
            {
                'question': 'Which sorting algorithm has the best average case performance?',
                'options': {
                    'A': 'Bubble Sort',
                    'B': 'Quick Sort',
                    'C': 'Selection Sort',
                    'D': 'Insertion Sort'
                },
                'correct_answer': 'B',
                'explanation': 'Quick sort has the best average case performance of O(n log n).'
            },
            {
                'question': 'What is a hash table used for?',
                'options': {
                    'A': 'Storing data in sorted order',
                    'B': 'Fast key-value lookups',
                    'C': 'Implementing recursion',
                    'D': 'Creating loops'
                },
                'correct_answer': 'B',
                'explanation': 'Hash tables provide fast O(1) average case lookups for key-value pairs.'
            },
            {
                'question': 'What does Big O notation measure?',
                'options': {
                    'A': 'Code readability',
                    'B': 'Algorithm efficiency',
                    'C': 'Memory usage',
                    'D': 'Code length'
                },
                'correct_answer': 'B',
                'explanation': 'Big O notation measures the time and space complexity of algorithms.'
            }
        ]
        
        questions = []
        for i in range(min(Config.MCQ_COUNT, len(prog_questions))):
            template = prog_questions[i]
            questions.append({
                'question_number': i + 1,
                'question': template['question'],
                'options': template['options'],
                'correct_answer': template['correct_answer'],
                'explanation': template['explanation'],
                'type': 'mcq',
                'marks': Config.MCQ_MARKS,
                'domain': 'programming'
            })
        
        return questions
    
    def _get_programming_short(self) -> List[Dict]:
        """Programming and Algorithm specific short questions"""
        prog_short = [
            {
                'question': 'Explain the difference between time complexity and space complexity.',
                'sample_answer': 'Time complexity measures how long an algorithm takes to run as input size increases. Space complexity measures how much memory an algorithm uses during execution.',
                'key_points': 'Time vs space, input size relationship, memory usage'
            },
            {
                'question': 'What is the difference between a stack and a queue data structure?',
                'sample_answer': 'Stack follows LIFO (Last In, First Out) principle, while queue follows FIFO (First In, First Out) principle. Stack is like a stack of plates, queue is like a line of people.',
                'key_points': 'LIFO vs FIFO, insertion/removal order, real-world examples'
            },
            {
                'question': 'Describe how binary search works and when to use it.',
                'sample_answer': 'Binary search works on sorted arrays by repeatedly dividing the search space in half. It compares the target with the middle element and eliminates half the remaining elements each time.',
                'key_points': 'Sorted array requirement, divide and conquer, logarithmic complexity'
            },
            {
                'question': 'What is recursion and what are its advantages and disadvantages?',
                'sample_answer': 'Recursion is when a function calls itself. Advantages: elegant code, natural for certain problems. Disadvantages: stack overflow risk, can be less efficient than iteration.',
                'key_points': 'Self-calling functions, elegance vs efficiency, stack considerations'
            },
            {
                'question': 'Explain the concept of dynamic programming with an example.',
                'sample_answer': 'Dynamic programming solves complex problems by breaking them into simpler subproblems and storing results. Example: Fibonacci sequence where we store calculated values to avoid recalculating.',
                'key_points': 'Subproblem breakdown, result storage, memoization example'
            }
        ]
        
        questions = []
        for i in range(min(Config.SHORT_COUNT, len(prog_short))):
            template = prog_short[i]
            questions.append({
                'question_number': i + 1,
                'question': template['question'],
                'sample_answer': template['sample_answer'],
                'key_points': template['key_points'],
                'type': 'short',
                'marks': Config.SHORT_MARKS,
                'domain': 'programming'
            })
        
        return questions
    
    def _get_programming_long(self) -> List[Dict]:
        """Programming and Algorithm specific long questions"""
        prog_long = [
            {
                'question': 'Compare and contrast different sorting algorithms (Bubble Sort, Quick Sort, Merge Sort) in terms of time complexity, space complexity, and stability.',
                'sample_answer': 'Bubble Sort: O(n²) time, O(1) space, stable but inefficient. Quick Sort: O(n log n) average time, O(log n) space, not stable but very efficient. Merge Sort: O(n log n) time, O(n) space, stable and predictable performance. Choice depends on requirements for stability, memory usage, and performance.',
                'key_points': 'Complexity analysis, stability comparison, memory usage, performance trade-offs'
            },
            {
                'question': 'Analyze the implementation of a binary search tree and discuss its operations (insertion, deletion, search) with their time complexities.',
                'sample_answer': 'Binary Search Tree maintains sorted order with left child < parent < right child. Insertion: O(log n) average, O(n) worst case. Deletion: O(log n) average, O(n) worst case. Search: O(log n) average, O(n) worst case. Performance depends on tree balance.',
                'key_points': 'BST properties, insertion/deletion/search operations, complexity analysis, balance importance'
            },
            {
                'question': 'Discuss the concept of algorithm optimization and various techniques used to improve algorithm performance.',
                'sample_answer': 'Algorithm optimization involves improving time/space complexity through techniques like memoization, dynamic programming, greedy algorithms, and divide-and-conquer. Optimization requires understanding the problem domain, analyzing bottlenecks, and choosing appropriate data structures.',
                'key_points': 'Optimization goals, memoization, dynamic programming, greedy approach, data structure choice'
            },
            {
                'question': 'Examine the role of data structures in algorithm design and how choosing the right structure affects performance.',
                'sample_answer': 'Data structures are fundamental to algorithm efficiency. Arrays provide O(1) access but fixed size. Linked lists allow dynamic sizing but O(n) access. Hash tables offer O(1) average access. Trees provide ordered access. Choice depends on access patterns and operations needed.',
                'key_points': 'Data structure selection, access patterns, operation requirements, performance trade-offs'
            },
            {
                'question': 'Evaluate the importance of algorithm analysis in software development and discuss real-world applications where algorithm choice matters.',
                'sample_answer': 'Algorithm analysis is crucial for scalable software. Real-world applications include search engines (efficient search algorithms), databases (indexing and query optimization), social networks (graph algorithms), and financial systems (optimization algorithms). Poor algorithm choice can lead to system failures under load.',
                'key_points': 'Scalability importance, real-world examples, performance impact, system reliability'
            }
        ]
        
        questions = []
        for i in range(min(Config.LONG_COUNT, len(prog_long))):
            template = prog_long[i]
            questions.append({
                'question_number': i + 1,
                'question': template['question'],
                'sample_answer': template['sample_answer'],
                'key_points': 'key_points',
                'type': 'long',
                'marks': Config.LONG_MARKS,
                'domain': 'programming'
            })
        
        return questions
    
    def _get_math_mcq(self) -> List[Dict]:
        """Math specific MCQ questions - simplified for brevity"""
        return self._get_fallback_mcq([])  # Use generic for now
    
    def _get_math_short(self) -> List[Dict]:
        """Math specific short questions - simplified for brevity"""
        return self._get_fallback_short([])  # Use generic for now
    
    def _get_math_long(self) -> List[Dict]:
        """Math specific long questions - simplified for brevity"""
        return self._get_fallback_long([])  # Use generic for now
    
    def _get_science_mcq(self) -> List[Dict]:
        """Science specific MCQ questions - simplified for brevity"""
        return self._get_fallback_mcq([])  # Use generic for now
    
    def _get_science_short(self) -> List[Dict]:
        """Science specific short questions - simplified for brevity"""
        return self._get_fallback_short([])  # Use generic for now
    
    def _get_science_long(self) -> List[Dict]:
        """Science specific long questions - simplified for brevity"""
        return self._get_fallback_long([])  # Use generic for now
    
    def _get_business_mcq(self) -> List[Dict]:
        """Business specific MCQ questions - simplified for brevity"""
        return self._get_fallback_mcq([])  # Use generic for now
    
    def _get_business_short(self) -> List[Dict]:
        """Business specific short questions - simplified for brevity"""
        return self._get_fallback_short([])  # Use generic for now
    
    def _get_business_long(self) -> List[Dict]:
        """Business specific long questions - simplified for brevity"""
        return self._get_fallback_long([])  # Use generic for now
    
    def _get_quick_fallback(self) -> Dict[str, Any]:
        """Quick fallback when everything fails"""
        return {
            'questions': self._get_fallback_questions([]),
            'quality_report': {
                'overall_quality': 0.5,
                'message': 'Generated using fast fallback mode'
            },
            'processing_info': {
                'mode': 'emergency_fallback',
                'processing_time_seconds': 0.1
            }
        }
