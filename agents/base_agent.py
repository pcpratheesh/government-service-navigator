"""Base agent class to replace google-adk functionality"""

class LlmAgent:
    """Base class for LLM-powered agents"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.memory = {}
    
    def store_memory(self, key: str, data: dict):
        self.memory[key] = data
    
    def retrieve_memory(self, key: str):
        return self.memory.get(key)

class MemoryBank:
    """Simple memory storage"""
    
    def __init__(self):
        self._storage = {}
    
    def store(self, key: str, data: dict):
        self._storage[key] = data
    
    def retrieve(self, key: str):
        return self._storage.get(key)

class InMemorySessionService:
    """Simple session management"""
    
    def __init__(self):
        self._sessions = {}
    
    def create_session(self, session_id: str):
        self._sessions[session_id] = {}
    
    def get_session(self, session_id: str):
        return self._sessions.get(session_id, {})