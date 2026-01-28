FROM python:3.12-slim

WORKDIR /app

# 复制项目文件
COPY requirements.txt requirements.txt

# 安装 Python 依赖
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# 提供映射
VOLUME [ "/data" ]

# 暴露端口
EXPOSE 18963

# 设置环境变量
ENV PYTHONPATH=/app

# 启动命令
CMD ["python", "mian.py"] 