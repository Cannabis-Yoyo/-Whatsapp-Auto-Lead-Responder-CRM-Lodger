"""Keyword matcher service for fast template-based responses."""
from typing import Optional, Tuple
from app.repositories import TemplateRepository
from app.utils import normalize_message
import logging

logger = logging.getLogger(__name__)


class KeywordMatcherService:
    """Fast keyword matching service for template responses."""
    
    def __init__(self):
        self.template_repo = TemplateRepository()
    
    def find_match(self, message: str) -> Optional[Tuple[str, str]]:
        """
        Find matching template for message.
        
        Workflow:
        1. Load all active templates ordered by priority
        2. For each template, check if ANY keyword matches message
        3. Use case-insensitive substring matching
        4. Return first match (highest priority)
        5. Increment template use_count for analytics
        
        Args:
            message: User message
            
        Returns:
            Tuple of (response_text, template_name) if match found, None otherwise
        """
        # Normalize message for matching
        normalized_msg = normalize_message(message)
        
        if not normalized_msg:
            return None
        
        logger.info(f"Searching keyword match for: {normalized_msg[:50]}...")
        
        # Get all active templates (already ordered by priority)
        templates = self.template_repo.get_active_templates()
        
        # Check each template
        for template in templates:
            keywords = template.get_keywords()
            
            # Check if any keyword matches
            for keyword in keywords:
                keyword_normalized = normalize_message(keyword)
                
                if keyword_normalized in normalized_msg:
                    logger.info(f"Keyword match found: '{keyword}' in template '{template.name}'")
                    
                    # Increment use count for analytics
                    self.template_repo.increment_use_count(template)
                    
                    return (template.response_text, template.name)
        
        logger.info("No keyword match found")
        return None
    
    def get_template_stats(self) -> dict:
        """
        Get template usage statistics.
        
        Returns:
            Dictionary with template stats
        """
        templates = self.template_repo.get_all()
        active_count = sum(1 for t in templates if t.is_active)
        
        return {
            'total_templates': len(templates),
            'active_templates': active_count,
            'inactive_templates': len(templates) - active_count,
            'most_used': [
                {
                    'name': t.name,
                    'use_count': t.use_count,
                    'keywords': t.get_keywords()[:3]  # First 3 keywords
                }
                for t in self.template_repo.get_most_used(5)
            ]
        }
