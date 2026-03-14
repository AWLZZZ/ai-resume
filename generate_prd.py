import os
import subprocess
import sys

def install_and_import(package):
    try:
        __import__(package)
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        __import__(package)

install_and_import('docx')
from docx import Document

# Create PRD directory
os.makedirs(r'd:\Code\resume\PRD', exist_ok=True)

doc = Document()
doc.add_heading('AI 简历优化 SaaS V1 - 产品需求文档 (PRD)', 0)

doc.add_heading('一、 项目概述', level=1)
doc.add_paragraph('项目名称：AI 简历优化 SaaS V1')
doc.add_paragraph('项目描述：本应用旨在利用大语言模型（LLM）深度优化求职者简历，使其与目标招聘职位高度匹配，从而显著提升申请者的面试邀约率。')
doc.add_paragraph('目标用户：所有有求职需求、需要精准投递简历的用户。')
doc.add_paragraph('核心要解决的问题：精准提炼原本简历中的个人经历，按照招聘公司的具体职位的要求（JD）重写和美化简历内容，解决求职者“不知道如何在简历中突出优势”的痛点。')

doc.add_heading('二、 核心功能 (V1版本)', level=1)
doc.add_paragraph('产品由一个现代化、设计精美的单页应用 (SPA) 构成，无缝集成以下三个核心功能区块：')
doc.add_paragraph('1. 简历上传与读取：用户可上传常见的 docx 格式的简历。系统在后台提取其中的纯文本内容，摒弃复杂样式的干扰。')
doc.add_paragraph('2. 招聘信息 (JD) 输入：提供一个富文本框供用户粘贴目标招聘公司的职位描述与要求。')
doc.add_paragraph('3. AI 优化与交互：提供一个极具科技感的“开始优化”按钮。点击后，通过大模型重写和优化原简历。网页端预览区以排版精美的 Markdown 格式“打字机式”实时展示优化过程与最终结果。')
doc.add_paragraph('4. 极简格式下载：大模型优化完毕后，预览区自动出现“下载 DOCX”按钮。点击后生成并下载一份干净、具备标准排版、不带原花哨样式的新 DOCX 文件直接保存到用户本地电脑中。')

doc.add_heading('三、 不做的功能', level=1)
doc.add_paragraph('1. 不做用户注册与登录功能，全开放体验。')
doc.add_paragraph('2. 不做后端数据库持久化存储，用户数据仅在内存及生成流中处理保障隐私体系。')

doc.add_heading('四、 技术栈与架构', level=1)
doc.add_paragraph('- 前端框架：Next.js 14 (App Router)')
doc.add_paragraph('- UI 框架：Shadcn UI + Tailwind CSS （现代深色模式与高级质感）')
doc.add_paragraph('- AI 服务：Google Gemini (API Key 配置于环境变量)')
doc.add_paragraph('- DOCX 解析与生成：mammoth.js (解析文本)，docx (生成新文档)')

doc.add_heading('五、 成功标准', level=1)
doc.add_paragraph('标准一：前端具备完整、高质感、清晰直观的响应式页面布局。')
doc.add_paragraph('标准二：系统能正确解析客户上传的 docx 简历提取纯文本。')
doc.add_paragraph('标准三：Gemini 准确理解并重写简历，在网页完美呈现 Markdown 并且实现无刷新下载标准的 docx 文稿到客户机器。')

doc.add_heading('六、 大模型设定 (Prompt)', level=1)
doc.add_paragraph('系统设定：你是一位拥有 10 年经验的资深技术招聘专家 (Tech Recruiter)，精通 ATS (Application Tracking System) 筛选规则。请根据目标职位描述，重写并优化他们的简历内容，剔除冗余信息，强调匹配经历，并保持专业性和真实性。')

doc.save(r'd:\Code\resume\PRD\v1.docx')
print("v1.docx has been successfully created in d:\\Code\\resume\\PRD\\")
