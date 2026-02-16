"""AI service for Groq integration."""
import requests
import logging
from typing import Optional
from flask import current_app

logger = logging.getLogger(__name__)


class AIService:
    """Groq AI service for generating contextual responses."""
    
    SYSTEM_PROMPT = """You are a helpful tech support assistant for an IT services company.

Guidelines:
- Keep responses concise (2-3 sentences maximum)
- Be friendly and professional
- For password resets: ask for email and ticket will be created
- For technical issues: gather basic info (OS, error message)
- For pricing: politely redirect to sales team
- Never make promises about resolution time
- Always thank the customer for reaching out

Example responses:
"I'd be happy to help with that! Could you share your email address and I'll create a password reset ticket for you?"
"Thanks for reporting this issue. What operating system are you using, and what error message are you seeing?"
"For pricing information, please contact our sales team at {business_email} or call {business_phone}."
"""
    
    def __init__(self):
        self.api_key = current_app.config.get('GROQ_API_KEY')
        self.model = current_app.config.get('GROQ_MODEL', 'llama-3.3-70b-versatile')
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.max_tokens = current_app.config.get('GROQ_MAX_TOKENS', 150)
        self.temperature = current_app.config.get('GROQ_TEMPERATURE', 0.7)
        
        # Business info for personalized responses
        self.business_name = current_app.config.get('BUSINESS_NAME', 'Tech Support Services')
        self.business_email = current_app.config.get('BUSINESS_EMAIL', 'sales@company.com')
        self.business_phone = current_app.config.get('BUSINESS_PHONE', '1-800-XXX-XXXX')
    
    def generate_response(self, message: str, context: list = None) -> Optional[str]:
        """
        Generate AI response using Groq API.
        
        Args:
            message: User message
            context: Optional conversation context (list of previous messages)
            
        Returns:
            AI-generated response or None if failed
        """
        if not self.api_key:
            logger.error("Groq API key not configured")
            return self._get_fallback_response()
        
        try:
            # Format system prompt with business info
            system_prompt = self.SYSTEM_PROMPT.format(
                business_email=self.business_email,
                business_phone=self.business_phone
            )
            
            # Build messages for Groq (OpenAI-compatible format)
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ]
            
            # Prepare request headers
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # Prepare request payload (OpenAI-compatible format)
            payload = {
                "model": self.model,
                "messages": messages,
                "max_tokens": self.max_tokens,
                "temperature": self.temperature,
                "top_p": 0.95
            }
            
            logger.info(f"Calling Groq API ({self.model}) for message: {message[:50]}...")
            
            # Make API call with timeout
            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            response.raise_for_status()
            
            # Parse response (OpenAI-compatible format)
            result = response.json()
            
            if 'choices' in result and len(result['choices']) > 0:
                ai_response = result['choices'][0]['message']['content'].strip()
                
                if ai_response:
                    logger.info(f"AI response generated: {ai_response[:50]}...")
                    return ai_response
            
            logger.warning("Empty response from Groq API")
            return self._get_fallback_response()
            
        except requests.exceptions.Timeout:
            logger.error("Groq API timeout")
            return self._get_fallback_response()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Groq API error: {str(e)}")
            # Log response body for debugging
            try:
                error_detail = e.response.json() if e.response else "No response body"
                logger.error(f"Error details: {error_detail}")
            except:
                pass
            return self._get_fallback_response()
            
        except Exception as e:
            logger.error(f"Unexpected error in AI service: {str(e)}")
            return self._get_fallback_response()
    
    def _get_fallback_response(self) -> str:
        """
        Get fallback response when AI fails.
        
        Returns:
            Generic fallback message
        """
        return (
            f"Thanks for contacting {self.business_name}! "
            f"We've received your message and our team will get back to you shortly. "
            f"For urgent matters, please call {self.business_phone}."
        )