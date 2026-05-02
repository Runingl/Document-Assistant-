import asyncio
from src.utils import *
from src.llm import DocumentAssistant

async def process_document(file_path: str):
    # 1. 加载
    docs = load_documents(file_path)
    # 2. 分块
    splits = split_documents(docs)
    # 3. 向量库
    vs = create_vectorstore(splits)
    # 4. 检索器
    retriever = create_retriever(vs)
    # 5. 助手
    bot = DocumentAssistant(retriever)

    print("✅ 文档加载完成！")
    print("\n--- 摘要 ---")
    print(await bot.summarize())

    print("\n--- 结构化信息 ---")
    info = await bot.extract_info()
    print(f"标题：{info.title}")
    print(f"摘要：{info.summary}")
    print(f"关键点：{info.key_points}")

    print("\n--- 开始问答（输入 exit 退出）---")
    while True:
        q = input("问题：")
        if q == "exit": break
        ans = await bot.qa(q)
        print("回答：", ans)

if __name__ == "__main__":
    file = input("请输入文档路径（如 test.pdf）：")
    asyncio.run(process_document(file))