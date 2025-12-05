# interfaces.py
from abc import ABC, abstractmethod
from typing import List, Dict

class EmbeddingStrategy(ABC):
    """Embedding 生成策略接口"""
    @abstractmethod
    def get_dimension(self) -> int:
        pass

    @abstractmethod
    def encode(self, text: str) -> List[float]:
        pass

class VectorStoreStrategy(ABC):
    """向量数据库操作策略接口"""
    @abstractmethod
    def init_collection(self, dim: int):
        pass

    @abstractmethod
    def insert(self, data: List[Dict]):
        pass

    @abstractmethod
    def search(self, vector: List[float], limit: int) -> List[Dict]:
        pass
    
    @abstractmethod
    def exists(self) -> bool:
        pass