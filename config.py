from dataclasses import dataclass

@dataclass
class AppConfig:
    segments_dir: str = "./segments"
    db_file: str = "./milvus_solidity_docs.db"
    hash_file: str = "./milvus_solidity_docs.lock"
    collection_name: str = "solidity_docs"
    embedding_model: str = "BAAI/bge-m3"
    embedding_dim: int = 1024