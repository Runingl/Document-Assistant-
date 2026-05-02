import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class QAService:
    def __init__(self, document_service=None):
        self._document_service = document_service

    @property
    def document_service(self):
        if self._document_service is None:
            from api.services.document_service import document_service as ds
            self._document_service = ds
        return self._document_service

    async def answer_question(self, document_id: str, question: str) -> Optional[Dict[str, Any]]:
        """回答用户问题"""
        from src.llm import DocumentAssistant
        from src.utils import load_documents, split_documents, create_vectorstore, create_retriever

        if document_id not in self.document_service.documents_db:
            return None

        doc_data = self.document_service.documents_db[document_id]
        retriever = doc_data["retriever"]

        if retriever is None:
            filepath = doc_data["filepath"]
            try:
                docs = load_documents(filepath)
                splits = split_documents(docs)
                vs = create_vectorstore(splits)
                retriever = create_retriever(vs)
                self.document_service.documents_db[document_id]["retriever"] = retriever
                logger.info(f"Retriever recreated for document: {document_id}")
            except Exception as e:
                logger.error(f"Error recreating retriever: {str(e)}", exc_info=True)
                raise

        try:
            bot = DocumentAssistant(retriever)
            answer = await bot.qa(question)

            logger.info(f"QA completed for document: {document_id}")

            return {
                "answer": answer,
                "success": True
            }

        except Exception as e:
            logger.error(f"Error in QA: {str(e)}", exc_info=True)
            raise

qa_service = QAService()