import spacy
import logging
import re
from typing import List, Dict, Any, Set
from collections import Counter

logger = logging.getLogger(__name__)

class EnhancedNERService:
    """Enhanced NER service with intelligent entity filtering"""
    
    def __init__(self):
        """Initialize the enhanced NER service"""
        try:
            self.nlp = spacy.load("en_core_web_sm")
            self.stopwords = set(spacy.lang.en.stop_words.STOP_WORDS)
            logger.info("Enhanced SpaCy model loaded successfully")
        except OSError:
            logger.error("SpaCy model 'en_core_web_sm' not found. Please install it using: python -m spacy download en_core_web_sm")
            self.nlp = None
    
    def extract_entities(self, text: str) -> Dict[str, Any]:
        """
        Extract and filter relevant entities from text
        
        Args:
            text: Input text for entity extraction
            
        Returns:
            Dictionary containing filtered entities and topics
        """
        if not self.nlp:
            logger.warning("SpaCy model not available, returning empty entities")
            return self._get_empty_entities()
        
        try:
            # Process text with spaCy
            doc = self.nlp(text)
            
            # Extract and filter named entities
            raw_entities = self._extract_raw_entities(doc)
            filtered_entities = self.filter_relevant_entities(raw_entities, text)
            
            # Extract conceptual topics
            conceptual_topics = self.extract_conceptual_topics(text)
            
            # Extract technical terms
            technical_terms = self._extract_technical_terms(text)
            
            # Get frequency analysis
            frequency_analysis = self._analyze_frequency(doc)
            
            result = {
                'named_entities': filtered_entities,
                'conceptual_topics': conceptual_topics,
                'technical_terms': technical_terms,
                'frequency_analysis': frequency_analysis,
                'total_entities': len(filtered_entities),
                'processing_status': 'success'
            }
            
            logger.info(f"Extracted {len(filtered_entities)} relevant entities from {len(raw_entities)} total entities")
            return result
            
        except Exception as e:
            logger.error(f"Error extracting entities: {str(e)}")
            return self._get_empty_entities()
    
    def _extract_raw_entities(self, doc) -> List[Dict[str, Any]]:
        """Extract raw named entities from spaCy doc"""
        entities = []
        seen_entities = set()
        
        for ent in doc.ents:
            # Skip very short entities
            if len(ent.text.strip()) < 2:
                continue
                
            entity_key = (ent.text.lower(), ent.label_)
            if entity_key in seen_entities:
                continue
                
            seen_entities.add(entity_key)
            
            entities.append({
                'text': ent.text.strip(),
                'label': ent.label_,
                'description': spacy.explain(ent.label_) or ent.label_,
                'start': ent.start_char,
                'end': ent.end_char
            })
        
        return entities
    
    def filter_relevant_entities(self, entities: List[Dict], text: str) -> List[str]:
        """
        Multi-stage filtering for relevant entities
        """
        filtered_entities = []
        
        for entity in entities:
            if self._is_relevant_entity(entity, text):
                filtered_entities.append(entity['text'])
        
        return filtered_entities
    
    def _is_relevant_entity(self, entity: Dict, text: str) -> bool:
        """
        Determine if entity is relevant for question generation
        """
        entity_text = entity['text'].lower()
        entity_label = entity['label']
        
        # Filter out irrelevant entity types
        irrelevant_labels = {'CARDINAL', 'DATE', 'TIME', 'PERCENT', 'MONEY', 'ORDINAL'}
        if entity_label in irrelevant_labels:
            return False
        
        # Filter out common names that aren't conceptually important
        if entity_label == 'PERSON':
            # Only keep if person appears multiple times (likely important)
            if text.lower().count(entity_text) < 2:
                return False
        
        # Filter out very short entities
        if len(entity_text) < 3:
            return False
        
        # Filter out entities that are just common words
        if entity_text in self.stopwords:
            return False
        
        # Check if entity appears in important context (headers, definitions)
        if self._appears_in_definition_context(entity_text, text):
            return True
        
        # Check frequency and distribution
        frequency = text.lower().count(entity_text)
        if frequency < 2:  # Must appear at least twice
            return False
        
        return True
    
    def _appears_in_definition_context(self, entity: str, text: str) -> bool:
        """
        Check if entity appears near definition keywords
        """
        definition_patterns = [
            f"{entity} is", f"{entity} refers to", f"{entity} means",
            f"define {entity}", f"{entity} definition", f"what is {entity}",
            f"{entity} can be defined", f"{entity} represents"
        ]
        
        text_lower = text.lower()
        return any(pattern in text_lower for pattern in definition_patterns)
    
    def extract_conceptual_topics(self, text: str) -> List[Dict]:
        """
        Extract topics that are good for question generation
        """
        if not self.nlp:
            return []
            
        doc = self.nlp(text)
        topics = []
        
        # Extract noun phrases that could be concepts
        for chunk in doc.noun_chunks:
            if self._is_conceptual_phrase(chunk):
                topics.append({
                    'text': chunk.text,
                    'type': 'concept',
                    'importance': self._calculate_concept_importance(chunk.text, text)
                })
        
        # Sort by importance
        topics.sort(key=lambda x: x['importance'], reverse=True)
        return topics[:15]  # Top 15 concepts
    
    def _is_conceptual_phrase(self, chunk) -> bool:
        """
        Determine if noun phrase represents a concept
        """
        # Should contain important POS tags
        has_noun = any(token.pos_ == 'NOUN' for token in chunk)
        has_adj = any(token.pos_ == 'ADJ' for token in chunk)
        
        # Should be reasonable length
        if len(chunk.text.split()) > 5:
            return False
        
        # Should not be just pronouns or determiners
        if all(token.pos_ in ['PRON', 'DET'] for token in chunk):
            return False
        
        return has_noun
    
    def _calculate_concept_importance(self, concept: str, text: str) -> float:
        """
        Calculate importance score for concept
        """
        text_lower = text.lower()
        concept_lower = concept.lower()
        
        # Base frequency score
        frequency = text_lower.count(concept_lower)
        freq_score = min(frequency / 10.0, 0.4)
        
        # Context importance (appears near key terms)
        context_keywords = ['important', 'key', 'main', 'primary', 'essential', 
                          'fundamental', 'critical', 'significant', 'definition']
        context_score = 0.0
        for keyword in context_keywords:
            if keyword in text_lower and concept_lower in text_lower:
                # Check if they appear near each other
                keyword_positions = [i for i, word in enumerate(text_lower.split()) if keyword in word]
                concept_positions = [i for i, word in enumerate(text_lower.split()) if concept_lower in word]
                
                for kp in keyword_positions:
                    for cp in concept_positions:
                        if abs(kp - cp) < 10:  # Within 10 words
                            context_score += 0.1
        
        context_score = min(context_score, 0.3)
        
        # Length bonus (longer phrases often more specific)
        length_bonus = min(len(concept.split()) * 0.05, 0.15)
        
        # Capitalization bonus (proper nouns/technical terms)
        cap_bonus = 0.1 if concept[0].isupper() else 0.0
        
        total_score = freq_score + context_score + length_bonus + cap_bonus
        return min(total_score, 1.0)
    
    def _extract_technical_terms(self, text: str) -> List[str]:
        """Extract technical terms using pattern matching"""
        technical_patterns = [
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b',  # Title case terms
            r'\b[A-Z]{2,}\b',  # Acronyms
            r'\b\w+(?:tion|sion|ment|ness|ity|ence|ance)\b',  # Terms with specific suffixes
        ]
        
        technical_terms = set()
        
        for pattern in technical_patterns:
            matches = re.findall(pattern, text)
            technical_terms.update(matches)
        
        # Filter out common words
        common_words = {'The', 'This', 'That', 'These', 'Those', 'When', 'Where', 'What', 'How'}
        technical_terms = [term for term in technical_terms if term not in common_words]
        
        return sorted(list(technical_terms))[:15]
    
    def _analyze_frequency(self, doc) -> Dict[str, List[Dict[str, Any]]]:
        """Analyze frequency of important words and phrases"""
        # Get word frequencies (excluding stop words)
        word_freq = Counter()
        for token in doc:
            if (not token.is_stop and not token.is_punct and 
                token.pos_ in ['NOUN', 'ADJ', 'VERB'] and len(token.text) > 2):
                word_freq[token.lemma_.lower()] += 1
        
        # Get most frequent words
        top_words = [{'word': word, 'frequency': freq} 
                    for word, freq in word_freq.most_common(10)]
        
        # Get sentence-level statistics
        sentence_stats = {
            'total_sentences': len(list(doc.sents)),
            'avg_sentence_length': sum(len(sent.text.split()) for sent in doc.sents) / len(list(doc.sents)),
            'total_words': len([token for token in doc if not token.is_punct]),
            'unique_words': len(set([token.lemma_.lower() for token in doc if not token.is_stop and not token.is_punct]))
        }
        
        return {
            'top_words': top_words,
            'sentence_statistics': sentence_stats
        }
    
    def _get_empty_entities(self) -> Dict[str, Any]:
        """Return empty entities structure when NER fails"""
        return {
            'named_entities': [],
            'conceptual_topics': [],
            'technical_terms': [],
            'frequency_analysis': {
                'top_words': [],
                'sentence_statistics': {
                    'total_sentences': 0,
                    'avg_sentence_length': 0,
                    'total_words': 0,
                    'unique_words': 0
                }
            },
            'total_entities': 0,
            'processing_status': 'failed'
        }
    
    def get_question_topics(self, entities: Dict[str, Any], max_topics: int = 10) -> List[str]:
        """
        Extract the most relevant topics for question generation
        
        Args:
            entities: Entity extraction results
            max_topics: Maximum number of topics to return
            
        Returns:
            List of topic strings suitable for question generation
        """
        topics = []
        
        # Add filtered named entities
        topics.extend(entities.get('named_entities', [])[:5])
        
        # Add conceptual topics with high importance scores
        for topic_data in entities.get('conceptual_topics', []):
            if topic_data.get('importance', 0) > 0.5:
                topics.append(topic_data['text'])
        
        # Add technical terms
        topics.extend(entities.get('technical_terms', [])[:3])
        
        # Remove duplicates while preserving order
        seen = set()
        unique_topics = []
        for topic in topics:
            topic_lower = topic.lower()
            if topic_lower not in seen and len(topic) > 2:
                seen.add(topic_lower)
                unique_topics.append(topic)
        
        return unique_topics[:max_topics]
