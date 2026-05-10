# --coding:utf-8--

from fastapi.responses import JSONResponse
from loguru import logger
import os
# ------------------------------------------------------
# 作者: 曾星航
# 更新：2025/8/21
# 功能：风险评估工作流后端用户word文件上传服务入口
# ------------------------------------------------


def upload_file(upload_dir, file_name, date_dir, file_content):
    """
    保存上传的文件到指定目录

    Args:
        upload_dir: 上传目录
        file_name: 文件名
        date_dir: 日期目录
        file_content: 文件内容

    Returns:
        dict: 包含保存路径的字典，或者JSONResponse表示错误
    """
    try:
        # 创建日期目录
        date_path = os.path.join(upload_dir, date_dir)
        os.makedirs(date_path, exist_ok=True)

        # 完整的保存路径
        save_path = os.path.join(date_path, file_name)

        # 写入文件
        with open(save_path, "wb") as f:
            f.write(file_content)

        return {"save_path": save_path}

    except Exception as e:
        logger.error(f"文件上传失败: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"detail": f"文件上传失败: {str(e)}"}
        )
