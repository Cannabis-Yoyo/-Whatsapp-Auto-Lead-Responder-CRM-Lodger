"""Helper utility functions."""
import hashlib
import re


def normalize_message(message):
    """
    Normalize message for consistent processing.
    
    Args:
        message (str): Raw message text
        
    Returns:
        str: Normalized message (lowercase, trimmed, single spaces)
    """
    if not message:
        return ""
    
    # Convert to lowercase
    normalized = message.lower()
    
    # Remove extra whitespace
    normalized = ' '.join(normalized.split())
    
    # Remove special characters (optional, uncomment if needed)
    # normalized = re.sub(r'[^\w\s]', '', normalized)
    
    return normalized.strip()


def hash_message(message):
    """
    Create MD5 hash of normalized message for cache lookup.
    
    Args:
        message (str): Message text
        
    Returns:
        str: MD5 hash (32 characters)
    """
    normalized = normalize_message(message)
    return hashlib.md5(normalized.encode('utf-8')).hexdigest()


def format_phone_number(phone):
    """
    Format phone number to consistent format.
    
    Args:
        phone (str): Phone number
        
    Returns:
        str: Formatted phone number
    """
    if not phone:
        return ""
    
    # Remove 'whatsapp:' prefix if present
    phone = phone.replace('whatsapp:', '').strip()
    
    # Remove all non-digit characters except +
    phone = re.sub(r'[^\d+]', '', phone)
    
    return phone


def truncate_text(text, max_length=100):
    """
    Truncate text to max length with ellipsis.
    
    Args:
        text (str): Text to truncate
        max_length (int): Maximum length
        
    Returns:
        str: Truncated text
    """
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length-3] + "..."


def is_valid_phone(phone):
    """
    Validate phone number format.
    
    Args:
        phone (str): Phone number
        
    Returns:
        bool: True if valid format
    """
    if not phone:
        return False
    
    # Remove whatsapp: prefix
    phone = phone.replace('whatsapp:', '').strip()
    
    # Check if it matches international format
    pattern = r'^\+?\d{10,15}$'
    return bool(re.match(pattern, phone))
