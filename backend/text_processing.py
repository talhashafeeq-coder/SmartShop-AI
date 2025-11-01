"""Text processing utilities"""

import re
from typing import List
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

# Download required NLTK data (will be handled in setup)
# Wrap in try-except to handle any NLTK data issues gracefully
try:
    nltk.data.find('tokenizers/punkt')
except:
    pass  # Will be downloaded during setup or use fallback

try:
    nltk.data.find('corpora/stopwords')
except:
    pass

try:
    nltk.data.find('corpora/wordnet')
except:
    pass


def clean_text(text: str) -> str:
    """Clean and normalize text"""
    if not text or not isinstance(text, str):
        return ""
    
    # Convert to lowercase
    text = text.lower()
    
    # Remove URLs
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
    
    # Remove email addresses
    text = re.sub(r'\S+@\S+', '', text)
    
    # Remove special characters but keep spaces
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
    
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    return text


def tokenize_text(text: str) -> List[str]:
    """Tokenize text into words"""
    try:
        tokens = word_tokenize(text)
        return tokens
    except:
        # Fallback to simple split if NLTK fails
        return text.split()


def remove_stopwords(tokens: List[str]) -> List[str]:
    """Remove stopwords from token list"""
    try:
        stop_words = set(stopwords.words('english'))
        return [token for token in tokens if token not in stop_words and len(token) > 2]
    except:
        # Fallback to basic stopwords
        basic_stopwords = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
                          'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
                          'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
                          'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those'}
        return [token for token in basic_stopwords and len(token) > 2]


def lemmatize_tokens(tokens: List[str]) -> List[str]:
    """Lemmatize tokens"""
    try:
        lemmatizer = WordNetLemmatizer()
        return [lemmatizer.lemmatize(token) for token in tokens]
    except:
        # Return tokens as-is if lemmatization fails
        return tokens


def preprocess_text(text: str, remove_stops: bool = True, lemmatize: bool = True) -> str:
    """Complete text preprocessing pipeline"""
    # Clean text
    text = clean_text(text)
    
    # Tokenize
    tokens = tokenize_text(text)
    
    # Remove stopwords
    if remove_stops:
        tokens = remove_stopwords(tokens)
    
    # Lemmatize
    if lemmatize:
        tokens = lemmatize_tokens(tokens)
    
    return ' '.join(tokens)


def extract_keywords(text: str, top_n: int = 10) -> List[str]:
    """Extract keywords from text"""
    # Preprocess
    processed = preprocess_text(text)
    tokens = processed.split()
    
    # Count frequency
    from collections import Counter
    word_freq = Counter(tokens)
    
    # Get top N keywords
    keywords = [word for word, _ in word_freq.most_common(top_n)]
    
    return keywords


