# -*- coding: utf-8 -*-
import os
import sys
import io
import uuid
import shutil
from typing import Optional

import google.generativeai as genai
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from supabase import create_client, Client
from dotenv import load_dotenv
from docx import Document
from PIL import Image

# 1. 环境配置与编码
load_dotenv('.env.local')
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 强制代理设置 (V2RayN 10808)
os.environ['http_proxy'] = 'http://127.0.0.1:10808'
os.environ['https_proxy'] = 'http://127.0.0.1:10808'

# 2. 初始化核心组件
app = FastAPI(title='AI Resume Optimizer Backend')

# 允许跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

# Supabase 初始化
SUPABASE_URL = os.getenv('NEXT_PUBLIC_SUPABASE_URL')
SUPABASE_KEY = os.getenv('NEXT_PUBLIC_SUPABASE_ANON_KEY')
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Gemini 初始化
api_key = os.getenv('GEMINI_API_KEY')
genai.configure(api_key=api_key)
MODEL_NAME = 'gemini-3.1-pro-preview'

# 3. 辅助函数
def extract_text_from_docx(file_path):
    doc = Document(file_path)
    return '\n'.join([para.text for para in doc.paragraphs])

def save_to_supabase_task(temp_file_path, file_ext, full_response_text, user_id):
    """
    后台任务：将优化后的结果存入 Supabase
    """
    try:
        # 1. 上传原始文件到存储桶
        with open(temp_file_path, 'rb') as f:
            file_data = f.read()
            storage_path = 'resumes/' + str(uuid.uuid4()) + file_ext
            supabase.storage.from_('resume-files').upload(storage_path, file_data)
            original_url = supabase.storage.from_('resume-files').get_public_url(storage_path)
        
        # 2. 插入记录到 resumes 表
        data_to_insert = {
            'original_file_url': original_url,
            'polished_content': full_response_text,
            'user_id': user_id
        }
        supabase.table('resumes').insert(data_to_insert).execute()
        print(f'✅ [SUCCESS] 已保存简历记录 - User: {user_id}')
    except Exception as e:
        print(f'❌ [ERROR] Supabase 保存失败: {str(e)}')
    finally:
        # 3. 清理临时文件
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

# 4. API 路由
@app.get('/health')
def health_check():
    return {'status': 'ok', 'model': MODEL_NAME}

@app.get('/history')
async def get_history(user_id: str):
    """
    安全地取回当前用户的历史记录
    """
    if not user_id:
        return []
        
    try:
        # 严格过滤 user_id，确保数据隔离
        response = supabase.table('resumes') \
            .select('*') \
            .eq('user_id', user_id) \
            .order('created_at', desc=True) \
            .execute()
        return response.data
    except Exception as e:
        print(f'❌ 获取历史失败: {str(e)}')
        raise HTTPException(status_code=500, detail='获取历史记录失败')

@app.post('/optimize')
async def optimize_resume(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    jd: str = Form(''),
    user_id: str = Form(...)
):
    print(f'🚀 [START] Optimize request for User: {user_id}, File: {file.filename}')
    """
    流式生成优化内容，并在完成后通过后台任务入库
    """
    file_ext = os.path.splitext(file.filename)[1].lower()
    temp_dir = 'temp_uploads'
    os.makedirs(temp_dir, exist_ok=True)
    temp_file_path = os.path.join(temp_dir, str(uuid.uuid4()) + file_ext)

    try:
        # 保存上传的文件到临时目录
        with open(temp_file_path, 'wb') as buffer:
            shutil.copyfileobj(file.file, buffer)

        # 准备 Prompt
        final_jd = jd.strip() if jd else '请根据简历内容，提取亮点并优化排版，使之看起来更专业，突出重点。'
        prompt = (
            '你是一位拥有 10 年经验的资深技术招聘专家 (Tech Recruiter)，精通 ATS (Application Tracking System) 筛选规则。\n'
            '请根据以下【目标职位描述(JD)】，重写并优化提供的【原简历内容】，剔除冗余信息，强调匹配经历，并保持专业性和真实性。\n'
            '请直接输出优化的排版精美的 Markdown 格式简历，不要输出任何开场白或结束语，直接给结果。\n\n'
            f'【目标职位描述(JD)】\n{final_jd}\n'
        )

        model = genai.GenerativeModel(MODEL_NAME)
        generation_config = {
            'temperature': 0.7,
            'max_output_tokens': 4096,
        }

        # 构建内容列表
        content_items = [prompt]
        if file_ext == '.docx':
            text = extract_text_from_docx(temp_file_path)
            content_items.append(f'【原简历内容】\n{text}')
        elif file_ext in ['.png', '.jpg', '.jpeg']:
            img = Image.open(temp_file_path)
            content_items.append('【原简历内容】：请阅读图片中的简历内容并进行优化。')
            content_items.append(img)

        async def generate():
            full_response_text = ''
            try:
                response = await model.generate_content_async(
                    content_items, 
                    stream=True,
                    generation_config=generation_config
                )
                
                async for chunk in response:
                    if chunk.text:
                        full_response_text += chunk.text
                        yield chunk.text

                # 重要：流结束后，将入库任务加入 background_tasks
                background_tasks.add_task(
                    save_to_supabase_task, 
                    temp_file_path, 
                    file_ext, 
                    full_response_text, 
                    user_id
                )
            except Exception as e:
                print(f'❌ [ERROR] Generation failed: {str(e)}')
                yield f'ERROR: {str(e)}'
                # 出错也清理临时文件
                if os.path.exists(temp_file_path):
                    os.remove(temp_file_path)

        return StreamingResponse(generate(), media_type='text/plain')

    except Exception as e:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=8000)
