"""Config repository for system configuration."""
from typing import Optional
from app.models import ConfigModel
from app.repositories.base import BaseRepository


class ConfigRepository(BaseRepository):
    """Repository for ConfigModel."""
    
    def __init__(self):
        super().__init__(ConfigModel)
    
    def get_value(self, key: str, default: str = None) -> Optional[str]:
        """
        Get configuration value by key.
        
        Args:
            key: Configuration key
            default: Default value if not found
            
        Returns:
            Configuration value or default
        """
        config = ConfigModel.query.get(key)
        return config.value if config else default
    
    def set_value(self, key: str, value: str) -> ConfigModel:
        """
        Set configuration value.
        
        Args:
            key: Configuration key
            value: Configuration value
            
        Returns:
            Config entry
        """
        config = ConfigModel.query.get(key)
        
        if config:
            config.value = value
            self.commit()
        else:
            config = ConfigModel(key=key, value=value)
            self.save(config)
        
        return config
    
    def delete_key(self, key: str) -> bool:
        """
        Delete configuration key.
        
        Args:
            key: Configuration key to delete
            
        Returns:
            True if deleted, False if not found
        """
        config = ConfigModel.query.get(key)
        
        if config:
            return self.delete(config)
        
        return False
    
    def get_all_config(self) -> dict:
        """
        Get all configuration as dictionary.
        
        Returns:
            Dictionary of all config key-value pairs
        """
        configs = self.get_all()
        return {config.key: config.value for config in configs}
