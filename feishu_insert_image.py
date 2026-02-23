# -*- coding: utf-8 -*-
"""
将图片插入飞书文档
用法: python3 feishu_insert_image.py <doc_id> <image_path> [parent_block_id]

流程：
  1. 在文档中创建空 image block（block_type=27）
  2. 拿到 image block 的 block_id
  3. 上传图片到该 block（parent_type=docx_image, parent_node=block_id）
  4. PATCH 更新 block，用 replace_image 设置 token
"""
import json
import os
import sys
import urllib.request
import urllib.parse
import mimetypes

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")
with open(CONFIG_PATH, "r") as f:
    _cfg = json.load(f)

APP_ID = _cfg.get("app_id", "")
APP_SECRET = _cfg.get("app_secret", "")
REFRESH_TOKEN = _cfg.get("refresh_token", "")


def get_tenant_token():
    data = json.dumps({"app_id": APP_ID, "app_secret": APP_SECRET}).encode()
    req = urllib.request.Request(
        "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
        data=data,
        method="POST",
    )
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read())
    return result.get("tenant_access_token", "")


def refresh_user_token():
    tenant_token = get_tenant_token()
    data = json.dumps(
        {"grant_type": "refresh_token", "refresh_token": REFRESH_TOKEN}
    ).encode()
    req = urllib.request.Request(
        "https://open.feishu.cn/open-apis/authen/v1/oidc/refresh_access_token",
        data=data,
        method="POST",
    )
    req.add_header("Authorization", f"Bearer {tenant_token}")
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read())
    token_data = result.get("data", {})
    new_refresh = token_data.get("refresh_token", "")
    if new_refresh:
        with open(CONFIG_PATH, "r") as f:
            cfg = json.load(f)
        cfg["refresh_token"] = new_refresh
        with open(CONFIG_PATH, "w") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)
    return token_data.get("access_token", "")


def create_empty_image_block(token, doc_id, parent_block_id):
    """第一步：创建空图片 block，返回 image block 的 block_id"""
    url = (
        f"https://open.feishu.cn/open-apis/docx/v1/documents/"
        f"{doc_id}/blocks/{parent_block_id}/children"
    )
    block = {"block_type": 27, "image": {}}
    data = json.dumps({"children": [block]}).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", "application/json")

    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read())
            print(
                f"[创建空图片block] code={result.get('code')}, "
                f"msg={result.get('msg')}"
            )
            if result.get("code") != 0:
                print(
                    f"  detail: "
                    f"{json.dumps(result, ensure_ascii=False)[:500]}"
                )
                return None
            # 从返回的 children 中提取 block_id
            children = result.get("data", {}).get("children", [])
            if children:
                block_id = children[0].get("block_id", "")
                return block_id
            return None
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        print(f"[创建空图片block] HTTP {e.code}: {error_body[:500]}")
        return None


def upload_image_to_block(token, image_block_id, image_path):
    """第二步：上传图片到指定的 image block"""
    file_name = os.path.basename(image_path)
    file_size = os.path.getsize(image_path)
    mime_type = mimetypes.guess_type(image_path)[0] or "image/png"

    with open(image_path, "rb") as f:
        file_data = f.read()

    boundary = "----FormBoundary7MA4YWxkTrZu0gW"

    body_parts = []
    # file_name
    body_parts.append(f"--{boundary}\r\n")
    body_parts.append(
        'Content-Disposition: form-data; name="file_name"\r\n\r\n'
    )
    body_parts.append(f"{file_name}\r\n")
    # parent_type
    body_parts.append(f"--{boundary}\r\n")
    body_parts.append(
        'Content-Disposition: form-data; name="parent_type"\r\n\r\n'
    )
    body_parts.append("docx_image\r\n")
    # parent_node = image block 的 block_id
    body_parts.append(f"--{boundary}\r\n")
    body_parts.append(
        'Content-Disposition: form-data; name="parent_node"\r\n\r\n'
    )
    body_parts.append(f"{image_block_id}\r\n")
    # size
    body_parts.append(f"--{boundary}\r\n")
    body_parts.append(
        'Content-Disposition: form-data; name="size"\r\n\r\n'
    )
    body_parts.append(f"{file_size}\r\n")
    # file 二进制
    body_parts.append(f"--{boundary}\r\n")
    body_parts.append(
        f'Content-Disposition: form-data; name="file"; '
        f'filename="{file_name}"\r\n'
    )
    body_parts.append(f"Content-Type: {mime_type}\r\n\r\n")

    body_prefix = "".join(body_parts).encode("utf-8")
    body_suffix = f"\r\n--{boundary}--\r\n".encode("utf-8")
    body = body_prefix + file_data + body_suffix

    req = urllib.request.Request(
        "https://open.feishu.cn/open-apis/drive/v1/medias/upload_all",
        data=body,
        method="POST",
    )
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header(
        "Content-Type", f"multipart/form-data; boundary={boundary}"
    )

    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read())
            print(
                f"[上传图片] code={result.get('code')}, "
                f"msg={result.get('msg')}"
            )
            if result.get("code") != 0:
                print(
                    f"  detail: "
                    f"{json.dumps(result, ensure_ascii=False)[:500]}"
                )
                return None
            file_token = result.get("data", {}).get("file_token", "")
            print(f"  file_token: {file_token}")
            return file_token
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        print(f"[上传图片] HTTP {e.code}: {error_body[:500]}")
        return None


def patch_image_block(token, doc_id, image_block_id, file_token):
    """第三步：PATCH 更新 image block，设置 token"""
    url = (
        f"https://open.feishu.cn/open-apis/docx/v1/documents/"
        f"{doc_id}/blocks/{image_block_id}"
    )
    data = json.dumps({
        "replace_image": {
            "token": file_token,
        }
    }).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="PATCH")
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", "application/json")

    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read())
            print(
                f"[PATCH图片block] code={result.get('code')}, "
                f"msg={result.get('msg')}"
            )
            if result.get("code") != 0:
                print(
                    f"  detail: "
                    f"{json.dumps(result, ensure_ascii=False)[:500]}"
                )
                return False
            return True
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        print(f"[PATCH图片block] HTTP {e.code}: {error_body[:500]}")
        return False


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(
            "用法: python3 feishu_insert_image.py "
            "<doc_id> <image_path> [parent_block_id]"
        )
        sys.exit(1)

    doc_id = sys.argv[1]
    image_path = sys.argv[2]
    parent_block_id = sys.argv[3] if len(sys.argv) > 3 else doc_id

    if not os.path.exists(image_path):
        print(f"图片文件不存在: {image_path}")
        sys.exit(1)

    print(f"文档 ID: {doc_id}")
    print(f"图片: {image_path} ({os.path.getsize(image_path)} bytes)")
    print(f"插入位置: {parent_block_id}")
    print()

    print("[1/3] 获取 token...")
    token = refresh_user_token()
    print("  token 获取成功")

    print("[2/3] 创建空图片 block...")
    image_block_id = create_empty_image_block(
        token, doc_id, parent_block_id
    )
    if not image_block_id:
        print("创建图片 block 失败")
        sys.exit(1)
    print(f"  image_block_id: {image_block_id}")

    print("[3/4] 上传图片到 block...")
    file_token = upload_image_to_block(token, image_block_id, image_path)
    if not file_token:
        print("图片上传失败")
        sys.exit(1)

    print("[4/4] PATCH 更新图片 block...")
    success = patch_image_block(token, doc_id, image_block_id, file_token)
    if success:
        print("\n图片插入成功！请在飞书中查看文档")
    else:
        print("\n图片 PATCH 失败")
