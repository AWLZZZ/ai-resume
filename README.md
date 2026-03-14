# AI Resume Optimizer (V3)

一个基于 AI (Gemini 2.0/1.5) 的简历极速优化工具，帮助你精准匹配职位需求。

## 📁 项目结构

- `frontend/`: 基于 Vue 3 + Vite + Tailwind CSS 的前端界面。
- `backend/`: 基于 FastAPI + Python (venv) 的后端服务。

## 🚀 快速启动

### 1. 后端启动
进入 `backend` 目录，使用项目自带的虚拟环境：
```bash
cd backend
.\venv\Scripts\python.exe main.py
```
*后端将运行在 http://127.0.0.1:8000*

### 2. 前端启动
进入 `frontend` 目录：
```bash
cd frontend
npm install
npm run dev
```
*前端将运行在 http://127.0.0.1:5173*

## 🛠️ 主要功能
- **简历解析**：支持 .docx 文档和简历图片识别。
- **AI 优化**：基于 Gemini 深度优化，自动匹配目标岗位 JD。
- **历史记录**：云端同步（Supabase），随时找回优化版本。
- **一键下载**：生成精美 Markdown 并可直接另存为 PDF。

## 🔑 环境配置
在 `backend` 目录下创建 `.env.local` 并配置：
- `GEMINI_API_KEY`
- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_ANON_KEY`
