import spacy
import logging
import re
from typing import List, Dict, Any
from collections import Counter

logger = logging.getLogger(__name__)

class QuestionQualityValidator:
    """Comprehensive question quality validation and post-processing pipeline"""
    
    def __init__(self):
        """Initialize the question quality validator"""
        try:
            self.nlp = spacy.load("en_core_web_sm")
            self.min_question_length = 10
            self.max_question_length = 200
            logger.info("Question quality validator initialized successfully")
        except OSError:
            logger.error("SpaCy model 'en_core_web_sm' not found")
            self.nlp = None
    
    def validate_and_clean_questions(self, questions: Dict) -> Dict:
        """
        Comprehensive validation and cleaning pipeline
        """
        cleaned_questions = {'mcq': [], 'short': [], 'long': []}
        
        try:
            for q_type in questions:
                logger.info(f"Validating {len(questions[q_type])} {q_type} questions")
                
                for question in questions[q_type]:
                    if self._is_valid_question(question, q_type):
                        cleaned_question = self._clean_question(question)
                        if cleaned_question:
                            cleaned_questions[q_type].append(cleaned_question)
                    else:
                        logger.debug(f"Rejected {q_type} question: {question.get('question', 'N/A')[:50]}...")
            
            # Remove duplicates
            cleaned_questions = self._remove_duplicates(cleaned_questions)
            
            # Ensure minimum count with quality fallbacks
            cleaned_questions = self._ensure_minimum_count(cleaned_questions)
            
            # Final quality scoring
            self._score_questions(cleaned_questions)
            
            logger.info(f"Validation complete: MCQ={len(cleaned_questions['mcq'])}, Short={len(cleaned_questions['short'])}, Long={len(cleaned_questions['long'])}")
            return cleaned_questions
            
        except Exception as e:
            logger.error(f"Error in validation pipeline: {str(e)}")
            return self._get_fallback_questions()
    
    def _is_valid_question(self, question: Dict, question_type: str) -> bool:
        """
        Validate individual question quality
        """
        q_text = question.get('question', '')
        
        # Basic length check
        if len(q_text) < self.min_question_length or len(q_text) > self.max_question_length:
            return False
        
        # Check for placeholders and generic content
        if self._contains_placeholders(q_text):
            return False
        
        # Check for proper question format
        if not q_text.strip().endswith('?'):
            return False
        
        # Check for meaningless questions
        if self._is_meaningless_question(q_text):
            return False
        
        # Type-specific validation
        if question_type == 'mcq':
            return self._validate_mcq(question)
        elif question_type in ['short', 'long']:
            return self._validate_open_question(question)
        
        return True
    
    def _contains_placeholders(self, text: str) -> bool:
        """
        Check if text contains placeholder content
        """
        placeholder_patterns = [
            r'\b(this|that|these|those)\b(?!\s+\w+)',  # Standalone this/that/these/those
            r'\boption [a-d]\b',
            r'\bchoice \d+\b',
            r'\brelated to \w+\b',
            r'\bassociated with\b',
            r'\bconnected to\b',
            r'\bfeature of \w+\b',
            r'\baspect of \w+\b',
            r'\btype of \w+$',
            r'\bsample (answer|response)\b',
            r'\bexample (answer|response)\b',
            r'\bplaceholder\b',
            r'\bnot provided\b',
            r'\bto be filled\b',
            r'\binsert here\b'
        ]
        
        text_lower = text.lower()
        return any(re.search(pattern, text_lower) for pattern in placeholder_patterns)
    
    def _is_meaningless_question(self, question: str) -> bool:
        """
        Check if question is too generic or meaningless
        """
        meaningless_patterns = [
            r'^what is the .* of .*\?$',  # Very generic "what is the X of Y"
            r'^which .* is .*\?$',       # Very generic "which X is Y"
            r'^what .* the .*\?$',       # Very generic patterns
        ]
        
        question_lower = question.lower().strip()
        
        # Check for overly generic patterns
        for pattern in meaningless_patterns:
            if re.match(pattern, question_lower):
                return True
        
        # Check for questions with no real content
        content_words = [word for word in question_lower.split() 
                        if word not in ['what', 'is', 'the', 'which', 'how', 'why', 'when', 'where', 'a', 'an']]
        
        if len(content_words) < 3:
            return True
        
        return False
    
    def _validate_mcq(self, question: Dict) -> bool:
        """
        Validate MCQ-specific requirements
        """
        options = question.get('options', {})
        correct_answer = question.get('correct_answer', '')
        
        # Must have exactly 4 options
        if len(options) != 4:
            return False
        
        # Must have valid correct answer
        if correct_answer not in options:
            return False
        
        # Options should not be too similar
        option_texts = list(options.values())
        for i, opt1 in enumerate(option_texts):
            for j, opt2 in enumerate(option_texts[i+1:], i+1):
                if self._text_similarity(opt1, opt2) > 0.8:
                    return False
        
        # Check for placeholder options
        for option in option_texts:
            if self._is_placeholder_option(option):
                return False
        
        # Check that options are sufficiently different from each other
        if not self._options_are_diverse(option_texts):
            return False
        
        return True
    
    def _is_placeholder_option(self, option: str) -> bool:
        """
        Check if option is a placeholder
        """
        placeholder_patterns = [
            r'option [a-d]',
            r'choice \d+',
            r'related to \w+',
            r'associated with',
            r'connected to',
            r'feature of \w+',
            r'aspect of \w+',
            r'type of \w+$',
            r'^(alternative|different) (option|choice|answer)$'
        ]
        
        option_lower = option.lower()
        return any(re.search(pattern, option_lower) for pattern in placeholder_patterns)
    
    def _options_are_diverse(self, options: List[str]) -> bool:
        """
        Check if MCQ options are sufficiently diverse
        """
        # Check length diversity
        lengths = [len(opt.split()) for opt in options]
        if max(lengths) - min(lengths) < 2:  # Too similar in length
            return False
        
        # Check content diversity
        all_words = []
        for option in options:
            words = [word.lower() for word in option.split() 
                    if word.lower() not in ['the', 'a', 'an', 'and', 'or', 'but']]
            all_words.extend(words)
        
        word_counts = Counter(all_words)
        # If any word appears in all options, they're not diverse
        for word, count in word_counts.items():
            if count >= len(options):
                return False
        
        return True
    
    def _validate_open_question(self, question: Dict) -> bool:
        """
        Validate short/long answer questions
        """
        sample_answer = question.get('sample_answer', '')
        key_points = question.get('key_points', '')
        
        # Must have sample answer
        if not sample_answer or len(sample_answer) < 20:
            return False
        
        # Sample answer should not contain placeholders
        if self._contains_placeholders(sample_answer):
            return False
        
        # Key points should be provided
        if not key_points or len(key_points) < 10:
            return False
        
        return True
    
    def _clean_question(self, question: Dict) -> Dict:
        """
        Clean and improve question formatting
        """
        cleaned = question.copy()
        
        try:
            # Clean question text
            q_text = cleaned.get('question', '')
            q_text = self._clean_text(q_text)
            
            # Ensure proper capitalization
            q_text = q_text[0].upper() + q_text[1:] if q_text else ''
            
            # Ensure question ends with ?
            if not q_text.endswith('?'):
                q_text += '?'
            
            cleaned['question'] = q_text
            
            # Clean options for MCQ
            if 'options' in cleaned:
                for key, option in cleaned['options'].items():
                    cleaned['options'][key] = self._clean_text(option)
            
            # Clean other text fields
            for field in ['sample_answer', 'explanation', 'key_points']:
                if field in cleaned:
                    cleaned[field] = self._clean_text(cleaned[field])
            
            return cleaned
            
        except Exception as e:
            logger.error(f"Error cleaning question: {str(e)}")
            return question
    
    def _clean_text(self, text: str) -> str:
        """
        Clean text content
        """
        if not text:
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Remove HTML tags if any
        text = re.sub(r'<[^>]+>', '', text)
        
        # Fix common formatting issues
        text = re.sub(r'\s+([.!?])', r'\1', text)  # Remove space before punctuation
        text = re.sub(r'([.!?])\s*([A-Z])', r'\1 \2', text)  # Ensure space after punctuation
        
        # Remove excessive punctuation
        text = re.sub(r'[.]{2,}', '...', text)
        text = re.sub(r'[!]{2,}', '!', text)
        text = re.sub(r'[?]{2,}', '?', text)
        
        return text
    
    def _text_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate similarity between two texts
        """
        if not self.nlp:
            # Simple word overlap similarity
            words1 = set(text1.lower().split())
            words2 = set(text2.lower().split())
            intersection = words1.intersection(words2)
            union = words1.union(words2)
            return len(intersection) / len(union) if union else 0.0
        
        try:
            doc1 = self.nlp(text1)
            doc2 = self.nlp(text2)
            return doc1.similarity(doc2)
        except:
            return 0.0
    
    def _remove_duplicates(self, questions: Dict) -> Dict:
        """
        Remove duplicate questions with better detection
        """
        cleaned = {'mcq': [], 'short': [], 'long': []}
        
        for q_type in questions:
            seen_questions = set()
            seen_patterns = set()
            
            for question in questions[q_type]:
                q_text = question.get('question', '').lower().strip()
                
                # Normalize question text for comparison
                normalized = re.sub(r'[^\w\s]', '', q_text)
                
                # Check for common generic patterns
                generic_pattern = self._extract_question_pattern(q_text)
                
                # Skip if exact duplicate or same generic pattern
                if (normalized not in seen_questions and 
                    generic_pattern not in seen_patterns and
                    not self._is_too_generic(q_text)):
                    
                    seen_questions.add(normalized)
                    seen_patterns.add(generic_pattern)
                    cleaned[q_type].append(question)
        
        return cleaned
    
    def _extract_question_pattern(self, question: str) -> str:
        """Extract the pattern of a question to detect duplicates"""
        # Replace specific terms with placeholders to find patterns
        pattern = question.lower()
        
        # Replace common variable parts
        pattern = re.sub(r'\b(what|which|how|why|when|where)\b', 'WH', pattern)
        pattern = re.sub(r'\b(concept|principle|framework|method|approach)\b', 'CONCEPT', pattern)
        pattern = re.sub(r'\b(represents|discusses|analyzes|explains)\b', 'VERB', pattern)
        pattern = re.sub(r'\b(fundamental|main|key|primary|important)\b', 'ADJ', pattern)
        
        return pattern
    
    def _is_too_generic(self, question: str) -> bool:
        """Check if question is too generic to be useful"""
        generic_phrases = [
            'which concept represents',
            'what is the main',
            'explain the key principles',
            'analyze the comprehensive framework',
            'discuss the significance',
            'fundamental principle in the subject area',
            'underlying the main concepts discussed'
        ]
        
        q_lower = question.lower()
        return any(phrase in q_lower for phrase in generic_phrases)
    
    def _ensure_minimum_count(self, questions: Dict) -> Dict:
        """
        Ensure minimum question count per type with quality fallbacks
        """
        min_counts = {'mcq': 5, 'short': 3, 'long': 2}
        
        for q_type, min_count in min_counts.items():
            current_count = len(questions[q_type])
            if current_count < min_count:
                # Generate additional high-quality fallback questions
                additional_questions = self._generate_quality_fallback_questions(
                    q_type, min_count - current_count
                )
                questions[q_type].extend(additional_questions)
        
        return questions
    
    def _generate_quality_fallback_questions(self, question_type: str, count: int) -> List[Dict]:
        """
        Generate diverse, high-quality fallback questions
        """
        fallbacks = []
        
        if question_type == 'mcq':
            mcq_templates = [
                {
                    'question': 'What is a characteristic feature of the system described?',
                    'options': {
                        'A': 'Systematic organization of components',
                        'B': 'Random arrangement of elements', 
                        'C': 'Undefined structural patterns',
                        'D': 'Inconsistent operational methods'
                    },
                    'correct_answer': 'A'
                },
                {
                    'question': 'Which approach is commonly used in the implementation process?',
                    'options': {
                        'A': 'Sequential development methodology',
                        'B': 'Arbitrary design choices',
                        'C': 'Unstructured implementation',
                        'D': 'Random selection criteria'
                    },
                    'correct_answer': 'A'
                },
                {
                    'question': 'What determines the effectiveness of the described method?',
                    'options': {
                        'A': 'Proper adherence to established principles',
                        'B': 'Ignoring standard procedures',
                        'C': 'Using incompatible technologies',
                        'D': 'Avoiding documentation requirements'
                    },
                    'correct_answer': 'A'
                },
                {
                    'question': 'Which factor contributes to successful outcomes?',
                    'options': {
                        'A': 'Careful planning and execution',
                        'B': 'Spontaneous decision making',
                        'C': 'Neglecting quality standards',
                        'D': 'Avoiding systematic approaches'
                    },
                    'correct_answer': 'A'
                },
                {
                    'question': 'What is essential for maintaining system integrity?',
                    'options': {
                        'A': 'Regular monitoring and evaluation',
                        'B': 'Ignoring performance metrics',
                        'C': 'Avoiding feedback mechanisms',
                        'D': 'Disregarding maintenance schedules'
                    },
                    'correct_answer': 'A'
                }
            ]
            
            for i in range(min(count, len(mcq_templates))):
                template = mcq_templates[i]
                fallbacks.append({
                    'question': template['question'],
                    'options': template['options'],
                    'correct_answer': template['correct_answer'],
                    'explanation': f"Option {template['correct_answer']} represents the correct approach based on standard practices.",
                    'marks': 2,
                    'fallback': True,
                    'quality_score': 0.5
                })
        
        elif question_type == 'short':
            short_templates = [
                'Describe the main components of the system and their functions.',
                'Explain how the different elements work together in the process.',
                'What are the key requirements for successful implementation?',
                'Discuss the advantages of using this particular approach.',
                'How can potential challenges be addressed effectively?'
            ]
            
            for i in range(min(count, len(short_templates))):
                fallbacks.append({
                    'question': short_templates[i],
                    'sample_answer': 'The answer should address the specific aspects mentioned in the question, providing clear explanations with relevant details from the content.',
                    'key_points': 'Main concepts, relationships, practical applications, benefits or challenges.',
                    'marks': 4,
                    'fallback': True,
                    'quality_score': 0.5
                })
        
        elif question_type == 'long':
            long_templates = [
                'Provide a detailed analysis of the system architecture and its components.',
                'Discuss the implementation process, including planning, execution, and evaluation phases.',
                'Examine the benefits and limitations of the described approach with examples.',
                'Analyze the role of different stakeholders in the success of the initiative.',
                'Evaluate the long-term implications and future development possibilities.'
            ]
            
            for i in range(min(count, len(long_templates))):
                fallbacks.append({
                    'question': long_templates[i],
                    'sample_answer': 'A comprehensive response should include detailed explanations, specific examples, analysis of different aspects, and conclusions based on the available information.',
                    'key_points': 'Detailed explanation, examples, analysis, advantages/disadvantages, conclusions, future implications.',
                    'marks': 12,
                    'fallback': True,
                    'quality_score': 0.5
                })
        
        return fallbacks
    
    def _score_questions(self, questions: Dict) -> None:
        """
        Assign quality scores to all questions
        """
        for q_type in questions:
            for question in questions[q_type]:
                if 'quality_score' not in question:
                    question['quality_score'] = self._calculate_question_quality_score(question, q_type)
    
    def _calculate_question_quality_score(self, question: Dict, q_type: str) -> float:
        """
        Calculate quality score for question ranking
        """
        score = 0.0
        
        # Base score for non-fallback questions
        if not question.get('fallback', False):
            score += 0.5
        
        # Question length appropriateness
        q_text = question.get('question', '')
        if 20 <= len(q_text) <= 150:
            score += 0.2
        
        # Specificity (avoid generic terms)
        generic_terms = ['important', 'main', 'key', 'primary', 'basic', 'general']
        generic_count = sum(1 for term in generic_terms if term in q_text.lower())
        score -= generic_count * 0.05
        
        # Presence of specific domain terms
        if self._contains_domain_terms(q_text):
            score += 0.15
        
        # MCQ-specific scoring
        if q_type == 'mcq':
            options = question.get('options', {})
            if len(options) == 4:
                score += 0.1
                
                # Check option diversity
                option_texts = list(options.values())
                if self._options_are_diverse(option_texts):
                    score += 0.1
        
        # Explanation quality
        explanation = question.get('explanation', '')
        if explanation and len(explanation) > 20 and not self._contains_placeholders(explanation):
            score += 0.1
        
        return min(score, 1.0)
    
    def _contains_domain_terms(self, text: str) -> bool:
        """
        Check if text contains domain-specific terms
        """
        # Look for technical terms, proper nouns, or specific concepts
        domain_indicators = [
            r'\b[A-Z][a-z]+(?:[A-Z][a-z]+)+\b',  # CamelCase terms
            r'\b[A-Z]{2,}\b',                    # Acronyms
            r'\b\w+(?:tion|sion|ment|ness|ity)\b'  # Technical suffixes
        ]
        
        for pattern in domain_indicators:
            if re.search(pattern, text):
                return True
        
        return False
    
    def _get_fallback_questions(self) -> Dict:
        """
        Return basic fallback questions when validation completely fails
        """
        return {
            'mcq': self._generate_quality_fallback_questions('mcq', 5),
            'short': self._generate_quality_fallback_questions('short', 3),
            'long': self._generate_quality_fallback_questions('long', 2)
        }
    
    def generate_quality_report(self, questions: Dict) -> Dict[str, Any]:
        """
        Generate a comprehensive quality report for the questions
        """
        report = {
            'overall_quality': 0.0,
            'type_scores': {},
            'total_questions': 0,
            'fallback_count': 0,
            'issues_found': [],
            'recommendations': []
        }
        
        total_score = 0.0
        total_questions = 0
        fallback_count = 0
        
        for q_type, question_list in questions.items():
            type_scores = []
            type_fallbacks = 0
            
            for question in question_list:
                score = question.get('quality_score', 0.0)
                type_scores.append(score)
                total_score += score
                total_questions += 1
                
                if question.get('fallback', False):
                    type_fallbacks += 1
                    fallback_count += 1
            
            if type_scores:
                avg_score = sum(type_scores) / len(type_scores)
                report['type_scores'][q_type] = {
                    'average_score': avg_score,
                    'question_count': len(type_scores),
                    'fallback_count': type_fallbacks,
                    'quality_level': self._get_quality_level(avg_score)
                }
        
        report['overall_quality'] = total_score / total_questions if total_questions > 0 else 0.0
        report['total_questions'] = total_questions
        report['fallback_count'] = fallback_count
        
        # Generate recommendations
        if report['overall_quality'] < 0.5:
            report['recommendations'].append("Consider improving source text quality or providing more specific content")
        if fallback_count > total_questions * 0.3:
            report['recommendations'].append("High number of fallback questions suggests need for better content processing")
        if report['overall_quality'] < 0.3:
            report['recommendations'].append("Recommend manual review and editing of generated questions")
        
        return report
    
    def _get_quality_level(self, score: float) -> str:
        """Get quality level description from score"""
        if score >= 0.8:
            return "Excellent"
        elif score >= 0.6:
            return "Good"
        elif score >= 0.4:
            return "Fair"
        elif score >= 0.2:
            return "Poor"
        else:
            return "Very Poor"
