"""Response engine with hybrid keyword + AI logic."""
import logging
from typing import Tuple
from app.services.keyword_matcher import KeywordMatcherService
from app.services.ai_service import AIService
from app.models import AICache
from app.extensions import db
from app.utils import hash_message

logger = logging.getLogger(__name__)


class ResponseEngine:
    """
    Hybrid response engine combining keyword matching and AI.
    
    Workflow:
    1. Normalize message
    2. Check keyword matcher for template match
    3. If match found → return template response
    4. If no match → check AI cache (MD5 hash lookup)
    5. If cached → return cached AI response
    6. If not cached → call HuggingFace API
    7. Save AI response to cache for future use
    8. Return AI-generated response
    """
    
    def __init__(self):
        self.keyword_matcher = KeywordMatcherService()
        self.ai_service = AIService()
    
    def generate_response(self, message: str) -> Tuple[str, str, str]:
        """
        Generate response using hybrid approach.
        
        Args:
            message: User message
            
        Returns:
            Tuple of (response_text, response_type, model_used)
            response_type: 'keyword' | 'ai' | 'ai_cached'
            model_used: Template name or AI model name
        """
        logger.info(f"Generating response for: {message[:50]}...")
        
        # Step 1 & 2: Try keyword matching first (fastest)
        keyword_match = self.keyword_matcher.find_match(message)
        
        if keyword_match:
            response_text, template_name = keyword_match
            logger.info(f"Using keyword template: {template_name}")
            return (response_text, 'keyword', template_name)
        
        # Step 3 & 4: Check AI cache
        message_hash = hash_message(message)
        cached_response = self._get_cached_response(message_hash)
        
        if cached_response:
            logger.info(f"Using cached AI response (hash: {message_hash})")
            return (cached_response['response'], 'ai_cached', cached_response['model'])
        
        # Step 5 & 6: Generate new AI response
        logger.info("No cache found, calling AI service...")
        ai_response = self.ai_service.generate_response(message)
        
        if ai_response:
            # Step 7: Cache the response
            self._cache_response(message_hash, ai_response, self.ai_service.model)
            logger.info("AI response generated and cached")
            return (ai_response, 'ai', self.ai_service.model)
        
        # Fallback (should rarely happen as AI service has its own fallback)
        fallback = "Thanks for your message! Our team will get back to you soon."
        return (fallback, 'fallback', 'none')
    
    def _get_cached_response(self, message_hash: str) -> dict:
        """
        Get cached AI response.
        
        Args:
            message_hash: MD5 hash of normalized message
            
        Returns:
            Dictionary with response and model, or None if not found
        """
        cache_entry = AICache.query.filter_by(message_hash=message_hash).first()
        
        if cache_entry:
            # Increment hit count
            cache_entry.hit_count += 1
            db.session.commit()
            
            return {
                'response': cache_entry.response_text,
                'model': cache_entry.model_used or 'unknown'
            }
        
        return None
    
    def _cache_response(self, message_hash: str, response_text: str, model_used: str):
        """
        Cache AI response for future use.
        
        Args:
            message_hash: MD5 hash of normalized message
            response_text: AI-generated response
            model_used: AI model used
        """
        try:
            # Check if already exists (race condition protection)
            existing = AICache.query.filter_by(message_hash=message_hash).first()
            
            if not existing:
                cache_entry = AICache(
                    message_hash=message_hash,
                    response_text=response_text,
                    model_used=model_used,
                    hit_count=1
                )
                db.session.add(cache_entry)
                db.session.commit()
                logger.info(f"Response cached with hash: {message_hash}")
            else:
                logger.info(f"Response already cached: {message_hash}")
                
        except Exception as e:
            logger.error(f"Failed to cache response: {str(e)}")
            db.session.rollback()
    
    def get_cache_stats(self) -> dict:
        """
        Get AI cache statistics.
        
        Returns:
            Dictionary with cache stats
        """
        total_entries = AICache.query.count()
        total_hits = db.session.query(db.func.sum(AICache.hit_count)).scalar() or 0
        
        return {
            'total_cached_responses': total_entries,
            'total_cache_hits': total_hits,
            'average_hits_per_entry': round(total_hits / total_entries, 2) if total_entries > 0 else 0,
            'cache_hit_rate': f"{round((total_hits - total_entries) / total_hits * 100, 1)}%" if total_hits > 0 else "0%"
        }
