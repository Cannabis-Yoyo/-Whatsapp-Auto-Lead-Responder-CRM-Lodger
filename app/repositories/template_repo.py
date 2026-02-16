"""Template repository for response templates."""
from typing import List, Optional
from app.models import ResponseTemplate
from app.repositories.base import BaseRepository


class TemplateRepository(BaseRepository):
    """Repository for ResponseTemplate model."""
    
    def __init__(self):
        super().__init__(ResponseTemplate)
    
    def get_active_templates(self) -> List[ResponseTemplate]:
        """
        Get all active templates ordered by priority.
        
        Returns:
            List of active templates (highest priority first)
        """
        return ResponseTemplate.query.filter_by(
            is_active=True
        ).order_by(
            ResponseTemplate.priority.desc()
        ).all()
    
    def get_by_name(self, name: str) -> Optional[ResponseTemplate]:
        """
        Get template by name.
        
        Args:
            name: Template name
            
        Returns:
            Template if found, None otherwise
        """
        return ResponseTemplate.query.filter_by(name=name).first()
    
    def increment_use_count(self, template: ResponseTemplate) -> ResponseTemplate:
        """
        Increment template use count for analytics.
        
        Args:
            template: Template to update
            
        Returns:
            Updated template
        """
        template.use_count += 1
        self.commit()
        return template
    
    def get_most_used(self, limit: int = 10) -> List[ResponseTemplate]:
        """
        Get most frequently used templates.
        
        Args:
            limit: Number of templates to return
            
        Returns:
            List of templates ordered by use count
        """
        return ResponseTemplate.query.order_by(
            ResponseTemplate.use_count.desc()
        ).limit(limit).all()
    
    def toggle_active(self, template: ResponseTemplate) -> ResponseTemplate:
        """
        Toggle template active status.
        
        Args:
            template: Template to toggle
            
        Returns:
            Updated template
        """
        template.is_active = not template.is_active
        self.commit()
        return template
    
    def create_template(
        self, 
        name: str, 
        keywords: List[str], 
        response_text: str,
        priority: int = 0
    ) -> ResponseTemplate:
        """
        Create a new template.
        
        Args:
            name: Template name
            keywords: List of keywords
            response_text: Response text
            priority: Priority (higher = checked first)
            
        Returns:
            Created template
        """
        template = ResponseTemplate(
            name=name,
            response_text=response_text,
            priority=priority,
            is_active=True,
            use_count=0
        )
        template.set_keywords(keywords)
        return self.save(template)
