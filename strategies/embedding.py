# strategies/embedding.py
from typing import List
from sentence_transformers import SentenceTransformer
from interfaces import EmbeddingStrategy

class LocalHuggingFaceEmbedding(EmbeddingStrategy):
    """具体的本地 Embedding 实现"""
    def __init__(self, model_name: str, dim: int):
        print(f"正在加载 Embedding 模型: {model_name}...")
        self.model = SentenceTransformer(model_name)
        self._dim = dim

    def get_dimension(self) -> int:
        return self._dim

    def encode(self, text: str) -> List[float]:
        return self.model.encode(text).tolist()