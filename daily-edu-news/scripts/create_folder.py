#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
在 ima 知识库中创建文件夹（自动建，无需手动）。
封装 ima openapi: /openapi/wiki/v1/create_folder
鉴权：环境变量 IMA_OPENAPI_CLIENTID / IMA_OPENAPI_APIKEY
获取：https://ima.qq.com/agent-interface
"""

import os
import sys
import json
import argparse
import urllib.request


def send_ima_api_request(api_path, body_str):
    """与 ima-knowledge/upload_file.py 保持一致的鉴权与请求方式。"""
    missing = []
    if "IMA_OPENAPI_CLIENTID" not in os.environ:
        missing.append("IMA_OPENAPI_CLIENTID")
    if "IMA_OPENAPI_APIKEY" not in os.environ:
        missing.append("IMA_OPENAPI_APIKEY")
    if missing:
        raise ValueError(
            f"未设置必需的环境变量: {', '.join(missing)}\n"
            "获取方式：\n"
            "  1. 访问 https://ima.qq.com/agent-interface 获取 Client ID 和 API Key\n"
            "  2. 设置环境变量：\n"
            '     export IMA_OPENAPI_CLIENTID="your_client_id"\n'
            '     export IMA_OPENAPI_APIKEY="your_api_key"'
        )

    client_id = os.environ["IMA_OPENAPI_CLIENTID"]
    api_key = os.environ["IMA_OPENAPI_APIKEY"]

    # 校验 JSON
    try:
        json.loads(body_str)
    except json.JSONDecodeError:
        raise ValueError("JSON 格式不正确")

    url = f"https://ima.qq.com/{api_path}"
    headers = {
        "ima-openapi-clientid": client_id,
        "ima-openapi-apikey": api_key,
        "Content-Type": "application/json",
    }
    req = urllib.request.Request(
        url,
        data=body_str.encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(req) as response:
        return response.read().decode("utf-8")


def create_folder(knowledge_base_id, name, folder_id=None, kb_name=None):
    """
    创建文件夹。返回 API 原始响应（含新文件夹 media_id）。
    folder_id 为父文件夹 ID；不传则在知识库根目录创建。
    """
    body = {
        "knowledge_base_id": knowledge_base_id,
        "name": name,
    }
    if kb_name:
        body["kb_name"] = kb_name
    if folder_id:
        body["folder_id"] = folder_id
    # ensure_ascii=False 保证中文文件夹名正确传输
    return send_ima_api_request(
        "openapi/wiki/v1/create_folder", json.dumps(body, ensure_ascii=False)
    )


def main():
    parser = argparse.ArgumentParser(
        description="在 ima 知识库中创建文件夹（自动建，无需手动）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--knowledge-base-id", required=True, help="目标知识库 ID")
    parser.add_argument("--name", required=True, help="新文件夹名称")
    parser.add_argument("--folder-id", help="父文件夹 ID（不传则在根目录创建）")
    parser.add_argument("--kb-name", help="知识库名称（可选，二次校验）")

    args = parser.parse_args()
    try:
        result = create_folder(
            args.knowledge_base_id, args.name, args.folder_id, args.kb_name
        )
        # 打印完整响应，方便调用方解析 media_id
        print(result)
        sys.exit(0)
    except Exception as e:
        print(f"create_folder failed: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
