import spacy
import logging
import re
from typing import List, Dict, Any
from collections import Counter

logger = logging.getLogger(__name__)

class DistractorGenerator:
    """Advanced distractor generation for MCQ questions"""
    
    def __init__(self):
        """Initialize the distractor generator"""
        try:
            self.nlp = spacy.load("en_core_web_sm")
            logger.info("Distractor generator initialized successfully")
        except OSError:
            logger.error("SpaCy model 'en_core_web_sm' not found")
            self.nlp = None
    
    def generate_realistic_distractors(self, question: str, correct_answer: str, 
                                     context: str, entity_type: str = None) -> List[str]:
        """
        Generate realistic distractors based on context and question type
        """
        distractors = []
        
        try:
            # Strategy 1: Similar concepts from context
            context_distractors = self._extract_similar_concepts(correct_answer, context)
            distractors.extend(context_distractors[:2])
            
            # Strategy 2: Common misconceptions
            misconception_distractors = self._generate_misconceptions(question, correct_answer)
            distractors.extend(misconception_distractors[:1])
            
            # Strategy 3: Plausible alternatives
            if len(distractors) < 3:
                plausible_distractors = self._generate_plausible_alternatives(
                    question, correct_answer, entity_type
                )
                distractors.extend(plausible_distractors)
            
            # Ensure we have exactly 3 distractors
            distractors = distractors[:3]
            
            # Fill remaining slots if needed
            while len(distractors) < 3:
                distractors.append(self._generate_generic_distractor(question, correct_answer))
            
            # Clean and validate distractors
            distractors = self._clean_distractors(distractors, correct_answer)
            
            return distractors
            
        except Exception as e:
            logger.error(f"Error generating distractors: {str(e)}")
            return self._generate_fallback_distractors(correct_answer)
    
    def _extract_similar_concepts(self, correct_answer: str, context: str) -> List[str]:
        """
        Extract similar concepts from context that could be confusing
        """
        if not self.nlp:
            return self._simple_context_extraction(correct_answer, context)
        
        try:
            doc = self.nlp(context)
            correct_doc = self.nlp(correct_answer)
            
            similar_concepts = []
            
            # Find noun phrases with high similarity
            for chunk in doc.noun_chunks:
                if chunk.text.lower() != correct_answer.lower():
                    similarity = chunk.similarity(correct_doc)
                    if 0.3 < similarity < 0.8:  # Similar but not identical
                        similar_concepts.append(chunk.text.title())
            
            # Also look for technical terms or proper nouns
            for ent in doc.ents:
                if (ent.label_ in ['ORG', 'PRODUCT', 'EVENT', 'LAW', 'WORK_OF_ART'] and 
                    ent.text.lower() != correct_answer.lower()):
                    similar_concepts.append(ent.text)
            
            return similar_concepts[:3]
            
        except Exception as e:
            logger.error(f"Error extracting similar concepts: {str(e)}")
            return self._simple_context_extraction(correct_answer, context)
    
    def _simple_context_extraction(self, correct_answer: str, context: str) -> List[str]:
        """Simple fallback for context extraction"""
        # Extract capitalized terms that might be concepts
        capitalized_terms = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', context)
        
        # Filter out the correct answer and common words
        filtered_terms = [
            term for term in capitalized_terms 
            if term.lower() != correct_answer.lower() and 
            term not in ['The', 'This', 'That', 'These', 'Those', 'When', 'Where']
        ]
        
        return list(set(filtered_terms))[:3]
    
    def _generate_misconceptions(self, question: str, correct_answer: str) -> List[str]:
        """
        Generate common misconceptions based on question type
        """
        misconceptions = []
        
        question_lower = question.lower()
        
        # Programming-related misconceptions
        if any(word in question_lower for word in ['algorithm', 'code', 'program', 'function']):
            programming_misconceptions = [
                "Linear Search", "Bubble Sort", "For Loop", "While Loop",
                "Array", "String", "Integer", "Boolean", "Variable", "Constant"
            ]
            misconceptions.extend([m for m in programming_misconceptions if m.lower() != correct_answer.lower()])
        
        # Science-related misconceptions
        elif any(word in question_lower for word in ['experiment', 'theory', 'hypothesis', 'method']):
            science_misconceptions = [
                "Observation", "Hypothesis", "Theory", "Law",
                "Variable", "Control", "Data", "Analysis", "Research", "Study"
            ]
            misconceptions.extend([m for m in science_misconceptions if m.lower() != correct_answer.lower()])
        
        # Math-related misconceptions
        elif any(word in question_lower for word in ['equation', 'formula', 'calculate', 'solve']):
            math_misconceptions = [
                "Addition", "Subtraction", "Multiplication", "Division",
                "Linear", "Quadratic", "Exponential", "Logarithmic", "Function", "Variable"
            ]
            misconceptions.extend([m for m in math_misconceptions if m.lower() != correct_answer.lower()])
        
        # Business/Management misconceptions
        elif any(word in question_lower for word in ['management', 'business', 'strategy', 'process']):
            business_misconceptions = [
                "Planning", "Organizing", "Leading", "Controlling",
                "Strategy", "Tactics", "Objective", "Goal", "Policy", "Procedure"
            ]
            misconceptions.extend([m for m in business_misconceptions if m.lower() != correct_answer.lower()])
        
        return misconceptions[:2]
    
    def _generate_plausible_alternatives(self, question: str, correct_answer: str, 
                                       entity_type: str = None) -> List[str]:
        """
        Generate plausible alternatives based on question context
        """
        alternatives = []
        
        # Use word associations and common alternatives
        word_associations = {
            'algorithm': ['Method', 'Procedure', 'Process', 'Technique', 'Approach'],
            'function': ['Method', 'Procedure', 'Operation', 'Command', 'Routine'],
            'class': ['Object', 'Structure', 'Type', 'Category', 'Interface'],
            'variable': ['Constant', 'Parameter', 'Attribute', 'Property', 'Field'],
            'method': ['Function', 'Procedure', 'Algorithm', 'Technique', 'Approach'],
            'system': ['Framework', 'Platform', 'Architecture', 'Structure', 'Model'],
            'process': ['Procedure', 'Method', 'System', 'Workflow', 'Protocol'],
            'model': ['Framework', 'System', 'Structure', 'Pattern', 'Template']
        }
        
        correct_lower = correct_answer.lower()
        for key, alts in word_associations.items():
            if key in correct_lower:
                alternatives.extend([alt for alt in alts if alt.lower() != correct_lower])
        
        # Generate based on entity type
        if entity_type:
            type_alternatives = self._get_type_specific_alternatives(entity_type, correct_answer)
            alternatives.extend(type_alternatives)
        
        return alternatives[:2]
    
    def _get_type_specific_alternatives(self, entity_type: str, correct_answer: str) -> List[str]:
        """Generate alternatives based on entity type"""
        alternatives = []
        
        if entity_type in ['ORG', 'PERSON']:
            alternatives = ['Organization', 'Institution', 'Entity', 'Authority']
        elif entity_type == 'PRODUCT':
            alternatives = ['Tool', 'System', 'Platform', 'Service']
        elif entity_type == 'EVENT':
            alternatives = ['Process', 'Activity', 'Operation', 'Procedure']
        elif entity_type in ['GPE', 'LOC']:
            alternatives = ['Location', 'Place', 'Region', 'Area']
        
        return [alt for alt in alternatives if alt.lower() != correct_answer.lower()]
    
    def _generate_generic_distractor(self, question: str, correct_answer: str) -> str:
        """
        Generate a generic but plausible distractor as fallback
        """
        question_lower = question.lower()
        
        if 'what' in question_lower and 'is' in question_lower:
            return "Alternative Definition"
        elif 'how' in question_lower:
            return "Different Method"
        elif 'why' in question_lower:
            return "Alternative Reason"
        elif 'when' in question_lower:
            return "Different Timeline"
        elif 'where' in question_lower:
            return "Alternative Location"
        elif 'which' in question_lower:
            return "Different Option"
        else:
            return "Alternative Approach"
    
    def _clean_distractors(self, distractors: List[str], correct_answer: str) -> List[str]:
        """
        Clean and validate distractors
        """
        cleaned = []
        seen = set()
        correct_lower = correct_answer.lower()
        
        for distractor in distractors:
            if not distractor or not distractor.strip():
                continue
            
            # Clean the distractor
            cleaned_distractor = distractor.strip()
            
            # Remove quotes and extra punctuation
            cleaned_distractor = re.sub(r'^["\']|["\']$', '', cleaned_distractor)
            
            # Skip if too similar to correct answer
            if cleaned_distractor.lower() == correct_lower:
                continue
            
            # Skip if already seen
            if cleaned_distractor.lower() in seen:
                continue
            
            # Skip if too short or too long
            if len(cleaned_distractor) < 2 or len(cleaned_distractor) > 100:
                continue
            
            seen.add(cleaned_distractor.lower())
            cleaned.append(cleaned_distractor)
        
        return cleaned
    
    def _generate_fallback_distractors(self, correct_answer: str) -> List[str]:
        """Generate basic fallback distractors when other methods fail"""
        return [
            f"Alternative to {correct_answer}",
            f"Similar concept to {correct_answer}",
            f"Different approach than {correct_answer}"
        ]
    
    def improve_mcq_options(self, question: Dict[str, Any], context: str) -> Dict[str, Any]:
        """
        Improve existing MCQ options by generating better distractors
        """
        if 'options' not in question or 'correct_answer' not in question:
            return question
        
        try:
            correct_option_key = question['correct_answer']
            correct_answer = question['options'][correct_option_key]
            question_text = question.get('question', '')
            
            # Generate new distractors
            new_distractors = self.generate_realistic_distractors(
                question_text, correct_answer, context
            )
            
            # Replace weak options while keeping the correct answer
            new_options = {}
            option_keys = ['A', 'B', 'C', 'D']
            
            # Place correct answer randomly
            import random
            correct_position = random.randint(0, 3)
            
            for i, key in enumerate(option_keys):
                if i == correct_position:
                    new_options[key] = correct_answer
                else:
                    distractor_index = len([k for k in new_options.values() if k != correct_answer])
                    if distractor_index < len(new_distractors):
                        new_options[key] = new_distractors[distractor_index]
                    else:
                        new_options[key] = f"Option {key}"
            
            # Update the question
            question['options'] = new_options
            question['correct_answer'] = option_keys[correct_position]
            
            return question
            
        except Exception as e:
            logger.error(f"Error improving MCQ options: {str(e)}")
            return question
    
    def validate_distractor_quality(self, distractors: List[str], correct_answer: str, 
                                  question: str) -> Dict[str, Any]:
        """
        Validate the quality of generated distractors
        """
        quality_report = {
            'overall_score': 0.0,
            'individual_scores': [],
            'issues': [],
            'suggestions': []
        }
        
        total_score = 0.0
        
        for i, distractor in enumerate(distractors):
            score = 0.0
            issues = []
            
            # Check length appropriateness
            if 5 <= len(distractor) <= 50:
                score += 0.2
            else:
                issues.append("Inappropriate length")
            
            # Check for generic phrases
            generic_phrases = ['related to', 'associated with', 'option', 'alternative']
            if any(phrase in distractor.lower() for phrase in generic_phrases):
                issues.append("Contains generic phrases")
            else:
                score += 0.3
            
            # Check similarity to correct answer
            if self._calculate_text_similarity(distractor, correct_answer) < 0.8:
                score += 0.3
            else:
                issues.append("Too similar to correct answer")
            
            # Check specificity
            if self._is_specific_enough(distractor):
                score += 0.2
            else:
                issues.append("Too vague or generic")
            
            quality_report['individual_scores'].append({
                'distractor': distractor,
                'score': score,
                'issues': issues
            })
            
            total_score += score
        
        quality_report['overall_score'] = total_score / len(distractors) if distractors else 0.0
        
        # Generate suggestions
        if quality_report['overall_score'] < 0.5:
            quality_report['suggestions'].append("Consider regenerating distractors with more context")
        if quality_report['overall_score'] < 0.3:
            quality_report['suggestions'].append("Use domain-specific alternatives")
        
        return quality_report
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two texts"""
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
    
    def _is_specific_enough(self, text: str) -> bool:
        """Check if text is specific enough (not too generic)"""
        generic_words = ['thing', 'item', 'element', 'aspect', 'feature', 'part', 'component']
        text_lower = text.lower()
        
        # Count generic words
        generic_count = sum(1 for word in generic_words if word in text_lower)
        
        # Should have low ratio of generic words
        total_words = len(text.split())
        generic_ratio = generic_count / total_words if total_words > 0 else 0
        
        return generic_ratio < 0.3
