"""Base repository pattern for common CRUD operations."""
from typing import List, Optional, Type, TypeVar
from app.extensions import db

T = TypeVar('T', bound=db.Model)


class BaseRepository:
    """Base repository with common database operations."""
    
    def __init__(self, model: Type[T]):
        """
        Initialize repository with model class.
        
        Args:
            model: SQLAlchemy model class
        """
        self.model = model
    
    def get_by_id(self, id: int) -> Optional[T]:
        """Get entity by ID."""
        return self.model.query.get(id)
    
    def get_all(self) -> List[T]:
        """Get all entities."""
        return self.model.query.all()
    
    def create(self, **kwargs) -> T:
        """
        Create new entity.
        
        Args:
            **kwargs: Entity attributes
            
        Returns:
            Created entity
        """
        entity = self.model(**kwargs)
        db.session.add(entity)
        db.session.commit()
        return entity
    
    def update(self, entity: T, **kwargs) -> T:
        """
        Update entity attributes.
        
        Args:
            entity: Entity to update
            **kwargs: Attributes to update
            
        Returns:
            Updated entity
        """
        for key, value in kwargs.items():
            if hasattr(entity, key):
                setattr(entity, key, value)
        db.session.commit()
        return entity
    
    def delete(self, entity: T) -> bool:
        """
        Delete entity.
        
        Args:
            entity: Entity to delete
            
        Returns:
            True if successful
        """
        try:
            db.session.delete(entity)
            db.session.commit()
            return True
        except Exception:
            db.session.rollback()
            return False
    
    def save(self, entity: T) -> T:
        """
        Save entity (add to session and commit).
        
        Args:
            entity: Entity to save
            
        Returns:
            Saved entity
        """
        db.session.add(entity)
        db.session.commit()
        return entity
    
    def commit(self):
        """Commit current transaction."""
        db.session.commit()
    
    def rollback(self):
        """Rollback current transaction."""
        db.session.rollback()
