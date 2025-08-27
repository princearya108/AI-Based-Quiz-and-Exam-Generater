# 🔧 AI Quiz Generator - Quality Improvement Guide

## 🎯 Problem Analysis & Solutions

Based on your analysis, here are comprehensive solutions to improve question quality:

---

## 🚀 **1. Enhanced Prompt Engineering**

### **Current Problem**: Generic placeholders and hallucinations

### **Solution**: Strict, context-aware prompts with examples

```python
def create_enhanced_mcq_prompt(self, text: str, entities: List[str], count: int) -> str:
    """Enhanced prompt engineering with strict guidelines"""
    
    # Extract key concepts from entities (filtered)
    key_concepts = self._filter_relevant_entities(entities, text)
    
    return f"""
You are an expert educator creating exam questions. Follow these STRICT rules:

RULES:
1. ONLY use concepts directly mentioned in the provided text
2. NO placeholders like "This", "That", "A String", "Option A related to..."
3. NO made-up facts or external knowledge
4. Each question must test understanding of specific concepts from the text
5. Options must be realistic and plausible within the domain
6. Avoid using proper names unless they are central to the concept

TEXT TO ANALYZE:
{text[:3000]}  # Limit context to avoid confusion

KEY CONCEPTS IDENTIFIED: {', '.join(key_concepts[:10])}

GENERATE {count} multiple choice questions following this EXACT format:

Question: [Specific question about a concept from the text]
A) [Realistic option based on text content]
B) [Realistic option based on text content] 
C) [Realistic option based on text content]
D) [Realistic option based on text content]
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

def create_enhanced_short_prompt(self, text: str, entities: List[str], count: int) -> str:
    """Enhanced short answer prompt"""
    key_concepts = self._filter_relevant_entities(entities, text)
    
    return f"""
Create {count} short answer questions that test understanding of concepts from this text.

STRICT REQUIREMENTS:
- Questions must be answerable from the provided text only
- No generic questions or placeholders
- Test conceptual understanding, not memorization
- Answer should be 2-4 sentences explaining the concept

TEXT: {text[:3000]}
KEY CONCEPTS: {', '.join(key_concepts[:10])}

Format each question as:
Question: [Specific conceptual question]
Expected Answer: [2-4 sentence explanation based on text]
Key Points: [Main points student should cover]
Concept Focus: [Specific concept being tested]

Generate questions now:
"""
```

---

## 🏷️ **2. Intelligent Entity Filtering**

### **Current Problem**: Irrelevant entities become questions

### **Solution**: Multi-stage entity filtering

```python
class EnhancedNERService:
    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")
        self.stopwords = set(spacy.lang.en.stop_words.STOP_WORDS)
        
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
```

---

## 📝 **3. Smart Text Chunking & Context Management**

### **Current Problem**: Context loss in long documents

### **Solution**: Intelligent chunking with overlap

```python
class SmartTextProcessor:
    def __init__(self):
        self.max_chunk_size = 1500  # Optimal for Gemini context
        self.overlap_size = 200     # Overlap between chunks
        self.nlp = spacy.load("en_core_web_sm")
    
    def intelligent_chunk_text(self, text: str) -> List[Dict]:
        """
        Chunk text intelligently based on content structure
        """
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
        
        return final_chunks
    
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
        
        return chunks
    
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
        
        return chunks
    
    def _get_overlap_text(self, text: str) -> str:
        """
        Get last few sentences for overlap
        """
        doc = self.nlp(text)
        sentences = [sent.text for sent in doc.sents]
        
        # Take last 1-2 sentences for context
        if len(sentences) >= 2:
            return sentences[-2] + " " + sentences[-1] + " "
        elif len(sentences) == 1:
            return sentences[-1] + " "
        else:
            return ""
    
    def process_chunks_for_questions(self, chunks: List[Dict]) -> List[Dict]:
        """
        Process each chunk and generate questions
        """
        all_questions = {'mcq': [], 'short': [], 'long': []}
        chunk_contexts = []
        
        for chunk in chunks:
            # Extract entities and topics for this chunk
            entities = self.ner_service.extract_entities(chunk['content'])
            filtered_entities = self.ner_service.filter_relevant_entities(entities, chunk['content'])
            
            if not filtered_entities:  # Skip chunks with no relevant entities
                continue
            
            # Generate questions for this chunk
            chunk_questions = self._generate_chunk_questions(
                chunk['content'], 
                filtered_entities,
                chunk['type']
            )
            
            # Add context information
            for q_type in chunk_questions:
                for question in chunk_questions[q_type]:
                    question['source_chunk'] = chunk['index']
                    question['chunk_type'] = chunk['type']
                    all_questions[q_type].append(question)
        
        return all_questions
```

---

## 🎯 **4. Advanced Distractor Generation**

### **Current Problem**: Weak, generic MCQ options

### **Solution**: Context-aware distractor generation

```python
class DistractorGenerator:
    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")
    
    def generate_realistic_distractors(self, question: str, correct_answer: str, 
                                     context: str, entity_type: str = None) -> List[str]:
        """
        Generate realistic distractors based on context and question type
        """
        distractors = []
        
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
        
        return distractors
    
    def _extract_similar_concepts(self, correct_answer: str, context: str) -> List[str]:
        """
        Extract similar concepts from context that could be confusing
        """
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
            if (ent.label_ in ['ORG', 'PRODUCT', 'EVENT', 'LAW'] and 
                ent.text.lower() != correct_answer.lower()):
                similar_concepts.append(ent.text)
        
        return similar_concepts[:3]
    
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
                "Array", "String", "Integer", "Boolean"
            ]
            misconceptions.extend([m for m in programming_misconceptions if m != correct_answer])
        
        # Science-related misconceptions
        elif any(word in question_lower for word in ['experiment', 'theory', 'hypothesis', 'method']):
            science_misconceptions = [
                "Observation", "Hypothesis", "Theory", "Law",
                "Variable", "Control", "Data", "Analysis"
            ]
            misconceptions.extend([m for m in science_misconceptions if m != correct_answer])
        
        # Math-related misconceptions
        elif any(word in question_lower for word in ['equation', 'formula', 'calculate', 'solve']):
            math_misconceptions = [
                "Addition", "Subtraction", "Multiplication", "Division",
                "Linear", "Quadratic", "Exponential", "Logarithmic"
            ]
            misconceptions.extend([m for m in math_misconceptions if m != correct_answer])
        
        return misconceptions[:2]
    
    def _generate_plausible_alternatives(self, question: str, correct_answer: str, 
                                       entity_type: str = None) -> List[str]:
        """
        Generate plausible alternatives based on question context
        """
        alternatives = []
        
        # Use word associations and common alternatives
        word_associations = {
            'algorithm': ['Method', 'Procedure', 'Process', 'Technique'],
            'function': ['Method', 'Procedure', 'Operation', 'Command'],
            'class': ['Object', 'Structure', 'Type', 'Category'],
            'variable': ['Constant', 'Parameter', 'Attribute', 'Property'],
            'method': ['Function', 'Procedure', 'Algorithm', 'Technique']
        }
        
        correct_lower = correct_answer.lower()
        for key, alts in word_associations.items():
            if key in correct_lower:
                alternatives.extend([alt for alt in alts if alt.lower() != correct_lower])
        
        return alternatives[:2]
    
    def _generate_generic_distractor(self, question: str, correct_answer: str) -> str:
        """
        Generate a generic but plausible distractor as fallback
        """
        # Analyze question to determine domain
        question_lower = question.lower()
        
        if 'what' in question_lower and 'is' in question_lower:
            return "Alternative Definition"
        elif 'how' in question_lower:
            return "Different Method"
        elif 'why' in question_lower:
            return "Alternative Reason"
        elif 'when' in question_lower:
            return "Different Time"
        elif 'where' in question_lower:
            return "Different Location"
        else:
            return "Alternative Option"
```

---

## ✅ **5. Comprehensive Post-Processing Pipeline**

### **Current Problem**: No quality validation

### **Solution**: Multi-stage validation pipeline

```python
class QuestionQualityValidator:
    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")
        self.min_question_length = 10
        self.max_question_length = 200
        
    def validate_and_clean_questions(self, questions: Dict) -> Dict:
        """
        Comprehensive validation and cleaning pipeline
        """
        cleaned_questions = {'mcq': [], 'short': [], 'long': []}
        
        for q_type in questions:
            for question in questions[q_type]:
                if self._is_valid_question(question, q_type):
                    cleaned_question = self._clean_question(question)
                    if cleaned_question:
                        cleaned_questions[q_type].append(cleaned_question)
        
        # Remove duplicates
        cleaned_questions = self._remove_duplicates(cleaned_questions)
        
        # Ensure minimum count
        cleaned_questions = self._ensure_minimum_count(cleaned_questions)
        
        return cleaned_questions
    
    def _is_valid_question(self, question: Dict, question_type: str) -> bool:
        """
        Validate individual question quality
        """
        q_text = question.get('question', '')
        
        # Basic length check
        if len(q_text) < self.min_question_length or len(q_text) > self.max_question_length:
            return False
        
        # Check for placeholders
        placeholders = ['this', 'that', 'these', 'those', 'option a', 'option b', 
                       'related to', 'associated with', 'connected to']
        q_lower = q_text.lower()
        if any(placeholder in q_lower for placeholder in placeholders):
            return False
        
        # Check for proper question format
        if not q_text.strip().endswith('?'):
            return False
        
        # Type-specific validation
        if question_type == 'mcq':
            return self._validate_mcq(question)
        elif question_type in ['short', 'long']:
            return self._validate_open_question(question)
        
        return True
    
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
        
        return True
    
    def _validate_open_question(self, question: Dict) -> bool:
        """
        Validate short/long answer questions
        """
        sample_answer = question.get('sample_answer', '')
        
        # Must have sample answer
        if not sample_answer or len(sample_answer) < 20:
            return False
        
        # Sample answer should not contain placeholders
        if self._contains_placeholders(sample_answer):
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
            r'type of \w+$'
        ]
        
        option_lower = option.lower()
        return any(re.search(pattern, option_lower) for pattern in placeholder_patterns)
    
    def _contains_placeholders(self, text: str) -> bool:
        """
        Check if text contains placeholder content
        """
        placeholders = [
            'sample answer', 'example response', 'placeholder',
            'not provided', 'to be filled', 'insert here'
        ]
        
        text_lower = text.lower()
        return any(placeholder in text_lower for placeholder in placeholders)
    
    def _text_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate similarity between two texts
        """
        doc1 = self.nlp(text1)
        doc2 = self.nlp(text2)
        return doc1.similarity(doc2)
    
    def _clean_question(self, question: Dict) -> Dict:
        """
        Clean and improve question formatting
        """
        cleaned = question.copy()
        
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
        
        return text
    
    def _remove_duplicates(self, questions: Dict) -> Dict:
        """
        Remove duplicate questions
        """
        cleaned = {'mcq': [], 'short': [], 'long': []}
        
        for q_type in questions:
            seen_questions = set()
            for question in questions[q_type]:
                q_text = question.get('question', '').lower().strip()
                if q_text not in seen_questions:
                    seen_questions.add(q_text)
                    cleaned[q_type].append(question)
        
        return cleaned
    
    def _ensure_minimum_count(self, questions: Dict) -> Dict:
        """
        Ensure minimum question count per type
        """
        min_counts = {'mcq': 5, 'short': 3, 'long': 2}
        
        for q_type, min_count in min_counts.items():
            current_count = len(questions[q_type])
            if current_count < min_count:
                # Generate additional fallback questions
                additional_questions = self._generate_fallback_questions(
                    q_type, min_count - current_count
                )
                questions[q_type].extend(additional_questions)
        
        return questions
    
    def _generate_fallback_questions(self, question_type: str, count: int) -> List[Dict]:
        """
        Generate basic fallback questions when not enough quality questions
        """
        fallbacks = []
        
        if question_type == 'mcq':
            for i in range(count):
                fallbacks.append({
                    'question': f'What is an important concept discussed in the provided material?',
                    'options': {
                        'A': 'Key concept from the material',
                        'B': 'Supporting detail mentioned',
                        'C': 'Related background information',
                        'D': 'Additional context provided'
                    },
                    'correct_answer': 'A',
                    'explanation': 'Based on the material provided.',
                    'marks': 2,
                    'fallback': True
                })
        
        elif question_type == 'short':
            for i in range(count):
                fallbacks.append({
                    'question': f'Explain a key concept from the provided material.',
                    'sample_answer': 'A comprehensive explanation based on the source material.',
                    'key_points': 'Main concepts and supporting details.',
                    'marks': 4,
                    'fallback': True
                })
        
        elif question_type == 'long':
            for i in range(count):
                fallbacks.append({
                    'question': f'Provide a detailed analysis of the main topics discussed.',
                    'sample_answer': 'A thorough analysis covering multiple aspects of the material.',
                    'key_points': 'Comprehensive coverage of main topics and their relationships.',
                    'marks': 12,
                    'fallback': True
                })
        
        return fallbacks
```

---

## 🔄 **6. Improved Question Generation Pipeline**

### **Integration of all improvements**

```python
class ImprovedQuestionGenerator:
    def __init__(self):
        self.text_processor = SmartTextProcessor()
        self.ner_service = EnhancedNERService()
        self.gemini_service = GeminiService()
        self.distractor_generator = DistractorGenerator()
        self.validator = QuestionQualityValidator()
    
    def generate_high_quality_questions(self, text: str) -> Dict:
        """
        Complete improved pipeline for question generation
        """
        # Step 1: Intelligent text chunking
        chunks = self.text_processor.intelligent_chunk_text(text)
        
        # Step 2: Process each chunk separately
        all_questions = {'mcq': [], 'short': [], 'long': []}
        
        for chunk in chunks:
            chunk_questions = self._process_single_chunk(chunk)
            
            # Merge chunk questions
            for q_type in chunk_questions:
                all_questions[q_type].extend(chunk_questions[q_type])
        
        # Step 3: Post-processing and validation
        validated_questions = self.validator.validate_and_clean_questions(all_questions)
        
        # Step 4: Final selection and balancing
        final_questions = self._select_best_questions(validated_questions)
        
        return final_questions
    
    def _process_single_chunk(self, chunk: Dict) -> Dict:
        """
        Process a single text chunk
        """
        content = chunk['content']
        
        # Enhanced entity extraction and filtering
        entities = self.ner_service.extract_entities(content)
        filtered_entities = self.ner_service.filter_relevant_entities(entities, content)
        conceptual_topics = self.ner_service.extract_conceptual_topics(content)
        
        # Skip if no relevant content
        if not filtered_entities and not conceptual_topics:
            return {'mcq': [], 'short': [], 'long': []}
        
        # Generate questions with improved prompts
        chunk_questions = {
            'mcq': self._generate_improved_mcq(content, filtered_entities, conceptual_topics),
            'short': self._generate_improved_short(content, conceptual_topics),
            'long': self._generate_improved_long(content, conceptual_topics)
        }
        
        return chunk_questions
    
    def _generate_improved_mcq(self, content: str, entities: List[str], 
                              topics: List[Dict]) -> List[Dict]:
        """
        Generate improved MCQ questions
        """
        # Use enhanced prompt
        enhanced_prompt = self._create_enhanced_mcq_prompt(content, entities, 3)
        
        # Get response from Gemini
        response = self.gemini_service.generate_content_with_prompt(enhanced_prompt)
        
        # Parse and validate response
        questions = self._parse_mcq_response(response)
        
        # Enhance distractors
        for question in questions:
            if 'options' in question and 'correct_answer' in question:
                correct_option = question['options'][question['correct_answer']]
                distractors = self.distractor_generator.generate_realistic_distractors(
                    question['question'], correct_option, content
                )
                
                # Replace generic distractors with better ones
                self._replace_weak_distractors(question, distractors)
        
        return questions
    
    def _select_best_questions(self, questions: Dict) -> Dict:
        """
        Select the best questions to meet requirements
        """
        final_questions = {'mcq': [], 'short': [], 'long': []}
        
        # Target counts
        target_counts = {'mcq': 10, 'short': 5, 'long': 5}
        
        for q_type, target_count in target_counts.items():
            available_questions = questions[q_type]
            
            # Sort by quality score
            scored_questions = []
            for q in available_questions:
                score = self._calculate_question_quality_score(q, q_type)
                scored_questions.append((score, q))
            
            # Sort by score (highest first)
            scored_questions.sort(reverse=True)
            
            # Select top questions
            selected = [q for score, q in scored_questions[:target_count]]
            final_questions[q_type] = selected
        
        return final_questions
    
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
        generic_terms = ['important', 'main', 'key', 'primary', 'basic']
        generic_count = sum(1 for term in generic_terms if term in q_text.lower())
        score -= generic_count * 0.1
        
        # MCQ-specific scoring
        if q_type == 'mcq':
            options = question.get('options', {})
            if len(options) == 4:
                score += 0.1
                
                # Check option diversity
                option_texts = list(options.values())
                avg_similarity = self._calculate_average_option_similarity(option_texts)
                score += (1 - avg_similarity) * 0.2
        
        # Explanation quality
        explanation = question.get('explanation', '')
        if explanation and len(explanation) > 20:
            score += 0.2
        
        return min(score, 1.0)
```

---

## 📊 **7. Implementation Checklist**

### **Immediate Fixes (High Priority)**

```python
# 1. Update your Gemini prompts
def update_prompts():
    """Replace current prompts with enhanced versions"""
    # Use the enhanced prompt templates above
    pass

# 2. Add entity filtering
def add_entity_filtering():
    """Filter out irrelevant entities before question generation"""
    # Implement EnhancedNERService
    pass

# 3. Implement text chunking
def add_text_chunking():
    """Process long texts in manageable chunks"""
    # Implement SmartTextProcessor
    pass

# 4. Add post-processing validation
def add_validation():
    """Validate and clean generated questions"""
    # Implement QuestionQualityValidator
    pass
```

### **Medium Priority Improvements**

```python
# 5. Enhanced distractor generation
def improve_distractors():
    """Generate better MCQ options"""
    # Implement DistractorGenerator
    pass

# 6. Quality scoring system
def add_quality_scoring():
    """Rank and select best questions"""
    # Implement quality scoring algorithm
    pass
```

---

## 🎯 **Expected Quality Improvements**

After implementing these fixes, you should see:

✅ **Specific, relevant questions** instead of generic placeholders  
✅ **Realistic MCQ options** that test actual understanding  
✅ **Better entity selection** focusing on important concepts  
✅ **Improved context handling** for long documents  
✅ **Higher content fidelity** with reduced hallucinations  
✅ **Consistent quality** through validation pipeline  
✅ **Duplicate-free output** with proper post-processing  

The key is implementing these improvements incrementally, starting with prompt engineering and entity filtering, then adding the other components.

---

**This comprehensive guide should significantly improve your question generation quality! 🚀**
