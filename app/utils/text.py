"""
Text processing utilities
"""
import re
from typing import List
from datetime import datetime


def safe_trim(text: str, max_chars: int) -> str:
    """
    Safely trim text to max characters without breaking words
    
    Args:
        text: Text to trim
        max_chars: Maximum number of characters
        
    Returns:
        Trimmed text with ellipsis if truncated
    """
    if len(text) <= max_chars:
        return text
    
    # Try to find a space before max_chars
    trimmed = text[:max_chars]
    last_space = trimmed.rfind(' ')
    
    if last_space > max_chars * 0.8:  # If space is in last 20%
        return trimmed[:last_space] + "..."
    else:
        return trimmed + "..."


def now_iso() -> str:
    """
    Get current timestamp in ISO format
    
    Returns:
        ISO 8601 formatted timestamp string
    """
    return datetime.now().isoformat()


def clean_text(text: str) -> str:
    """Clean and normalize text"""
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove leading/trailing whitespace
    text = text.strip()
    return text


def truncate_text(text: str, max_length: int = 200, suffix: str = "...") -> str:
    """Truncate text to max length"""
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def extract_sentences(text: str) -> List[str]:
    """Extract sentences from text"""
    # Simple sentence splitting
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    return sentences


def count_words(text: str) -> int:
    """Count words in text"""
    words = text.split()
    return len(words)


def highlight_keywords(text: str, keywords: List[str]) -> str:
    """Highlight keywords in text (for UI display)"""
    highlighted = text
    for keyword in keywords:
        pattern = re.compile(re.escape(keyword), re.IGNORECASE)
        highlighted = pattern.sub(f"**{keyword}**", highlighted)
    return highlighted


def format_debate_message(agent_role: str, content: str, timestamp: str = None) -> str:
    """Format a debate message for display"""
    header = f"### {agent_role}"
    if timestamp:
        header += f" - {timestamp}"
    
    return f"{header}\n\n{content}\n\n---"


def parse_judgment(response: str) -> tuple[str, str]:
    """
    Parse judge response into answer and reasoning
    
    Returns:
        tuple: (answer, reasoning)
    """
    answer = ""
    reasoning = ""
    
    if "ANSWER:" in response and "REASONING:" in response:
        parts = response.split("REASONING:")
        answer = parts[0].replace("ANSWER:", "").strip()
        reasoning = parts[1].strip()
    else:
        answer = response
        reasoning = "No explicit reasoning provided"
    
    return answer, reasoning
