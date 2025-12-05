# manager.py
import os
import glob
import json
from typing import List, Dict

from config import AppConfig
from interfaces import EmbeddingStrategy, VectorStoreStrategy
from utils import FileHandler

class KnowledgeBaseManager:
    """
    外观模式 (Facade)：
    协调配置、数据库、Embedding和文件系统，对外提供统一接口。
    """
    def __init__(self, config: AppConfig, embedder: EmbeddingStrategy, store: VectorStoreStrategy):
        self.config = config
        self.embedder = embedder
        self.store = store

    def _process_documents(self) -> List[Dict]:
        """读取文件并转换为向量数据"""
        data_rows = []
        files = glob.glob(os.path.join(self.config.segments_dir, "*.md"))
        print(f"正在处理 {len(files)} 个文档...")
        
        for index, file_path in enumerate(files):
            try:
                content, metadata = FileHandler.read_markdown(file_path)
                file_name = os.path.basename(file_path)
                text_to_embed = f"{metadata.get('breadcrumb', '')}\n{content}"
                
                vector = self.embedder.encode(text_to_embed)

                data_rows.append({
                    "vector": vector,
                    "doc_id": file_name,
                    "text": content[:500], # Preview
                    "breadcrumb": metadata.get("breadcrumb", ""),
                    "full_metadata": metadata
                })
                
                if (index + 1) % 10 == 0:
                    print(f"已处理 {index + 1}/{len(files)}...")
            except Exception as e:
                print(f"Error processing {file_path}: {e}")
        return data_rows

    def sync(self):
        """同步逻辑：检查变更并决定是否重建索引"""
        if not os.path.exists(self.config.segments_dir):
            print(f"错误：目录 {self.config.segments_dir} 不存在。")
            return

        current_hash = FileHandler.calculate_directory_hash(self.config.segments_dir)
        stored_hash = ""
        if os.path.exists(self.config.hash_file):
            with open(self.config.hash_file, 'r') as f:
                stored_hash = f.read().strip()

        db_exists = self.store.exists()

        if current_hash == stored_hash and db_exists:
            print(f"✅ 数据未发生变化 (Hash: {current_hash[:8]})，跳过重建。")
        else:
            print(f"🔄 检测到变更或初始化 (Old: {stored_hash[:8]} -> New: {current_hash[:8]})")
            self.store.init_collection(self.embedder.get_dimension())
            data = self._process_documents()
            self.store.insert(data)
            
            with open(self.config.hash_file, 'w') as f:
                f.write(current_hash)
            print("✅ 索引更新完成。")

    def semantic_search(self, query: str, limit: int = 3) -> str:
        try:
            query_vector = self.embedder.encode(query)
            results = self.store.search(query_vector, limit)
            
            output = []
            for match in results:
                entity = match["entity"]
                output.append({
                    "doc_id": entity["doc_id"],
                    "score": round(match["distance"], 4),
                    "path": entity["breadcrumb"],
                    "preview": entity["text"][:100] + "..."
                })
            return json.dumps(output, indent=2, ensure_ascii=False)
        except Exception as e:
            return f"Search error: {str(e)}"

    def get_document_content(self, doc_id: str) -> str:
        file_path = os.path.join(self.config.segments_dir, doc_id)
        if not os.path.exists(file_path):
            return f"Error: Document ID '{doc_id}' not found."
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            return f"Error reading file: {str(e)}"