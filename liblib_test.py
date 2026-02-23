# -*- coding: utf-8 -*-
"""
liblib API 连通性测试
验证签名生成和 text2img 接口是否正常
"""
import hashlib
import hmac
import base64
import json
import os
import time
import uuid
import urllib.request

# 读取配置
CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")
with open(CONFIG_PATH, "r") as f:
    _cfg = json.load(f)

ACCESS_KEY = _cfg.get("liblib_access_key", "")
SECRET_KEY = _cfg.get("liblib_secret_key", "")

BASE_URL = "https://openapi.liblibai.cloud"


def generate_signature(uri):
    """生成 HMAC-SHA1 签名"""
    timestamp = str(int(time.time() * 1000))
    nonce = str(uuid.uuid4()).replace("-", "")

    # 拼接待签名字符串：URI & Timestamp & SignatureNonce
    sign_str = "&".join((uri, timestamp, nonce))
    signature = (
        base64.urlsafe_b64encode(
            hmac.new(
                SECRET_KEY.encode("utf-8"),
                sign_str.encode("utf-8"),
                hashlib.sha1,
            ).digest()
        )
        .rstrip(b"=")
        .decode("utf-8")
    )

    return {
        "AccessKey": ACCESS_KEY,
        "Signature": signature,
        "Timestamp": timestamp,
        "SignatureNonce": nonce,
    }


def api_request(uri, body=None):
    """发送 API 请求"""
    params = generate_signature(uri)
    query = "&".join(f"{k}={urllib.parse.quote(str(v))}" for k, v in params.items())
    url = f"{BASE_URL}{uri}?{query}"

    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read())
            return result
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        print(f"HTTP {e.code}: {error_body[:500]}")
        return None
    except Exception as e:
        print(f"请求失败: {e}")
        return None


import urllib.parse

# === 测试 1：提交一个简单的文生图任务 ===
print("=" * 50)
print("测试 liblib API 连通性")
print(f"AccessKey: {ACCESS_KEY[:8]}...")
print("=" * 50)

# 用一个简单的 prompt 测试
test_body = {
    "generateParams": {
        "prompt": "a clean minimalist tech illustration, blue gradient background, AI robot icon, flat design, 4k",
        "negativePrompt": "blurry, low quality, text, watermark",
        "steps": 20,
        "cfgScale": 7.0,
        "width": 768,
        "height": 512,
        "imgCount": 1,
        "seed": -1,
        "samplerName": "Euler a",
    }
}

print("\n[1/3] 提交文生图任务...")
uri_text2img = "/api/generate/webui/text2img"
result = api_request(uri_text2img, test_body)

if result:
    print(f"返回结果: {json.dumps(result, ensure_ascii=False)[:500]}")

    # 检查返回码
    if result.get("code") != 0:
        print(f"API 返回错误: code={result.get('code')}, msg={result.get('msg')}")
        exit(1)

    # 尝试获取任务 ID
    data = result.get("data") or {}
    generate_uuid = data.get("generateUuid", "") if isinstance(data, dict) else str(data)
    if not generate_uuid and isinstance(data, dict):
        generate_uuid = data.get("uuid", "")

    if generate_uuid:
        print(f"任务 ID: {generate_uuid}")

        # 等待生成
        print("\n[2/3] 等待 20 秒后查询结果...")
        time.sleep(20)

        # 查询状态
        print("[3/3] 查询生图状态...")
        uri_status = "/api/generate/webui/status"
        status_body = {"generateUuid": generate_uuid}
        status_result = api_request(uri_status, status_body)

        if status_result:
            print(f"状态结果: {json.dumps(status_result, ensure_ascii=False)[:800]}")

            # 尝试提取图片 URL
            images = status_result.get("data", {}).get("images", [])
            if not images:
                images = status_result.get("data", {}).get("generateImages", [])
            if images:
                print(f"\n生成成功！图片数量: {len(images)}")
                for i, img in enumerate(images):
                    img_url = img if isinstance(img, str) else img.get("imageUrl", img.get("url", ""))
                    print(f"  图片 {i+1}: {img_url}")
            else:
                print("图片还在生成中，或返回格式不同，请检查返回数据")
        else:
            print("状态查询失败")
    else:
        print("未获取到任务 ID，请检查返回数据结构")
else:
    print("API 请求失败，请检查 AccessKey 和 SecretKey")
