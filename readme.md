# 智能文档问答助手

上传 PDF/拍照文档 → OCR 识别 → 切分入库 → 自然语言提问 → 带引用来源的回答

## 技术栈

python

Deepseek API+ LangChain + LangGraph+向量库（Chroma本地文件存储）+PaddleOCR+FastAPI，vue3 + Element Plus

Embedding（bge-m3）

## 项目结构

```
doc-assistant/
├── backend/
│   ├── app/
│   │   ├── main.py               # FastAPI 入口
│   │   ├── core/config.py        # API Key、模型路径等配置
│   │   ├── api/
│   │   │   └── routes.py         # /upload /ask /documents 接口
│   │   ├── rag/
│   │   │   ├── loader.py         # PDF/图片加载
│   │   │   ├── ocr.py            # PaddleOCR 封装
│   │   │   ├── splitter.py       # 文档切分
│   │   │   ├── embedding.py      # bge-m3
│   │   │   ├── vectorstore.py    # Chroma 入库与查询
│   │   │   └── retriever.py      # 混合检索 + rerank
│   │   └── agent/
│   │       └── graph.py          # LangGraph Agent 编排
│   └── requirements.txt
└── frontend/                     # Vue3 + Vite + Element Plus
    └── src/
        ├── api/index.ts          # axios 封装
        ├── views/
        │   ├── UploadView.vue    # 上传文档
        │   └── ChatView.vue      # 问答界面（引用来源展示）
        └── components/
```

## 依赖清单

```
fastapi
uvicorn[standard]
python-multipart
langchain
langchain-core
langchain-community
langchain-openai
langgraph
chromadb
sentence-transformers
paddlex                # paddleocr 3.x 的依赖
paddleocr
paddlepaddle
pymupdf                # 文字版 PDF 直接提取，比 OCR 快且准
flagembedding          # bge-reranker 用
python-dotenv
```

## m1

配置 → PDF 加载 → 切分 → 入库 → 检索 → DeepSeek 回答（带引用来源）

把少量pdf文件放入data文件夹

```
python main.py ingest
```

结果：

```
完成：25 页 → 32 个文档块已入库
```

然后运行

```
python main.py ask 什么是单例模式
```

回复：

```
检索到 5 个相关文档块，正在生成回答...

根据资料，单例模式是指：一个单一的类，负责创建自己的对象，同时确保系统中只有单个对象被创建。其特点包括：某个类只能有一个实例；构造器私有，它必须自行创建这个实例；自己编写实例化逻辑，它必须自行向整个系统提供这个实例（对外提供实例化方法）。【来源：设计模式概念总结.pdf 第5页】
```

运行：

```
python main.py ask 红烧肉怎么做
```

回复：

```
检索到 5 个相关文档块，正在生成回答...

根据现有资料无法回答。【来源】设计模式概念总结.pdf 第5页
```

## m2

接入**PaddleOCR**，让扫描件和图片入库

新增app/rag/ocr.py，修改app/rag/loader.py，修改main.py的cmd_ingest

把一张课程表图片放入data

提问：

```
python main.py ask 课程表中有什么课
```

问题：m2.txt：模型下载成功，PaddlePaddle 3.3.1 在 Windows 上的 oneDNN（MKLDNN）CPU 加速与 PP-OCRv6 模型的兼容性问题。

解决方案：把 oneDNN 加速关掉，用普通 CPU 推理。

不行，

换用更成熟的 PP-OCRv5 模型，在ocr.py加

```
ocr_version="PP-OCRv5",   # 新增这一行
```

不行

PaddlePaddle 3.3.1 的bug，官方 issue 里明确说了：PaddleX 用自己的推理后端配置，`FLAGS_use_mkldnn` 这个环境变量会被它忽略

解决方案一：ocr.py的get_ocr()，加 enable_mkldnn=False,       

解决方案二：降级 paddlepaddle 到 3.2.2

方案一结果：

```
return Chroma(
  完成：1 页 → 2 个文档块已入库
正在处理：a7ae1fa8bff5114397effe2ab4d7d690.jpg
  完成：1 页 → 2 个文档块已入库
正在处理：e3e8b074132615e8bdfe786464d435b3.jpg
  完成：1 页 → 2 个文档块已入库
```

再输入，回复

```
检索到 5 个相关文档块，正在生成回答...

根据现有资料，课程表中出现的课程有：软件测试、算法设计与分析、计算机系统（2）、计算机伦理、女子健身俱乐部、计算机网络、信息检索、形势与政策、习近平新时代中国特色社会主义思想概论、中间件技术。【来源】33a163bbc791c6ebafc2316bd9739739.jpg 第1页
```

## m3

先放些文件：

```
 return Chroma(
  完成：1 页 → 2 个文档块已入库
正在处理：a7ae1fa8bff5114397effe2ab4d7d690.jpg
  完成：1 页 → 2 个文档块已入库
正在处理：e3e8b074132615e8bdfe786464d435b3.jpg
  完成：1 页 → 2 个文档块已入库
正在处理：设计模式概念总结.pdf
  完成：25 页 → 32 个文档块已入库
```

FastAPI接口

新增backend/app/main.py

启动服务验证接口：backend/

```
uvicorn app.main:app --reload --port 8000
```

终端：

```
INFO:     Will watch for changes in these directories: ['E:\\AgentEng\\doc-assistant\\backend']
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [38328] using WatchFiles
```

浏览器打开：

```
http://127.0.0.1:8000/docs
```

三个接口：

1. **`POST /ask`** → 点 "Try it out" → 把请求体改成 `{"question": "什么是策略模式"}` → Execute。应该返回和命令行一样的回答，外加 `sources` 数组（5 个引用块，含文件名、页码、原文）。
2. **`POST /upload`** → Try it out → 选一个新的 PDF 或图片上传 → 返回 `chunks` 数量。
3.  `ask` 一个关于新文档的问题，确认上传的内容立刻可被检索。

都测试通过（图片上传较慢）

## m4

Vue3 + Element Plus 的前端代码（上传页 + 对话页 + 引用卡片）

报错：

1、index.ts报错file和question参数具有隐式any模型：ts要求参数必须声明·类型

2、import ChatView from './views/ChatView.vue'这一行报错：已包含的文件名 "e:/AgentEng/doc-assistant/frontend/src/views/ChatView.vue" 仅大小写与文件名 "e:/AgentEng/doc-assistant/frontend/src/views/chatView.vue" 不同。  程序包含该文件是因为:    通过 './views/ChatView.vue' 从文件 "e:/AgentEng/doc-assistant/frontend/src/App.vue" 导入    默认情况下匹配包括模式 “**/*”ts-plugin(1261)

修改：磁盘上的文件为chatView，缓存了旧文件名，执行？Restart TS Server重启ts服务

启动vue

```
npm run dev
```

卡住：/upload用async def，OCR识别耗CPU的同步操作，把FastAPI的事件循环阻塞

修改：把upload改成普通def，让FastAPI把它放进线程池

OCR速度慢：换成，moblie轻量模型，降级 paddlepaddle到3.2.2

## m5

**LangGraph/LangChain Agent 化**

系统两种问答模式：**固定 Pipeline**（ `/ask`：先检索再生成） **Agent 模式**（LLM 自身决定是否调用工具）

三个工具：

| `retrieve_docs`  | 问文档内容（"什么是单例模式"）                   |
| ---------------- | ------------------------------------------------ |
| `list_documents` | 问知识库概况（"我上传了哪些资料"）               |
| `ocr_document`   | 要求读某张图的原文（"把 xx.jpg 里的文字读出来"） |

新建agent/tools.py，agent/graph.py(SYSTEM_PROMPT)