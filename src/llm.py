import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser, PydanticOutputParser
from .schema import KeyInfo

load_dotenv()

class DocumentAssistant:
    def __init__(self, retriever):
        self.retriever = retriever
        self.llm = ChatOpenAI(
            model="qwen-plus",
            api_key=os.getenv("OPENAI_API_KEY"),
            base_url=os.getenv("OPENAI_BASE_URL"),
            temperature=0.1
        )

    async def qa(self, question: str) -> str:
        prompt = ChatPromptTemplate.from_template(
            """你是一个专业的文档助手，你的任务是根据用户的问题，从文档中提取关键信息。
            请根据用户的问题，从文档中提取关键信息。
            文档内容：{content}
            问题：{question}
            关键信息："""
        )
        chain = prompt | self.llm | StrOutputParser()
        docs = self.retriever.invoke(question)
        content = "\n".join([doc.page_content for doc in docs])
        return chain.invoke({"content": content, "question": question})

    async def summarize(self) -> str:
        """总结文档"""
        prompt = ChatPromptTemplate.from_template(
            """给定以下文档，生成简洁摘要（100字）。
            文档内容：{document}
            总结："""
        )
        chain = prompt | self.llm | StrOutputParser()
        docs = self.retriever.invoke("文档全部内容")
        content = "\n".join([doc.page_content for doc in docs])
        return chain.invoke({"document": content})

    async def extract_key_info(self) -> KeyInfo:
        """提取关键信息"""
        parser = PydanticOutputParser(pydantic_object=KeyInfo)
        prompt = ChatPromptTemplate.from_template(
            """从文档提取结构化信息，严格按JSON格式输出。
            {format_instructions}
            文档内容：{context}
            """
        ).partial(format_instructions=parser.get_format_instructions())

        chain = prompt | self.llm | parser
        docs = self.retriever.invoke("提取关键信息")
        content = "\n".join([doc.page_content for doc in docs])
        return chain.invoke({"context": content})