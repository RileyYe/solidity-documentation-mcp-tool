# main.py
from fastmcp import FastMCP
from pydantic import Field

from config import AppConfig
from manager import KnowledgeBaseManager
from strategies.embedding import LocalHuggingFaceEmbedding
from strategies.vector_store import MilvusStore

# 1. 组装依赖 (Dependency Injection)
config = AppConfig()
embedder = LocalHuggingFaceEmbedding(config.embedding_model, config.embedding_dim)
vector_store = MilvusStore(config.db_file, config.collection_name)

# 2. 初始化管理器
kb_manager = KnowledgeBaseManager(config, embedder, vector_store)

# 3. 启动检查 (Sync)
kb_manager.sync()

# 4. MCP 工具定义
mcp = FastMCP(name="SolidityKnowledgeBase")

@mcp.tool
def fuzzy_search(query: str = Field(description="Your query regarding Solidity"), limit: int = 3) -> str:
    """Performs a semantic vector search on the Solidity documentation."""
    return kb_manager.semantic_search(query, limit)

@mcp.tool
def get_doc_by_id(doc_id: str = Field(description="The filename of the document (e.g., 10.md).")) -> str:
    """Retrieves the full content of a specific document by its ID."""
    return kb_manager.get_document_content(doc_id)

if __name__ == "__main__":
    mcp.run()