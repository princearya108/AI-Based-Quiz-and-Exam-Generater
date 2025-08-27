import spacy
import logging
import re
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class SmartTextProcessor:
    """Smart text processor with intelligent chunking and context management"""
    
    def __init__(self):
        """Initialize the smart text processor"""
        try:
            self.nlp = spacy.load("en_core_web_sm")
            self.max_chunk_size = 1500  # Optimal for Gemini context
            self.overlap_size = 200     # Overlap between chunks
            logger.info("Smart text processor initialized successfully")
        except OSError:
            logger.error("SpaCy model 'en_core_web_sm' not found")
            self.nlp = None
    
    def intelligent_chunk_text(self, text: str) -> List[Dict]:
        """
        Chunk text intelligently based on content structure
        """
        if not text or not text.strip():
            return []
        
        try:
            # First, try to identify natural boundaries
            chunks = self._chunk_by_structure(text)
            
            # If chunks are too large, split further
            final_chunks = []
            for chunk in chunks:
                if len(chunk['content']) > self.max_chunk_size:
                    sub_chunks = self._split_large_chunk(chunk['content'])
                    for i, sub_chunk in enumerate(sub_chunks):
                        final_chunks.append({
                            'content': sub_chunk,
                            'type': f"{chunk['type']}_part_{i+1}",
                            'index': len(final_chunks)
                        })
                else:
                    chunk['index'] = len(final_chunks)
                    final_chunks.append(chunk)
            
            logger.info(f"Successfully chunked text into {len(final_chunks)} chunks")
            return final_chunks
            
        except Exception as e:
            logger.error(f"Error chunking text: {str(e)}")
            # Fallback to simple chunking
            return self._simple_chunk_fallback(text)
    
    def _chunk_by_structure(self, text: str) -> List[Dict]:
        """
        Identify natural document structure for chunking
        """
        chunks = []
        
        # Look for headers/sections
        lines = text.split('\n')
        current_chunk = ""
        current_type = "content"
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Detect headers (simple heuristic)
            if self._is_header(line):
                # Save previous chunk
                if current_chunk.strip():
                    chunks.append({
                        'content': current_chunk.strip(),
                        'type': current_type
                    })
                
                # Start new chunk
                current_chunk = line + "\n"
                current_type = "section"
            else:
                current_chunk += line + "\n"
        
        # Add final chunk
        if current_chunk.strip():
            chunks.append({
                'content': current_chunk.strip(),
                'type': current_type
            })
        
        return chunks if chunks else [{'content': text, 'type': 'content'}]
    
    def _is_header(self, line: str) -> bool:
        """
        Simple header detection
        """
        # Common header patterns
        if re.match(r'^\d+\.', line):  # 1. Introduction
            return True
        if re.match(r'^[A-Z\s]+$', line) and len(line) < 50:  # ALL CAPS short line
            return True
        if line.endswith(':') and len(line) < 100:  # Ends with colon
            return True
        if re.match(r'^Chapter|Section|Part', line, re.IGNORECASE):
            return True
        
        return False
    
    def _split_large_chunk(self, text: str) -> List[str]:
        """
        Split large chunks at sentence boundaries
        """
        if not self.nlp:
            return self._simple_split(text)
        
        try:
            doc = self.nlp(text)
            sentences = [sent.text for sent in doc.sents]
            
            chunks = []
            current_chunk = ""
            
            for sentence in sentences:
                # Check if adding this sentence would exceed limit
                if len(current_chunk) + len(sentence) > self.max_chunk_size:
                    if current_chunk:  # Save current chunk
                        chunks.append(current_chunk.strip())
                        # Start new chunk with overlap
                        current_chunk = self._get_overlap_text(current_chunk) + sentence
                    else:
                        # Single sentence too long, force add
                        chunks.append(sentence)
                        current_chunk = ""
                else:
                    current_chunk += " " + sentence
            
            # Add final chunk
            if current_chunk.strip():
                chunks.append(current_chunk.strip())
            
            return chunks if chunks else [text]
            
        except Exception as e:
            logger.error(f"Error in sentence-based splitting: {str(e)}")
            return self._simple_split(text)
    
    def _get_overlap_text(self, text: str) -> str:
        """
        Get last few sentences for overlap
        """
        if not self.nlp:
            # Simple fallback - get last few words
            words = text.split()
            if len(words) > 20:
                return " ".join(words[-20:]) + " "
            return text + " "
        
        try:
            doc = self.nlp(text)
            sentences = [sent.text for sent in doc.sents]
            
            # Take last 1-2 sentences for context
            if len(sentences) >= 2:
                return sentences[-2] + " " + sentences[-1] + " "
            elif len(sentences) == 1:
                return sentences[-1] + " "
            else:
                return ""
        except:
            return ""
    
    def _simple_split(self, text: str) -> List[str]:
        """
        Simple text splitting fallback
        """
        chunks = []
        current_pos = 0
        
        while current_pos < len(text):
            chunk_end = current_pos + self.max_chunk_size
            
            if chunk_end >= len(text):
                # Last chunk
                chunks.append(text[current_pos:])
                break
            
            # Try to find a good break point (sentence end)
            break_point = chunk_end
            for i in range(chunk_end, max(current_pos, chunk_end - 200), -1):
                if text[i] in '.!?':
                    break_point = i + 1
                    break
            
            chunks.append(text[current_pos:break_point])
            current_pos = break_point - self.overlap_size if break_point > self.overlap_size else break_point
        
        return chunks
    
    def _simple_chunk_fallback(self, text: str) -> List[Dict]:
        """
        Simple fallback chunking when everything else fails
        """
        chunks = self._simple_split(text)
        return [
            {
                'content': chunk,
                'type': 'simple_chunk',
                'index': i
            }
            for i, chunk in enumerate(chunks)
        ]
    
    def preprocess_text(self, text: str) -> str:
        """
        Clean and preprocess text before chunking
        """
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters that might interfere
        text = re.sub(r'[^\w\s\.\,\!\?\:\;\-\(\)]', ' ', text)
        
        # Fix common OCR errors
        text = re.sub(r'\b\w{1}\s+\w{1}\s+\w{1}\b', '', text)  # Remove scattered single letters
        
        # Remove very short lines (likely OCR artifacts)
        lines = text.split('\n')
        cleaned_lines = [line for line in lines if len(line.strip()) > 3]
        
        return '\n'.join(cleaned_lines).strip()
    
    def extract_key_sentences(self, text: str, max_sentences: int = 10) -> List[str]:
        """
        Extract key sentences from text based on importance indicators
        """
        if not self.nlp:
            return text.split('.')[:max_sentences]
        
        try:
            doc = self.nlp(text)
            sentences = [sent.text.strip() for sent in doc.sents]
            
            # Score sentences based on importance indicators
            scored_sentences = []
            
            for sentence in sentences:
                score = self._calculate_sentence_importance(sentence, text)
                if score > 0.3:  # Only include sentences with reasonable importance
                    scored_sentences.append((score, sentence))
            
            # Sort by score and return top sentences
            scored_sentences.sort(reverse=True)
            return [sent for score, sent in scored_sentences[:max_sentences]]
            
        except Exception as e:
            logger.error(f"Error extracting key sentences: {str(e)}")
            return text.split('.')[:max_sentences]
    
    def _calculate_sentence_importance(self, sentence: str, full_text: str) -> float:
        """
        Calculate importance score for a sentence
        """
        score = 0.0
        sentence_lower = sentence.lower()
        
        # Length bonus (not too short, not too long)
        length = len(sentence.split())
        if 8 <= length <= 25:
            score += 0.3
        elif 5 <= length <= 35:
            score += 0.1
        
        # Keywords that indicate importance
        importance_keywords = [
            'important', 'key', 'main', 'primary', 'essential',
            'fundamental', 'critical', 'significant', 'major',
            'definition', 'means', 'refers to', 'is defined as'
        ]
        
        for keyword in importance_keywords:
            if keyword in sentence_lower:
                score += 0.2
        
        # Technical terms bonus
        if re.search(r'\b[A-Z][a-zA-Z]*[A-Z][a-zA-Z]*\b', sentence):  # CamelCase
            score += 0.1
        
        # Contains numbers or specific data
        if re.search(r'\d+', sentence):
            score += 0.1
        
        # Position bonus (sentences near beginning might be more important)
        sentences = full_text.split('.')
        if sentence.strip() in [s.strip() for s in sentences[:3]]:
            score += 0.2
        
        return min(score, 1.0)
