# Document Assistant 文档助手

Document Assistant 是一个基于 LangChain 和大语言模型的智能文档处理系统，能够对各种格式的文档进行摘要、信息提取和问答。

## 项目结构

```
document-assistant/
├── index.html              # 前端界面
├── start.bat               # Windows 启动脚本
├── requirements.txt        # 项目依赖
├── .gitignore             # Git 忽略配置
├── uploads/               # 上传文件存储目录
└── api/
    ├── main.py            # API 服务入口
    ├── __init__.py
    ├── services/
    │   ├── __init__.py
    │   └── document_service.py  # 文档服务
    └── routes/
        ├── __init__.py
        └── document_routes.py   # 文档路由
```

## 功能特性

- **多格式文档支持**：支持 PDF、TXT、MD、JSON 等多种文档格式
- **智能文档摘要**：自动生成文档的简洁摘要
- **结构化信息提取**：提取文档的标题、关键点、联系人等结构化信息
- **文档问答系统**：基于文档内容进行问答交互
- **智能分块处理**：自动将长文档分割成适合模型处理的小块
- **向量存储检索**：使用 FAISS 向量数据库进行高效相似度搜索
- **Web 界面**：提供美观的 Web 界面，支持拖拽上传
- **中文文件名**：自动为文档生成中文友好名称，提升用户体验

## 安装要求

### 环境依赖

- Python 3.8+
- DashScope API Key 或 OpenAI API Key

### 依赖包

```bash
pip install -r requirements.txt
```

## 安装步骤

1. 克隆或下载项目代码
2. 安装所需依赖包：`pip install -r requirements.txt`
3. 配置环境变量

### 配置环境变量

在项目根目录创建 `.env` 文件，填入您的 API Key：

```env
OPENAI_API_KEY=your_dashscope_or_openai_api_key_here
OPENAI_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1  # 如果使用通义千问
```

## 使用方法

### 方式一：Web 界面模式（推荐）

1. 双击运行 `start.bat` 或在终端中运行：
   ```bash
   python -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
   ```

2. 打开浏览器访问：`http://localhost:8000`

3. 通过 Web 界面上传和处理文档

### 方式二：命令行模式

```bash
python main.py
```

程序启动后，按提示输入文档路径，系统将依次执行以下操作：

1. 加载文档
2. 生成文档摘要
3. 提取结构化信息
4. 进入问答模式（输入 "exit" 退出）

## Web 界面功能

- **拖拽上传**：支持拖拽文件到上传区域
- **文档管理**：查看已上传的文档列表，支持中文文件名显示
- **文档删除**：点击删除按钮移除不需要的文档
- **一键摘要**：点击按钮自动生成文档摘要
- **信息提取**：提取标题、摘要、关键点、联系人等
- **智能问答**：基于文档内容进行问答交互
- **实时响应**：所有操作都有加载状态和反馈

## API 接口

如果需要自行开发，API 接口包括：

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/upload` | POST | 上传文档 |
| `/api/documents` | GET | 获取文档列表 |
| `/api/documents/{id}` | GET | 获取文档详情 |
| `/api/documents/{id}` | DELETE | 删除文档 |
| `/api/documents/{id}/summarize` | POST | 生成摘要 |
| `/api/documents/{id}/extract-info` | POST | 提取关键信息 |
| `/api/qa` | POST | 问答接口 |

## 技术栈

- **后端**：Python + FastAPI + LangChain
- **前端**：原生 HTML/CSS/JavaScript
- **向量数据库**：FAISS
- **语言模型**：Qwen-plus (DashScope) / GPT (OpenAI)
- **文档处理**：PyPDF2, TextLoader, JSONLoader

## Git 版本控制

项目已配置 `.gitignore` 文件，自动忽略：
- 虚拟环境目录
- 上传的文档文件
- 日志文件
- 环境变量配置
- 编辑器配置文件

## 许可证

MIT License
