"""
COS 对象存储工具（微信云托管官方方案）
==========================================

根据微信官方文档 (https://developers.weixin.qq.com/miniprogram/dev/wxcloudservice/wxcloudrun/src/development/storage/service/cos-sdk.html)：

1. 通过 http://api.weixin.qq.com/_/cos/getauth 获取临时密钥（容器内可直接访问，无需手动配置 SecretId/SecretKey）
2. 用临时密钥初始化 COS SDK
3. 上传文件时必须写入 x-cos-meta-fileid 元数据，否则小程序端无法访问

配置需在控制台获取（对象存储 → 存储配置）：
  - COS_BUCKET： 存储桶名称（如 7072-prod-xxx-1）
  - COS_REGION：  地域（默认 ap-shanghai）

本地开发：手动设置 COS_SECRET_ID + COS_SECRET_KEY + COS_BUCKET
"""

import os
import uuid
import mimetypes
from datetime import datetime
from typing import Optional
import json
import urllib.request

from flask import current_app

# 缓存临时密钥（避免每次上传都请求）
_temp_auth = {"key": None, "expires": 0}


def _get_wechat_temp_auth():
    """
    通过微信云托管开放接口获取 COS 临时密钥
    文档: https://developers.weixin.qq.com/miniprogram/dev/wxcloudservice/wxcloudrun/src/development/storage/service/cos-sdk.html
    """
    global _temp_auth
    import time

    # 缓存未过期
    if _temp_auth["key"] and _temp_auth["expires"] > time.time() + 60:
        return _temp_auth["key"]

    url = "http://api.weixin.qq.com/_/cos/getauth"
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            info = {
                "TmpSecretId": data.get("TmpSecretId", ""),
                "TmpSecretKey": data.get("TmpSecretKey", ""),
                "SecurityToken": data.get("Token", ""),
                "ExpiredTime": data.get("ExpiredTime", "0"),
            }
            _temp_auth["key"] = info
            _temp_auth["expires"] = int(info["ExpiredTime"]) if info["ExpiredTime"] else time.time() + 3600
            return info
    except Exception as e:
        current_app.logger.error(f"获取COS临时密钥失败: {e}")
        return None


def _get_cos_client():
    """
    懒加载 COS 客户端

    优先级：
      1. 微信云托管内 → 调用 http://api.weixin.qq.com/_/cos/getauth 获取临时密钥
      2. 自定义 COS_SECRET_ID/COS_SECRET_KEY（本地开发）
    """
    try:
        from qcloud_cos import CosConfig, CosS3Client
    except ImportError:
        return None

    region = os.environ.get("COS_REGION", "ap-shanghai")

    # 检测是否在微信云托管环境内（TENCENTCLOUD_SECRETID 由平台自动注入）
    is_wechat_cloud = bool(
        os.environ.get("TENCENTCLOUD_SECRETID") or os.environ.get("WX_CLOUDRUN_ENV_ID")
    )

    if is_wechat_cloud:
        # 方式一：微信云托管 — 使用平台自动注入的临时密钥
        secret_id = os.environ.get("TENCENTCLOUD_SECRETID", "")
        secret_key = os.environ.get("TENCENTCLOUD_SECRETKEY", "")
        token = os.environ.get("TENCENTCLOUD_SESSIONTOKEN") or None

        if secret_id and secret_key:
            return CosS3Client(
                CosConfig(
                    Region=region,
                    SecretId=secret_id,
                    SecretKey=secret_key,
                    Token=token,
                    Scheme="https",
                )
            )
        # 如果平台没注入，尝试 getauth
        auth = _get_wechat_temp_auth()
        if auth:
            return CosS3Client(
                CosConfig(
                    Region=region,
                    SecretId=auth["TmpSecretId"],
                    SecretKey=auth["TmpSecretKey"],
                    Token=auth["SecurityToken"],
                    Scheme="https",
                )
            )
    else:
        # 方式二：自定义密钥（本地开发）
        secret_id = os.environ.get("COS_SECRET_ID")
        secret_key = os.environ.get("COS_SECRET_KEY")
        if secret_id and secret_key:
            token = os.environ.get("COS_SESSION_TOKEN") or None
            return CosS3Client(
                CosConfig(
                    Region=region,
                    SecretId=secret_id,
                    SecretKey=secret_key,
                    Token=token,
                    Scheme="https",
                )
            )

    return None


def _get_bucket() -> str:
    return os.environ.get("COS_BUCKET", "")


def _gen_key(filename: str, prefix: str = "inventory") -> str:
    """生成 COS 存储路径"""
    now = datetime.now()
    ext = os.path.splitext(filename)[1].lower() or ".jpg"
    unique = uuid.uuid4().hex[:12]
    return f"{prefix}/{now.strftime('%Y%m/%d')}/{unique}{ext}"


def _get_wechat_meta_fileid(key: str) -> str:
    """
    获取文件元数据中的 fileid
    文档: https://developers.weixin.qq.com/miniprogram/dev/wxcloudservice/wxcloudrun/src/development/storage/service/cos-sdk.html

    文件缺少元数据时，小程序端无法访问！
    """
    env_id = os.environ.get("WX_CLOUDRUN_ENV_ID", "")
    if not env_id:
        return ""
    bucket = _get_bucket()
    return f"cloud://{env_id}.{bucket}.{key}/{key}"


def upload_file(file_storage, filename: str, prefix: str = "inventory") -> Optional[str]:
    """
    上传文件到 COS，返回公网访问 URL
    微信云托管环境会自动写入 x-cos-meta-fileid 元数据
    """
    client = _get_cos_client()
    bucket = _get_bucket()
    if client is None or not bucket:
        return None

    key = _gen_key(filename, prefix)
    file_content = file_storage.read()
    content_type = (
        file_storage.mimetype
        or mimetypes.guess_type(filename)[0]
        or "application/octet-stream"
    )

    # 微信云托管必须有 x-cos-meta-fileid 元数据，小程序才能访问
    extra_headers = {}
    fileid = _get_wechat_meta_fileid(key)
    if fileid:
        extra_headers["x-cos-meta-fileid"] = fileid

    try:
        client.put_object(
            Bucket=bucket,
            Body=file_content,
            Key=key,
            ContentType=content_type,
            StorageClass="STANDARD",
            **{"Metadata": {"x-cos-meta-fileid": fileid}} if fileid else {},
        )
        region = os.environ.get("COS_REGION", "ap-shanghai")
        url = f"https://{bucket}.cos.{region}.myqcloud.com/{key}"
        current_app.logger.info(f"COS上传成功: {url}")
        return url
    except Exception as e:
        current_app.logger.error(f"COS上传失败: {e}")
        return None


def upload_base64(image_data: str, filename: str = "image.jpg", prefix: str = "inventory") -> Optional[str]:
    """base64 上传图片到 COS"""
    import base64

    client = _get_cos_client()
    bucket = _get_bucket()
    if client is None or not bucket:
        return None

    if "," in image_data:
        image_data = image_data.split(",", 1)[1]

    try:
        file_content = base64.b64decode(image_data)
    except Exception as e:
        current_app.logger.error(f"base64解码失败: {e}")
        return None

    key = _gen_key(filename, prefix)
    content_type = mimetypes.guess_type(filename)[0] or "image/jpeg"
    fileid = _get_wechat_meta_fileid(key)

    try:
        client.put_object(
            Bucket=bucket,
            Body=file_content,
            Key=key,
            ContentType=content_type,
            StorageClass="STANDARD",
            **{"Metadata": {"x-cos-meta-fileid": fileid}} if fileid else {},
        )
        region = os.environ.get("COS_REGION", "ap-shanghai")
        url = f"https://{bucket}.cos.{region}.myqcloud.com/{key}"
        return url
    except Exception as e:
        current_app.logger.error(f"COS上传失败: {e}")
        return None


def delete_file(url: str) -> bool:
    """根据 URL 删除 COS 文件"""
    client = _get_cos_client()
    bucket = _get_bucket()
    if not client or not bucket or not url:
        return False

    try:
        region = os.environ.get("COS_REGION", "ap-shanghai")
        prefix = f"https://{bucket}.cos.{region}.myqcloud.com/"
        if url.startswith(prefix):
            key = url[len(prefix):]
            client.delete_object(Bucket=bucket, Key=key)
            return True
    except Exception as e:
        current_app.logger.error(f"COS删除失败: {e}")
    return False


def is_configured() -> bool:
    """检查 COS 是否可用"""
    client = _get_cos_client()
    bucket = _get_bucket()
    return client is not None and bool(bucket)
