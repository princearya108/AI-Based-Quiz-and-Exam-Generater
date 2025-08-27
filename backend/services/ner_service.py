import spacy
import logging
from typing import List, Dict, Any, Set
from collections import Counter
import re

logger = logging.getLogger(__name__)

class NERService:
    """Service for Named Entity Recognition and key topic extraction"""
    
    def __init__(self):
        """Initialize the NER service"""
        try:
            # Load spaCy model
            self.nlp = spacy.load("en_core_web_sm")
            logger.info("SpaCy model loaded successfully")
        except OSError:
            logger.error("SpaCy model 'en_core_web_sm' not found. Please install it using: python -m spacy download en_core_web_sm")
            self.nlp = None
    
    def extract_entities(self, text: str) -> Dict[str, Any]:
        """
        Extract named entities and key topics from text
        
        Args:
            text: Input text for entity extraction
            
        Returns:
            Dictionary containing extracted entities and topics
        """
        if not self.nlp:
            logger.warning("SpaCy model not available, returning empty entities")
            return self._get_empty_entities()
        
        try:
            # Process text with spaCy
            doc = self.nlp(text)
            
            # Extract named entities
            entities = self._extract_named_entities(doc)
            
            # Extract key topics and concepts
            topics = self._extract_topics(doc)
            
            # Extract important phrases
            phrases = self._extract_key_phrases(doc)
            
            # Extract technical terms
            technical_terms = self._extract_technical_terms(text)
            
            # Get frequency analysis
            frequency_analysis = self._analyze_frequency(doc)
            
            result = {
                'named_entities': entities,
                'key_topics': topics,
                'important_phrases': phrases,
                'technical_terms': technical_terms,
                'frequency_analysis': frequency_analysis,
                'total_entities': len(entities),
                'processing_status': 'success'
            }
            
            logger.info(f"Extracted {len(entities)} named entities and {len(topics)} key topics")
            return result
            
        except Exception as e:
            logger.error(f"Error extracting entities: {str(e)}")
            return self._get_empty_entities()
    
    def _extract_named_entities(self, doc) -> List[Dict[str, str]]:
        """Extract named entities from spaCy doc"""
        entities = []
        seen_entities = set()
        
        for ent in doc.ents:
            # Skip very short entities and duplicates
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
        
        # Sort by frequency of occurrence
        entity_counts = Counter([e['text'].lower() for e in entities])
        entities.sort(key=lambda x: entity_counts[x['text'].lower()], reverse=True)
        
        return entities[:50]  # Limit to top 50 entities
    
    def _extract_topics(self, doc) -> List[Dict[str, Any]]:
        """Extract key topics and concepts"""
        topics = []
        
        # Extract noun phrases as potential topics
        noun_phrases = [chunk.text.strip() for chunk in doc.noun_chunks 
                       if len(chunk.text.strip()) > 3 and len(chunk.text.split()) <= 4]
        
        # Count frequency of noun phrases
        phrase_counts = Counter(phrase.lower() for phrase in noun_phrases)
        
        # Get most frequent noun phrases as topics
        for phrase, count in phrase_counts.most_common(20):
            if count >= 2:  # Only include phrases that appear multiple times
                topics.append({
                    'topic': phrase.title(),
                    'frequency': count,
                    'type': 'noun_phrase',
                    'importance_score': self._calculate_importance_score(phrase, count, doc)
                })
        
        # Extract sentences containing important keywords
        important_keywords = ['definition', 'concept', 'principle', 'theory', 'method', 
                            'process', 'system', 'approach', 'technique', 'strategy']
        
        for sent in doc.sents:
            sent_text = sent.text.strip()
            if any(keyword in sent_text.lower() for keyword in important_keywords):
                if len(sent_text) < 200:  # Not too long
                    topics.append({
                        'topic': sent_text,
                        'frequency': 1,
                        'type': 'key_sentence',
                        'importance_score': 0.8
                    })
        
        # Sort by importance score
        topics.sort(key=lambda x: x['importance_score'], reverse=True)
        
        return topics[:15]  # Limit to top 15 topics
    
    def _extract_key_phrases(self, doc) -> List[str]:
        """Extract important phrases and collocations"""
        phrases = []
        
        # Extract compound words and technical terms
        for token in doc:
            if token.pos_ in ['NOUN', 'ADJ'] and not token.is_stop:
                # Look for compound terms
                compound = token.text
                next_token = token.nbor(1) if token.i < len(doc) - 1 else None
                
                if (next_token and next_token.pos_ in ['NOUN', 'ADJ'] 
                    and not next_token.is_stop):
                    compound += " " + next_token.text
                    phrases.append(compound)
        
        # Remove duplicates and short phrases
        phrases = list(set([p for p in phrases if len(p) > 4]))
        
        return phrases[:20]
    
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
    
    def _calculate_importance_score(self, phrase: str, frequency: int, doc) -> float:
        """Calculate importance score for a topic"""
        base_score = min(frequency / 10.0, 1.0)  # Normalize frequency
        
        # Boost score for longer phrases
        length_bonus = min(len(phrase.split()) / 4.0, 0.3)
        
        # Boost score for phrases containing important POS tags
        pos_bonus = 0.0
        phrase_doc = self.nlp(phrase)
        for token in phrase_doc:
            if token.pos_ in ['NOUN', 'ADJ']:
                pos_bonus += 0.1
        
        return min(base_score + length_bonus + pos_bonus, 1.0)
    
    def _get_empty_entities(self) -> Dict[str, Any]:
        """Return empty entities structure when NER fails"""
        return {
            'named_entities': [],
            'key_topics': [],
            'important_phrases': [],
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
        
        # Add high-importance named entities
        for entity in entities.get('named_entities', [])[:5]:
            if entity['label'] in ['PERSON', 'ORG', 'EVENT', 'LAW', 'PRODUCT']:
                topics.append(entity['text'])
        
        # Add key topics with high importance scores
        for topic_data in entities.get('key_topics', []):
            if topic_data.get('importance_score', 0) > 0.5:
                topics.append(topic_data['topic'])
        
        # Add technical terms
        topics.extend(entities.get('technical_terms', [])[:3])
        
        # Remove duplicates while preserving order
        seen = set()
        unique_topics = []
        for topic in topics:
            topic_lower = topic.lower()
            if topic_lower not in seen:
                seen.add(topic_lower)
                unique_topics.append(topic)
        
        return unique_topics[:max_topics]
