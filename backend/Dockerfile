# 使用轻量级 Python 镜像
FROM python:3.10-slim

# 设置容器内的工作目录
WORKDIR /app

# 设置环境变量，确保 Python 输出直接打印
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# 安装系统依赖（如处理 docx 相关的底层库）
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件并安装
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制所有后端文件
COPY . .

# 暴露后端端口
EXPOSE 8000

# 启动命令
CMD ["python", "main.py"]
