"""
文件上传 API 路由
支持 multipart/form-data 上传图片到 COS 对象存储
"""

import os
from flask import Blueprint, request, current_app

from app.utils import success, fail
from app.utils.errors import ValidationError

upload_bp = Blueprint("upload", __name__)

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "webp", "bmp"}
MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10MB


def _allowed_file(filename: str) -> bool:
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@upload_bp.route("/image", methods=["POST"])
def upload_image():
    """
    上传图片到 COS 对象存储，返回公网 URL

    请求: multipart/form-data
      - file: 图片文件（必填）

    返回:
      {
        "code": 200,
        "message": "ok",
        "data": {
          "url": "https://xxx.cos.ap-shanghai.myqcloud.com/inventory/202607/20/abc123.jpg",
          "filename": "abc123.jpg"
        }
      }
    """
    from app.utils.cos_client import upload_file, is_configured

    if "file" not in request.files:
        raise ValidationError("未找到上传的文件")

    f = request.files["file"]
    if not f or not f.filename:
        raise ValidationError("文件名为空")

    if not _allowed_file(f.filename):
        raise ValidationError(
            f"不支持的文件格式，仅支持: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
        )

    # 检查文件大小
    file_content = f.read()
    if len(file_content) > MAX_CONTENT_LENGTH:
        raise ValidationError("文件过大，最大 10MB")
    f.seek(0)  # 复位指针供后续使用

    # 如果 COS 未配置，返回占位提示
    if not is_configured():
        return fail(
            message="COS 对象存储未配置，请设置 COS_SECRET_ID / COS_SECRET_KEY / COS_BUCKET 环境变量",
            status_code=503,
        )

    url = upload_file(f, f.filename, prefix="inventory")
    if not url:
        return fail(message="图片上传失败", status_code=500)

    return success(
        data={
            "url": url,
            "filename": os.path.basename(url),
        }
    )


@upload_bp.route("/image/base64", methods=["POST"])
def upload_image_base64():
    """
    base64 方式上传图片（小程序端备用方案）

    请求: application/json
      {
        "image": "data:image/jpeg;base64,/9j/4AAQ...",
        "filename": "product.jpg"
      }

    返回: 同上
    """
    from app.utils.cos_client import upload_base64, is_configured

    data = request.get_json(silent=True) or {}
    image_data = data.get("image", "")
    filename = data.get("filename", "image.jpg")

    if not image_data:
        raise ValidationError("图片数据为空")

    if not is_configured():
        return fail(
            message="COS 对象存储未配置",
            status_code=503,
        )

    url = upload_base64(image_data, filename, prefix="inventory")
    if not url:
        return fail(message="图片上传失败", status_code=500)

    return success(
        data={
            "url": url,
            "filename": os.path.basename(url),
        }
    )
