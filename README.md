# 删除某目录下指定关键词的文件API

FastAPI 提供接口服务，打包为 Docker 镜像，映射指定目录，传入需要删除的文件名关键词，删除包含该关键词的文件和目录。

## 功能特性

- 根据关键词递归搜索并删除文件和目录
- 支持自定义目标目录
- 提供安全保护，禁止删除系统关键目录
- 关键词匹配不区分大小写
- 完整的日志记录
- 提供 API 文档（Swagger UI）

## 快速开始

### Docker 方式（推荐）

```bash
# 构建镜像
docker build -t delete-file:latest .

# 运行容器（映射本地目录到容器内的 /data）
docker run -d -p 18963:18963 \
  --name delete-file \
  -v /本地/路径:/data \
  -e TARGET_DIR=/data \
  delete-file:latest
```

> **Tip**: If you don't want to build the image yourself, you can use the pre-built image `samge/delete-file:latest`:
> ```bash
> docker run -d -p 18963:18963 --name delete-file -v /本地/路径:/data -e TARGET_DIR=/data samge/delete-file:latest
> ```

### 本地开发方式

```bash
# 安装依赖
pip install -r requirements.txt

# 启动服务
python mian.py
```

## API 接口

### 1. 健康检查

```bash
GET /health
```

**响应示例：**
```json
{
  "status": "ok",
  "target_dir": "/data"
}
```

### 2. 删除文件/目录（GET 方式）

```bash
GET /delete?keyword={关键词}&target_dir={目录路径}
```

**参数：**
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| keyword | string | 是 | 文件名关键词 |
| target_dir | string | 否 | 目标目录，默认使用环境变量 `TARGET_DIR` |

**请求示例：**
```bash
curl "http://localhost:18963/delete?keyword=test"
curl "http://localhost:18963/delete?keyword=log&target_dir=/data"
```

**响应示例：**
```json
{
  "deleted_files": [
    "/data/test.txt",
    "/data/logs/test.log"
  ],
  "deleted_dirs": [
    "/data/test_folder"
  ],
  "error": null
}
```

### 3. 删除文件/目录（POST 方式）

```bash
POST /delete
Content-Type: application/json

{
  "keyword": "test",
  "target_dir": "/data"
}
```

**请求示例：**
```bash
curl -X POST "http://localhost:18963/delete" \
  -H "Content-Type: application/json" \
  -d '{"keyword": "test"}'
```

### 4. API 文档

访问以下地址查看交互式 API 文档：

- Swagger UI: http://localhost:18963/docs
- ReDoc: http://localhost:18963/redoc

## 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| TARGET_DIR | /data | 默认的目标目录 |
| PORT | 18963 | 服务监听端口 |

## 安全机制

- 禁止删除系统关键目录（`/etc`、`/usr`、`/bin`、`/sbin`、`/boot`、`/lib`、`/sys`、`/proc`）
- 目录不存在时会返回 404 错误
- 详细的日志记录所有删除操作

## Docker 镜像自动构建

项目配置了 GitHub Actions，当推送 tag 或合并到 `release` 分支时会自动构建并推送 Docker 镜像。

## 许可证

MIT
