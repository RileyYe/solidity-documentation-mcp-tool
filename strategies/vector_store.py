# strategies/vector_store.py
from typing import List, Dict
from pymilvus import MilvusClient
from interfaces import VectorStoreStrategy

class MilvusStore(VectorStoreStrategy):
    """具体的 Milvus 数据库实现"""
    def __init__(self, db_file: str, collection_name: str):
        self.client = MilvusClient(db_file)
        self.collection_name = collection_name

    def exists(self) -> bool:
        return bool(self.client.has_collection(self.collection_name))

    def init_collection(self, dim: int):
        if self.exists():
            print(f"删除旧集合 {self.collection_name}...")
            self.client.drop_collection(self.collection_name)
        
        print(f"创建 Milvus 集合 (Dim: {dim})...")
        self.client.create_collection(
            collection_name=self.collection_name,
            dimension=dim,
            auto_id=True,
            enable_dynamic_field=True
        )

    def insert(self, data: List[Dict]):
        if data:
            self.client.insert(collection_name=self.collection_name, data=data)
            print(f"成功插入 {len(data)} 条数据。")

    def search(self, vector: List[float], limit: int) -> List[Dict]:
        results = self.client.search(
            collection_name=self.collection_name,
            data=[vector],
            limit=limit,
            output_fields=["doc_id", "breadcrumb", "text"]
        )
        return results[0] if results else []