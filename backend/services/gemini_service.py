import google.generativeai as genai
import logging
from typing import Optional, Dict, Any
from config import Config

logger = logging.getLogger(__name__)

class GeminiService:
    """Service for interacting with Google Gemini API"""
    
    def __init__(self):
        """Initialize the Gemini service"""
        self.api_key = Config.GEMINI_API_KEY
        if not self.api_key:
            logger.warning("Gemini API key not found. Please set GEMINI_API_KEY environment variable.")
            return
            
        # Configure the API
        genai.configure(api_key=self.api_key)
        
        # Initialize the model
        try:
            self.model = genai.GenerativeModel(Config.GEMINI_MODEL)
        except Exception as e:
            logger.error(f"Error initializing Gemini model: {str(e)}")
            self.model = None
    
    def expand_text(self, input_text: str) -> str:
        """
        Expand and enhance the input text using Gemini API
        
        Args:
            input_text: Original text to expand
            
        Returns:
            Expanded and enhanced text
        """
        if not self.model:
            logger.warning("Gemini model not available, returning original text")
            return input_text
        
        try:
            prompt = self._create_expansion_prompt(input_text)
            
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=Config.MAX_TOKENS,
                    temperature=Config.TEMPERATURE,
                )
            )
            
            if response.text:
                expanded_text = response.text.strip()
                logger.info(f"Text expanded from {len(input_text)} to {len(expanded_text)} characters")
                return expanded_text
            else:
                logger.warning("Empty response from Gemini, returning original text")
                return input_text
                
        except Exception as e:
            logger.error(f"Error expanding text with Gemini: {str(e)}")
            return input_text
    
    def generate_questions_with_gemini(self, text: str, question_type: str, count: int) -> list:
        """
        Generate questions using Gemini API
        
        Args:
            text: Source text for question generation
            question_type: Type of questions (mcq, short, long)
            count: Number of questions to generate
            
        Returns:
            List of generated questions
        """
        if not self.model:
            logger.warning("Gemini model not available")
            return []
        
        try:
            prompt = self._create_question_prompt(text, question_type, count)
            
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=Config.MAX_TOKENS,
                    temperature=Config.TEMPERATURE,
                )
            )
            
            if response.text:
                return self._parse_questions_response(response.text, question_type)
            else:
                logger.warning("Empty response from Gemini for question generation")
                return []
                
        except Exception as e:
            logger.error(f"Error generating questions with Gemini: {str(e)}")
            return []
    
    def _create_expansion_prompt(self, input_text: str) -> str:
        """Create a prompt for text expansion"""
        return f"""
You are an educational content expert. Your task is to expand and enhance the following text to create comprehensive study material. 

Instructions:
1. Expand on key concepts, definitions, and important points
2. Add relevant examples and explanations
3. Include important terminology and technical details
4. Maintain accuracy and educational value
5. Keep the expanded content well-structured and coherent
6. Focus on creating content suitable for exam preparation

Original Text:
{input_text}

Expanded Educational Content:
"""
    
    def _create_question_prompt(self, text: str, question_type: str, count: int) -> str:
        """Create enhanced prompts for high-quality question generation"""
        
        if question_type == "mcq":
            return f"""
You are an expert educator creating exam questions. Follow these STRICT rules:

RULES:
1. ONLY use concepts directly mentioned in the provided text
2. NO placeholders like "This", "That", "A String", "Option A related to..."
3. NO made-up facts or external knowledge
4. Each question must test understanding of specific concepts from the text
5. Options must be realistic and plausible within the domain
6. Avoid using proper names unless they are central to the concept
7. Each option should be a complete, meaningful statement
8. NO generic phrases like "related to", "associated with", "connected to"

TEXT TO ANALYZE:
{text[:2000]}

GENERATE {count} multiple choice questions following this EXACT format:

Question: [Specific question about a concept from the text]
A) [Realistic, specific option based on text content]
B) [Realistic, specific option based on text content] 
C) [Realistic, specific option based on text content]
D) [Realistic, specific option based on text content]
Correct Answer: [A/B/C/D]
Explanation: [Why this answer is correct based on the text]
Concept Tested: [Specific concept from the provided text]

EXAMPLE (follow this style):
Question: What algorithm is used for finding the shortest path in a weighted graph?
A) Breadth-First Search
B) Dijkstra's Algorithm
C) Linear Search
D) Bubble Sort
Correct Answer: B
Explanation: Dijkstra's Algorithm is specifically designed for finding shortest paths in weighted graphs.
Concept Tested: Graph algorithms

Now generate questions based ONLY on the provided text:
"""
        
        elif question_type == "short":
            return f"""
Create {count} short answer questions that test understanding of concepts from this text.

STRICT REQUIREMENTS:
- Questions must be answerable from the provided text only
- No generic questions or placeholders
- Test conceptual understanding, not memorization
- Answer should be 2-4 sentences explaining the concept
- NO questions starting with "What is the importance of..." unless specific importance is mentioned

TEXT: {text[:2000]}

Format each question as:
Question: [Specific conceptual question based on text]
Expected Answer: [2-4 sentence explanation based on text]
Key Points: [Main points student should cover]
Concept Focus: [Specific concept being tested]

EXAMPLE:
Question: How does the quicksort algorithm divide the array during the partitioning process?
Expected Answer: Quicksort selects a pivot element and rearranges the array so that elements smaller than the pivot come before it, and elements greater come after it. This partitioning creates two subarrays that can be sorted independently.
Key Points: Pivot selection, element comparison, array rearrangement, subarray creation
Concept Focus: Quicksort partitioning mechanism

Generate questions now:
"""
        
        elif question_type == "long":
            return f"""
Generate {count} long answer questions based on the following text. Each question should:
1. Test deep understanding and analysis of concepts from the text
2. Require detailed explanations (6-10 sentences)
3. Be based on substantial content from the provided text
4. Allow for comprehensive discussion of specific topics mentioned

STRICT REQUIREMENTS:
- Questions must relate to substantial topics covered in the text
- NO generic questions like "Discuss the importance of..."
- Focus on specific concepts, processes, or theories mentioned
- Encourage analysis and explanation of how things work

TEXT: {text[:2000]}

Format each question as:
Question: [Specific analytical question about content from text]
Sample Answer: [Detailed answer with multiple paragraphs based on text]
Key Points: [Main areas from text that should be addressed]
Concept Focus: [Major concept/topic from text being tested]

EXAMPLE:
Question: Analyze the different phases of the software development lifecycle and explain how each phase contributes to successful project completion.
Sample Answer: [Detailed explanation of SDLC phases based on text content]
Key Points: Planning phase, design phase, implementation, testing, deployment, maintenance
Concept Focus: Software Development Lifecycle

Generate questions now:
"""
    
    def _parse_questions_response(self, response_text: str, question_type: str) -> list:
        """
        Parse the Gemini response into structured question format
        
        Args:
            response_text: Raw response from Gemini
            question_type: Type of questions (mcq, short, long)
            
        Returns:
            List of structured questions
        """
        questions = []
        
        try:
            # Split response into individual questions
            question_blocks = response_text.split('---')
            
            for block in question_blocks:
                block = block.strip()
                if not block:
                    continue
                
                if question_type == "mcq":
                    question = self._parse_mcq_block(block)
                elif question_type == "short":
                    question = self._parse_short_block(block)
                elif question_type == "long":
                    question = self._parse_long_block(block)
                else:
                    continue
                
                if question:
                    questions.append(question)
        
        except Exception as e:
            logger.error(f"Error parsing questions response: {str(e)}")
        
        return questions
    
    def _parse_mcq_block(self, block: str) -> Optional[Dict[str, Any]]:
        """Parse a single MCQ question block"""
        try:
            lines = [line.strip() for line in block.split('\n') if line.strip()]
            
            question_text = ""
            options = {}
            correct_answer = ""
            explanation = ""
            
            for line in lines:
                if line.startswith('Question:'):
                    question_text = line.replace('Question:', '').strip()
                elif line.startswith(('A)', 'B)', 'C)', 'D)')):
                    option_key = line[0]
                    option_text = line[3:].strip()
                    options[option_key] = option_text
                elif line.startswith('Correct Answer:'):
                    correct_answer = line.replace('Correct Answer:', '').strip()
                elif line.startswith('Explanation:'):
                    explanation = line.replace('Explanation:', '').strip()
            
            if question_text and len(options) == 4 and correct_answer:
                return {
                    'question': question_text,
                    'options': options,
                    'correct_answer': correct_answer,
                    'explanation': explanation,
                    'marks': Config.MCQ_MARKS
                }
        
        except Exception as e:
            logger.error(f"Error parsing MCQ block: {str(e)}")
        
        return None
    
    def _parse_short_block(self, block: str) -> Optional[Dict[str, Any]]:
        """Parse a single short answer question block"""
        try:
            lines = [line.strip() for line in block.split('\n') if line.strip()]
            
            question_text = ""
            sample_answer = ""
            key_points = ""
            
            for line in lines:
                if line.startswith('Question:'):
                    question_text = line.replace('Question:', '').strip()
                elif line.startswith('Sample Answer:'):
                    sample_answer = line.replace('Sample Answer:', '').strip()
                elif line.startswith('Key Points:'):
                    key_points = line.replace('Key Points:', '').strip()
            
            if question_text:
                return {
                    'question': question_text,
                    'sample_answer': sample_answer,
                    'key_points': key_points,
                    'marks': Config.SHORT_MARKS
                }
        
        except Exception as e:
            logger.error(f"Error parsing short answer block: {str(e)}")
        
        return None
    
    def _parse_long_block(self, block: str) -> Optional[Dict[str, Any]]:
        """Parse a single long answer question block"""
        try:
            lines = [line.strip() for line in block.split('\n') if line.strip()]
            
            question_text = ""
            sample_answer = ""
            key_points = ""
            
            for line in lines:
                if line.startswith('Question:'):
                    question_text = line.replace('Question:', '').strip()
                elif line.startswith('Sample Answer:'):
                    sample_answer = line.replace('Sample Answer:', '').strip()
                elif line.startswith('Key Points:'):
                    key_points = line.replace('Key Points:', '').strip()
            
            if question_text:
                return {
                    'question': question_text,
                    'sample_answer': sample_answer,
                    'key_points': key_points,
                    'marks': Config.LONG_MARKS
                }
        
        except Exception as e:
            logger.error(f"Error parsing long answer block: {str(e)}")
        
        return None
