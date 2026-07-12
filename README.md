# 希沃智教π — 智能批改系统

基于"AI退后一步"理念的高中数学作业智能批改系统。AI 负责步骤级批改、错误聚合和评语草稿等机械性劳动，在主观评价和教学决策处主动让位给教师。

## 核心理念

当前主流方案追求 AI 全自动批改，但 CEPR 一项覆盖 26,811 名学生的研究表明：AI 辅助作业虽然提升了 18% 的作业成绩，却导致闭卷考试成绩下降 20-24%。AI 过度帮助正在侵蚀学生的深度学习。

本系统采用**三层人机架构**：

- **确定性劳动（全自动）**：OCR 识别、客观题批改、步骤级计算验证、班级错误分布聚合
- **非确定性劳动（结构化辅助）**：AI 给出步骤级批改标注和评语参考方向，但不直接打分，教师确认或修改
- **教学行动（教师驱动）**：教师确认后，AI 执行推送相似题、生成错题本等操作

在每个主观评价节点设置**决策门**，AI 准备结构化信息，最终判断权始终在教师手中。

## 当前功能

系统包含五个功能模块：

- **智能改卷**：AI 后台批量批改，每份答案给出三级置信度标签（certain_correct / certain_wrong / uncertain）和步骤级过程分。教师可逐份审查，覆盖 AI 的评分、置信度和评语。
- **评语生成**：基于已确认的批改结果（得分率、薄弱点、uncertain 项）为每位学生生成评语草稿，教师编辑后发送。
- **备课辅助**：按题目聚合批改数据，包括平均分、得分率、低分学生和错误标签频率，按难度排序辅助讲评课备课。
- **学情报告**：班级层面的统计报告，包括各题统计、各学生总分和排名、Top 10 错误标签。
- **标签库**：管理反馈评语标签，支持合并（合并语义相近标签，累积使用次数）、重命名（全局引用同步）、删除。标签来源分为教研预设（base）和 AI 生成（ai_new）两种。

## 技术栈

| 层次 | 技术 |
|------|------|
| 后端框架 | FastAPI + Uvicorn |
| 数据库 | SQLite + SQLAlchemy ORM |
| LLM 接入 | OpenAI SDK（兼容 DashScope / OpenAI / DeepSeek 三家） |
| 前端框架 | React 18 + Vite |
| 状态管理 | Zustand |
| 样式 | Tailwind CSS |

### 批改引擎

批改引擎采用**过程奖励模型（PRM）**思路，将学生解答拆分为独立步骤逐级判断，而非直接给出整体评分。当前实现包括：

- **步骤级评分聚合**：统计正确/错误/派生正确步骤数，首次错误之后的正确步骤按 0.3 权重计为"派生正确"
- **Blob 检测与重试**：若 LLM 返回的步骤数少于 5 个或单步超过 200 字符，判定为 blob 响应并自动重试
- **双层防虚高**：步骤聚合分与 LLM 整体估分取保守值，防止 LLM 给出过于乐观的分数

## 项目结构

```
Educated/
├── backend/
│   ├── main.py              # FastAPI 应用，所有 API 路由
│   ├── database.py          # SQLAlchemy 数据模型
│   ├── schemas.py           # Pydantic 请求/响应模型
│   ├── seed.py              # 演示数据填充（圆锥曲线作业 + 9 名学生）
│   ├── requirements.txt
│   ├── grading/
│   │   ├── engine.py        # 步骤级批改引擎
│   │   └── llm.py           # LLM 客户端适配器
│   └── data/                # SQLite 数据库文件
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # 根组件（5 个 Tab 页切换）
│   │   ├── stores/          # Zustand 状态管理
│   │   └── pages/           # 5 个功能页面
│   └── package.json
└── document/                # 项目文档
```

## 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+

### 后端

```bash
cd backend

# 创建虚拟环境
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

# 安装依赖
pip install -r requirements.txt

# 配置 LLM
cp .env.example .env
# 编辑 .env，填入你的 API Key
# 支持三个提供商：dashscope / openai / deepseek

# 填充演示数据
python seed.py

# 启动服务（默认 http://127.0.0.1:8000）
uvicorn main:app --reload
```

`.env` 支持的配置项：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `LLM_PROVIDER` | LLM 提供商 | `dashscope` |
| `LLM_API_KEY` | API Key | — |
| `LLM_MODEL` | 模型名称 | 按提供商自动匹配 |
| `LLM_BASE_URL` | API 地址（可选，覆盖默认） | — |

### 前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器（默认 http://localhost:5173）
npm run dev
```

前端开发服务器会自动将 `/api` 请求代理到后端 `http://127.0.0.1:8000`。

## 后续计划

- **OCR 流水线**：接入多模态识别，将手写作业照片自动转为结构化文本（当前数据库 schema 已预留 `raw_image` 和 `ocr_text` 字段，但 OCR 处理尚未实现）
- **ThinkPRM 验证推理**：让 LLM 在每步判断前先写出验证推理链（Verification CoT），提升步骤级判断准确率
- **规则交叉验证**：对可数值计算的数学步骤（如方程求解、因式分解）加入符号计算交叉检验
- **课堂知识点回溯**：每道题关联课堂知识点，批改结果自动反馈到备课环节
- **希沃白板 5 集成**：教师确认后自动生成讲评课件推送到教室端
- **个性化练习推送**：基于学生错误模式向学习终端推送针对性练习
