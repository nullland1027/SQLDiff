# 使用官方 Python 运行时作为父镜像
# slim 版本体积更小，适合生产环境
FROM python:3.9-slim

# 设置工作目录
WORKDIR /app

# 复制 requirements.txt 到容器中
COPY requirements.txt .

# 安装 Python 依赖
# --no-cache-dir 选项可以减少镜像体积
RUN pip install --no-cache-dir -r requirements.txt

# 复制当前目录下的所有文件到容器的工作目录
COPY . .

# 暴露 Streamlit 默认端口 8501
EXPOSE 8501

# 设置容器启动时运行的命令
# --server.address=0.0.0.0 允许外部访问
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0"]
