import os
import uuid
import json
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

UPLOAD_DIR = "uploads"
METADATA_FILE = "uploads/.metadata.json"
MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_DOCUMENTS = 100

class DocumentService:
    def __init__(self):
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        self.documents_db: Dict[str, Dict[str, Any]] = {}
        self.document_count = 0
        self._load_metadata()

    def _load_metadata(self):
        if os.path.exists(METADATA_FILE):
            try:
                with open(METADATA_FILE, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
                
                needs_save = False
                
                for doc_id, doc_data in list(metadata.items()):
                    if os.path.exists(doc_data.get('filepath', '')):
                        doc_data['retriever'] = None
                        doc_data['docs'] = None
                        self.documents_db[doc_id] = doc_data
                        self.document_count += 1
                        logger.info(f"Loaded document from metadata: {doc_id}")
                    else:
                        logger.warning(f"Document file not found, removing from metadata: {doc_data.get('filepath')}")
                        del metadata[doc_id]
                        needs_save = True
                
                if needs_save:
                    with open(METADATA_FILE, 'w', encoding='utf-8') as f:
                        json.dump(metadata, f, ensure_ascii=False, indent=2)
                    logger.info("Cleaned up missing document entries from metadata")
                
                logger.info(f"Loaded {self.document_count} documents from metadata")
            except Exception as e:
                logger.error(f"Error loading metadata: {e}")
                self._scan_uploads_folder()
        else:
            self._scan_uploads_folder()

    def _scan_uploads_folder(self):
        try:
            files = [f for f in os.listdir(UPLOAD_DIR) if os.path.isfile(os.path.join(UPLOAD_DIR, f))]
            
            for filename in files:
                file_ext = os.path.splitext(filename)[1].lower()
                if file_ext not in ['.pdf', '.txt', '.md', '.json']:
                    continue
                
                file_id = os.path.splitext(filename)[0]
                filepath = os.path.join(UPLOAD_DIR, filename)
                
                display_name = self._extract_original_filename(filename)
                
                self.documents_db[file_id] = {
                    'id': file_id,
                    'filename': display_name,
                    'filepath': filepath,
                    'status': 'ready',
                    'retriever': None,
                    'docs': None,
                    'summary': None,
                    'key_info': None
                }
                self.document_count += 1
                logger.info(f"Scanned document: {file_id} -> {display_name}")
            
            if self.document_count > 0:
                self._save_metadata()
            
            logger.info(f"Scanned {self.document_count} documents from uploads folder")
        except Exception as e:
            logger.error(f"Error scanning uploads folder: {e}")

    def _extract_original_filename(self, filename):
        """从文件名中提取原始文件名或生成友好名称"""
        file_ext = os.path.splitext(filename)[1].lower()
        
        friendly_names = {
            '.pdf': '文档',
            '.txt': '文本文件',
            '.md': 'Markdown文档',
            '.json': '数据文件'
        }
        
        if '-' in filename and len(filename) > 32:
            base_name = filename[:32] + '...' + file_ext
        else:
            base_name = filename
        
        friendly_name = friendly_names.get(file_ext, '文件')
        
        return f"{friendly_name}_{base_name}"

    def _save_metadata(self):
        try:
            metadata = {}
            for doc_id, doc_data in self.documents_db.items():
                metadata[doc_id] = {
                    'id': doc_data['id'],
                    'filename': doc_data['filename'],
                    'filepath': doc_data['filepath'],
                    'status': doc_data['status'],
                    'summary': doc_data.get('summary'),
                    'key_info': doc_data.get('key_info')
                }
            
            with open(METADATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, ensure_ascii=False, indent=2)
            
            logger.info("Metadata saved successfully")
        except Exception as e:
            logger.error(f"Error saving metadata: {e}")

    def validate_file_path(self, filepath: str) -> bool:
        """验证文件路径安全，防止路径遍历攻击"""
        abs_upload_dir = os.path.abspath(UPLOAD_DIR)
        abs_filepath = os.path.abspath(filepath)
        return abs_filepath.startswith(abs_upload_dir)

    def validate_file_size(self, content: bytes) -> bool:
        """验证文件大小"""
        return len(content) <= MAX_FILE_SIZE

    def validate_file_extension(self, filename: str) -> bool:
        """验证文件扩展名"""
        allowed_extensions = ['.pdf', '.txt', '.md', '.json']
        file_ext = os.path.splitext(filename)[1].lower()
        return file_ext in allowed_extensions

    def check_document_limit(self) -> bool:
        """检查是否达到文档数量限制"""
        return self.document_count >= MAX_DOCUMENTS

    def get_allowed_extensions(self) -> list:
        """获取允许的文件扩展名列表"""
        return ['.pdf', '.txt', '.md', '.json']

    def get_max_file_size_mb(self) -> int:
        """获取最大文件大小（MB）"""
        return MAX_FILE_SIZE // (1024 * 1024)

    def get_max_documents(self) -> int:
        """获取最大文档数量"""
        return MAX_DOCUMENTS

    async def process_upload(self, filename: str, content: bytes) -> Dict[str, Any]:
        """处理文档上传"""
        from src.utils import load_documents, split_documents, create_vectorstore, create_retriever

        if not filename:
            raise ValueError("No filename provided")

        if self.check_document_limit():
            raise ValueError(f"Maximum document limit ({MAX_DOCUMENTS}) reached")

        if not self.validate_file_extension(filename):
            allowed = ', '.join(self.get_allowed_extensions())
            raise ValueError(f"Unsupported file type. Allowed: {allowed}")

        if not self.validate_file_size(content):
            max_size = self.get_max_file_size_mb()
            raise ValueError(f"File too large. Maximum size: {max_size}MB")

        file_id = str(uuid.uuid4())
        file_ext = os.path.splitext(filename)[1].lower()
        safe_filename = f"{file_id}{file_ext}"
        filepath = os.path.join(UPLOAD_DIR, safe_filename)

        try:
            with open(filepath, "wb") as f:
                f.write(content)

            if not self.validate_file_path(filepath):
                os.remove(filepath)
                raise ValueError("Invalid file path")

            docs = load_documents(filepath)
            
            if not docs or all(len(doc.page_content.strip()) == 0 for doc in docs):
                os.remove(filepath)
                raise ValueError("文档内容为空，请上传包含内容的文档")
            
            splits = split_documents(docs)
            
            if not splits:
                os.remove(filepath)
                raise ValueError("文档内容无法分割，请上传更长的文档")
            
            vs = create_vectorstore(splits)
            retriever = create_retriever(vs)

            self.documents_db[file_id] = {
                "id": file_id,
                "filename": filename,
                "filepath": filepath,
                "status": "ready",
                "retriever": retriever,
                "docs": docs,
                "summary": None,
                "key_info": None
            }

            self.document_count += 1
            self._save_metadata()
            logger.info(f"Document uploaded successfully: {file_id}")

            return {
                "success": True,
                "document_id": file_id,
                "filename": filename,
                "status": "ready",
                "message": "Document uploaded successfully"
            }

        except Exception as e:
            logger.error(f"Error processing upload: {str(e)}", exc_info=True)
            if os.path.exists(filepath):
                os.remove(filepath)
            raise

    def list_documents(self) -> Dict[str, Any]:
        """获取文档列表"""
        docs = []
        for doc_id, doc_data in self.documents_db.items():
            docs.append({
                "id": doc_data["id"],
                "filename": doc_data["filename"],
                "status": doc_data["status"],
                "summary": doc_data.get("summary"),
                "has_key_info": doc_data.get("key_info") is not None
            })
        return {"documents": docs, "total": len(docs)}

    def get_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        """获取文档详情"""
        if document_id not in self.documents_db:
            return None

        doc_data = self.documents_db[document_id]
        return {
            "id": doc_data["id"],
            "filename": doc_data["filename"],
            "filepath": doc_data["filepath"],
            "status": doc_data["status"],
            "summary": doc_data.get("summary"),
            "key_info": doc_data.get("key_info")
        }

    async def delete_document(self, document_id: str) -> bool:
        """删除文档"""
        if document_id not in self.documents_db:
            return False

        doc_data = self.documents_db[document_id]
        filepath = doc_data["filepath"]

        try:
            if os.path.exists(filepath):
                os.remove(filepath)

            del self.documents_db[document_id]
            self.document_count -= 1
            self._save_metadata()

            logger.info(f"Document deleted: {document_id}")
            return True

        except Exception as e:
            logger.error(f"Error deleting document: {str(e)}", exc_info=True)
            raise

    async def summarize_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        """生成文档摘要"""
        from src.llm import DocumentAssistant

        if document_id not in self.documents_db:
            return None

        doc_data = self.documents_db[document_id]
        retriever = doc_data["retriever"]

        try:
            bot = DocumentAssistant(retriever)
            summary = await bot.summarize()
            self.documents_db[document_id]["summary"] = summary
            self._save_metadata()

            logger.info(f"Summary generated for document: {document_id}")

            return {
                "success": True,
                "document_id": document_id,
                "summary": summary,
                "message": "Summary generated successfully"
            }

        except Exception as e:
            logger.error(f"Error summarizing document: {str(e)}", exc_info=True)
            raise

    async def extract_document_info(self, document_id: str) -> Optional[Dict[str, Any]]:
        """提取文档关键信息"""
        from src.llm import DocumentAssistant

        if document_id not in self.documents_db:
            return None

        doc_data = self.documents_db[document_id]
        retriever = doc_data["retriever"]

        try:
            bot = DocumentAssistant(retriever)
            key_info = await bot.extract_key_info()

            key_info_dict = {
                "title": key_info.title,
                "summary": key_info.summary,
                "key_points": key_info.key_points,
                "contacts": key_info.contacts
            }

            self.documents_db[document_id]["key_info"] = key_info_dict
            self._save_metadata()

            logger.info(f"Key info extracted for document: {document_id}")

            return {
                "success": True,
                "document_id": document_id,
                "key_info": key_info_dict,
                "message": "Information extracted successfully"
            }

        except Exception as e:
            logger.error(f"Error extracting info: {str(e)}", exc_info=True)
            raise

    def get_health_status(self) -> Dict[str, Any]:
        """获取健康状态"""
        return {
            "status": "healthy",
            "documents_count": len(self.documents_db),
            "max_documents": MAX_DOCUMENTS,
            "version": "1.0.0"
        }

document_service = DocumentService()