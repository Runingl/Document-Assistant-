from langchain_community.embeddings import DashScopeEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader, JSONLoader
import os
from dotenv import load_dotenv

# 加载配置
load_dotenv()


def load_documents(file_path: str) -> list:
    """加载文档"""
    file_type = file_path.split(".")[-1].lower()
    if file_type == "pdf":
        loader = PyPDFLoader(file_path)
    elif file_type in ["txt", "md"]:
        loader = TextLoader(file_path, encoding="utf-8")
    elif file_type == "json":
        loader = JSONLoader(file_path, jq_schema=".", text_content=False)
    else:
        raise ValueError(f"不支持的文件类型：{file_path}")
    return loader.load()

def split_documents(documents: list) -> list:
    """将文档拆分成小段"""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, chunk_overlap=100
    )
    return splitter.split_documents(documents)

def create_vectorstore(documents):
    """创建向量数据库"""
    embeddings = DashScopeEmbeddings(
        model="text-embedding-v4",
        dashscope_api_key=os.getenv("OPENAI_API_KEY"))
    vectorstore = FAISS.from_documents(documents, embeddings)
    return vectorstore

def create_retriever(vectorstore, search_args: dict = {"k": 3}):
    """创建检索器"""
    retriever = vectorstore.as_retriever(search_kwargs=search_args)
    return retriever
