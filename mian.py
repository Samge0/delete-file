# -*- coding: utf-8 -*-
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional
import os
import shutil
from pathlib import Path
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Delete File API",
    description="根据关键词删除指定目录下的文件和目录",
    version="1.0.0"
)


class DeleteRequest(BaseModel):
    keyword: str = Field(..., description="文件名关键词，包含此关键词的文件/目录将被删除")
    target_dir: Optional[str] = Field(None, description="目标目录路径，默认为环境变量 TARGET_DIR")


class DeleteResult(BaseModel):
    deleted_files: List[str] = Field(default_factory=list, description="已删除的文件列表")
    deleted_dirs: List[str] = Field(default_factory=list, description="已删除的目录列表")
    error: Optional[str] = Field(None, description="错误信息")


class HealthResponse(BaseModel):
    status: str
    target_dir: str


def get_target_dir() -> str:
    """获取目标目录，优先从请求参数获取，其次从环境变量获取"""
    target_dir = os.getenv("TARGET_DIR", "/data")
    if not os.path.exists(target_dir):
        os.makedirs(target_dir, exist_ok=True)
    return target_dir


def delete_items_by_keyword(directory: str, keyword: str) -> DeleteResult:
    """
    递归删除指定目录下包含关键词的文件和目录

    Args:
        directory: 要搜索的根目录
        keyword: 文件名关键词

    Returns:
        DeleteResult: 删除结果统计
    """
    result = DeleteResult(deleted_files=[], deleted_dirs=[])

    try:
        dir_path = Path(directory)
        if not dir_path.exists():
            result.error = f"目录不存在: {directory}"
            return result

        if not dir_path.is_dir():
            result.error = f"路径不是目录: {directory}"
            return result

        # 先收集所有要删除的项，避免在遍历时修改目录结构
        items_to_delete = []
        for root, dirs, files in os.walk(directory, topdown=False):
            root_path = Path(root)

            # 检查文件
            for file in files:
                if keyword.lower() in file.lower():
                    file_path = root_path / file
                    items_to_delete.append(("file", str(file_path)))

            # 检查目录
            for dir_name in dirs:
                if keyword.lower() in dir_name.lower():
                    dir_path = root_path / dir_name
                    items_to_delete.append(("dir", str(dir_path)))

        # 执行删除操作
        for item_type, item_path in items_to_delete:
            try:
                path = Path(item_path)
                if not path.exists():
                    continue

                if item_type == "file":
                    path.unlink()
                    result.deleted_files.append(item_path)
                    logger.info(f"已删除文件: {item_path}")
                else:  # dir
                    shutil.rmtree(path)
                    result.deleted_dirs.append(item_path)
                    logger.info(f"已删除目录: {item_path}")
            except Exception as e:
                logger.error(f"删除失败 {item_path}: {str(e)}")

    except Exception as e:
        result.error = str(e)
        logger.error(f"删除操作出错: {str(e)}")

    return result


@app.get("/", response_model=dict)
async def root():
    """根路径"""
    return {
        "message": "Delete File API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "delete": "/delete",
            "docs": "/docs"
        }
    }


@app.get("/health", response_model=HealthResponse)
async def health():
    """健康检查接口"""
    return HealthResponse(status="ok", target_dir=get_target_dir())


@app.post("/delete", response_model=DeleteResult)
async def delete_files(request: DeleteRequest):
    """
    删除包含指定关键词的文件和目录

    - **keyword**: 文件名关键词（必填）
    - **target_dir**: 目标目录（可选，默认使用环境变量 TARGET_DIR）
    """
    target_dir = request.target_dir or get_target_dir()

    # 安全检查：防止删除系统关键目录
    dangerous_paths = ["/", "/etc", "/usr", "/bin", "/sbin", "/boot", "/lib", "/sys", "/proc"]
    for dangerous in dangerous_paths:
        if target_dir == dangerous or target_dir.startswith(dangerous + "/"):
            raise HTTPException(
                status_code=400,
                detail=f"不允许操作系统目录: {dangerous}"
            )

    # 验证目录存在
    if not os.path.exists(target_dir):
        raise HTTPException(
            status_code=404,
            detail=f"目标目录不存在: {target_dir}"
        )

    # 执行删除操作
    result = delete_items_by_keyword(target_dir, request.keyword)

    if result.error and not result.deleted_files and not result.deleted_dirs:
        raise HTTPException(status_code=500, detail=result.error)

    return result


@app.get("/delete")
async def delete_files_get(
    keyword: str = Query(..., description="文件名关键词"),
    target_dir: Optional[str] = Query(None, description="目标目录路径")
):
    """
    GET方式删除包含指定关键词的文件和目录

    - **keyword**: 文件名关键词（必填）
    - **target_dir**: 目标目录（可选，默认使用环境变量 TARGET_DIR）
    """
    request = DeleteRequest(keyword=keyword, target_dir=target_dir)
    return await delete_files(request)


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 18963))
    uvicorn.run(app, host="0.0.0.0", port=port)
