import hashlib
import json
from typing import Dict, Optional

class ResponseCache:
    def __init__(self):
        self.cache: Dict[str, str] = {}
    
    def _get_cache_key(self, question: str) -> str:
        """Generate a cache key from the question"""
        return hashlib.md5(question.encode()).hexdigest()
    
    def get(self, question: str) -> Optional[str]:
        """Get cached response for a question"""
        key = self._get_cache_key(question)
        return self.cache.get(key)
    
    def set(self, question: str, response: str):
        """Cache a response for a question"""
        key = self._get_cache_key(question)
        self.cache[key] = response
    
    def clear(self):
        """Clear all cached responses"""
        self.cache.clear()

# Global cache instance
cache = ResponseCache()
