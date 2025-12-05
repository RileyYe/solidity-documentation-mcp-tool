# utils.py
import os
import glob
import hashlib
import frontmatter

class FileHandler:
    """处理文件读取和哈希计算的辅助类"""
    
    @staticmethod
    def calculate_directory_hash(directory: str) -> str:
        if not os.path.exists(directory):
            return ""
        
        files = sorted(glob.glob(os.path.join(directory, "*.md")))
        md5_hash = hashlib.md5()
        
        for filepath in files:
            md5_hash.update(os.path.basename(filepath).encode('utf-8'))
            try:
                with open(filepath, "rb") as f:
                    for chunk in iter(lambda: f.read(4096), b""):
                        md5_hash.update(chunk)
            except Exception as e:
                print(f"Warning: Could not hash file {filepath}: {e}")
        return md5_hash.hexdigest()

    @staticmethod
    def read_markdown(file_path: str) -> tuple[str, dict]:
        post = frontmatter.load(file_path)
        return post.content, post.metadata