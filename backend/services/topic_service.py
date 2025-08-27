import logging
from typing import Dict, List, Any
from services.gemini_service import GeminiService

logger = logging.getLogger(__name__)

class TopicService:
    """Service for topic-based question generation"""
    
    def __init__(self):
        """Initialize the topic service"""
        self.gemini_service = GeminiService()
        self.topics_database = self._load_topics_database()
    
    def _load_topics_database(self) -> Dict[str, Dict[str, Any]]:
        """Load predefined topics with their content"""
        return {
            "computer_science": {
                "name": "Computer Science",
                "subtopics": [
                    "Programming Fundamentals",
                    "Data Structures",
                    "Algorithms",
                    "Database Management",
                    "Computer Networks",
                    "Operating Systems",
                    "Software Engineering",
                    "Web Development",
                    "Machine Learning",
                    "Artificial Intelligence"
                ],
                "content": """
                Computer Science is the study of computational systems, algorithms, and the design of computer systems and their applications. It encompasses programming, data structures, algorithms, computer networks, databases, software engineering, and emerging fields like artificial intelligence and machine learning.
                
                Key areas include:
                - Programming languages and paradigms
                - Data structures like arrays, linked lists, trees, graphs
                - Algorithms for sorting, searching, and optimization
                - Database design and management systems
                - Computer networks and internet protocols
                - Operating systems and system programming
                - Software development methodologies
                - Web technologies and frameworks
                - Machine learning and AI concepts
                """
            },
            "mathematics": {
                "name": "Mathematics",
                "subtopics": [
                    "Algebra",
                    "Calculus",
                    "Geometry",
                    "Statistics",
                    "Probability",
                    "Linear Algebra",
                    "Discrete Mathematics",
                    "Number Theory",
                    "Trigonometry",
                    "Mathematical Analysis"
                ],
                "content": """
                Mathematics is the science of numbers, quantities, and shapes. It includes various branches like algebra, calculus, geometry, and statistics that form the foundation for many other disciplines.
                
                Key areas include:
                - Algebraic equations and expressions
                - Differential and integral calculus
                - Geometric shapes and properties
                - Statistical analysis and data interpretation
                - Probability theory and applications
                - Linear algebra and matrix operations
                - Discrete mathematical structures
                - Number theory and prime numbers
                - Trigonometric functions and identities
                """
            },
            "physics": {
                "name": "Physics",
                "subtopics": [
                    "Mechanics",
                    "Thermodynamics",
                    "Electromagnetism",
                    "Optics",
                    "Quantum Physics",
                    "Relativity",
                    "Nuclear Physics",
                    "Atomic Physics",
                    "Wave Motion",
                    "Modern Physics"
                ],
                "content": """
                Physics is the natural science that studies matter, its motion and behavior through space and time, and the related entities of energy and force.
                
                Key areas include:
                - Classical mechanics and motion
                - Thermodynamics and heat transfer
                - Electromagnetic fields and waves
                - Light and optical phenomena
                - Quantum mechanics and particle physics
                - Special and general relativity
                - Nuclear reactions and radioactivity
                - Atomic structure and electron behavior
                - Wave properties and interference
                """
            },
            "chemistry": {
                "name": "Chemistry",
                "subtopics": [
                    "Organic Chemistry",
                    "Inorganic Chemistry",
                    "Physical Chemistry",
                    "Analytical Chemistry",
                    "Biochemistry",
                    "Chemical Bonding",
                    "Thermochemistry",
                    "Electrochemistry",
                    "Polymer Chemistry",
                    "Environmental Chemistry"
                ],
                "content": """
                Chemistry is the scientific study of the properties and behavior of matter, including the composition, structure, properties, and reactions of atoms and molecules.
                
                Key areas include:
                - Organic compounds and carbon chemistry
                - Inorganic compounds and metals
                - Physical properties and chemical kinetics
                - Analytical techniques and instrumentation
                - Biological molecules and biochemical processes
                - Chemical bonds and molecular structure
                - Energy changes in chemical reactions
                - Electrochemical cells and reactions
                - Polymer structure and properties
                """
            },
            "biology": {
                "name": "Biology",
                "subtopics": [
                    "Cell Biology",
                    "Genetics",
                    "Evolution",
                    "Ecology",
                    "Human Anatomy",
                    "Physiology",
                    "Microbiology",
                    "Botany",
                    "Zoology",
                    "Molecular Biology"
                ],
                "content": """
                Biology is the natural science that studies life and living organisms, including their physical structure, chemical processes, molecular interactions, physiological mechanisms, development, and evolution.
                
                Key areas include:
                - Cell structure and function
                - Genetic inheritance and DNA
                - Evolutionary processes and natural selection
                - Ecosystem interactions and biodiversity
                - Human body systems and anatomy
                - Physiological processes and homeostasis
                - Microorganisms and their roles
                - Plant biology and photosynthesis
                - Animal behavior and classification
                """
            },
            "history": {
                "name": "History",
                "subtopics": [
                    "Ancient History",
                    "Medieval History",
                    "Modern History",
                    "World Wars",
                    "Indian History",
                    "European History",
                    "American History",
                    "Asian History",
                    "Cultural History",
                    "Political History"
                ],
                "content": """
                History is the study of past events, particularly in human affairs. It involves the analysis of written records, archaeological evidence, and other sources to understand historical developments.
                
                Key areas include:
                - Ancient civilizations and empires
                - Medieval societies and feudalism
                - Modern revolutions and nation-building
                - World War I and World War II
                - Indian independence movement
                - European political development
                - American civil rights and democracy
                - Asian cultural and political evolution
                - Social and cultural transformations
                """
            },
            "english": {
                "name": "English Literature",
                "subtopics": [
                    "Poetry",
                    "Drama",
                    "Fiction",
                    "Non-fiction",
                    "Shakespeare",
                    "Modern Literature",
                    "Literary Criticism",
                    "Grammar",
                    "Creative Writing",
                    "Comparative Literature"
                ],
                "content": """
                English Literature encompasses the study of written works in the English language, including poetry, drama, fiction, and non-fiction from various periods and cultures.
                
                Key areas include:
                - Poetic forms and literary devices
                - Dramatic works and theatrical elements
                - Fictional narratives and character development
                - Non-fictional essays and biographies
                - Shakespearean plays and sonnets
                - Contemporary and modern literary works
                - Literary analysis and interpretation
                - Grammar and language structure
                - Creative writing techniques
                """
            },
            "economics": {
                "name": "Economics",
                "subtopics": [
                    "Microeconomics",
                    "Macroeconomics",
                    "International Economics",
                    "Development Economics",
                    "Monetary Policy",
                    "Fiscal Policy",
                    "Market Structures",
                    "Economic Theory",
                    "Econometrics",
                    "Business Economics"
                ],
                "content": """
                Economics is the social science that studies the production, distribution, and consumption of goods and services, and how individuals, businesses, and governments make decisions about resource allocation.
                
                Key areas include:
                - Individual and firm behavior in markets
                - National income and economic indicators
                - Global trade and exchange rates
                - Economic growth and development
                - Central banking and money supply
                - Government spending and taxation
                - Competition and market power
                - Economic models and theories
                - Statistical analysis of economic data
                """
            }
        }
    
    def get_available_topics(self) -> List[Dict[str, Any]]:
        """Get list of available topics"""
        topics_list = []
        for topic_id, topic_data in self.topics_database.items():
            topics_list.append({
                "id": topic_id,
                "name": topic_data["name"],
                "subtopics": topic_data["subtopics"]
            })
        return topics_list
    
    def generate_topic_based_questions(self, topic_id: str, subtopics: List[str] = None) -> Dict[str, Any]:
        """
        Generate questions based on selected topic and subtopics
        
        Args:
            topic_id: ID of the main topic
            subtopics: List of specific subtopics to focus on
            
        Returns:
            Dictionary containing generated questions and metadata
        """
        try:
            if topic_id not in self.topics_database:
                raise ValueError(f"Topic '{topic_id}' not found")
            
            topic_data = self.topics_database[topic_id]
            base_content = topic_data["content"]
            
            # If specific subtopics are selected, enhance content for those
            if subtopics:
                enhanced_content = self._enhance_content_for_subtopics(
                    base_content, subtopics, topic_data["name"]
                )
            else:
                enhanced_content = base_content
            
            # Generate questions using Gemini
            questions = self._generate_questions_from_content(enhanced_content, topic_data["name"])
            
            return {
                "status": "success",
                "topic": topic_data["name"],
                "selected_subtopics": subtopics or topic_data["subtopics"],
                "questions": questions,
                "content_source": "topic_based"
            }
            
        except Exception as e:
            logger.error(f"Error generating topic-based questions: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "questions": {"mcq": [], "short": [], "long": []}
            }
    
    def _enhance_content_for_subtopics(self, base_content: str, subtopics: List[str], topic_name: str) -> str:
        """Enhance content based on selected subtopics using Gemini"""
        try:
            prompt = f"""
            You are an educational content expert. Enhance the following content about {topic_name} 
            with detailed information specifically focused on these subtopics: {', '.join(subtopics)}.
            
            Base content:
            {base_content}
            
            Please provide comprehensive, detailed content that covers each of the specified subtopics 
            with examples, key concepts, important facts, and educational material suitable for 
            generating exam questions.
            
            Enhanced content:
            """
            
            enhanced_content = self.gemini_service.model.generate_content(prompt).text
            return enhanced_content if enhanced_content else base_content
            
        except Exception as e:
            logger.error(f"Error enhancing content: {str(e)}")
            return base_content
    
    def _generate_questions_from_content(self, content: str, topic_name: str) -> Dict[str, List]:
        """Generate questions from content using existing question generator"""
        try:
            from services.question_generator import QuestionGenerator
            from services.ner_service import NERService
            
            # Extract entities from topic content
            ner_service = NERService()
            entities = ner_service.extract_entities(content)
            
            # Generate questions
            question_generator = QuestionGenerator()
            questions = question_generator.generate_all_questions(content, entities)
            
            return questions
            
        except Exception as e:
            logger.error(f"Error generating questions from content: {str(e)}")
            return {"mcq": [], "short": [], "long": []}
    
    def get_topic_content(self, topic_id: str) -> Dict[str, Any]:
        """Get detailed content for a specific topic"""
        if topic_id not in self.topics_database:
            return {"error": "Topic not found"}
        
        topic_data = self.topics_database[topic_id]
        return {
            "id": topic_id,
            "name": topic_data["name"],
            "subtopics": topic_data["subtopics"],
            "content": topic_data["content"]
        }
    
    def search_topics(self, query: str) -> List[Dict[str, Any]]:
        """Search topics based on query"""
        results = []
        query_lower = query.lower()
        
        for topic_id, topic_data in self.topics_database.items():
            # Search in topic name
            if query_lower in topic_data["name"].lower():
                results.append({
                    "id": topic_id,
                    "name": topic_data["name"],
                    "subtopics": topic_data["subtopics"],
                    "match_type": "topic_name"
                })
                continue
            
            # Search in subtopics
            matching_subtopics = [
                subtopic for subtopic in topic_data["subtopics"]
                if query_lower in subtopic.lower()
            ]
            
            if matching_subtopics:
                results.append({
                    "id": topic_id,
                    "name": topic_data["name"],
                    "subtopics": topic_data["subtopics"],
                    "matching_subtopics": matching_subtopics,
                    "match_type": "subtopic"
                })
        
        return results
