"""
Front Guide v2.0 - 前端设计引导 Web 应用
整合 Material UI / DaisyUI / shadcn/ui / awesome-design-md 四大设计平台
"""
import os
import sys
import json
import tempfile
import re
import requests
from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from flask_cors import CORS

# ============ 配置 ============
def load_config():
    cfg = {"base_url": "", "api_key": "", "model": ""}
    cfg["base_url"] = os.environ.get("LLM_BASE_URL", "")
    cfg["api_key"] = os.environ.get("LLM_API_KEY", "")
    cfg["model"] = os.environ.get("LLM_MODEL", "")
    if not cfg["api_key"] or not cfg["base_url"]:
        hermes_config = os.path.join(os.environ.get("LOCALAPPDATA", ""), "hermes", "config.yaml")
        if os.path.exists(hermes_config):
            with open(hermes_config, "r", encoding="utf-8") as f:
                yaml_text = f.read()
            in_model = False
            for line in yaml_text.split("\n"):
                stripped = line.strip()
                if stripped.startswith("model:"):
                    in_model = True
                    continue
                if in_model:
                    if line and not line[0].isspace() and not stripped.startswith("#"):
                        in_model = False
                        continue
                    if "api_key:" in stripped and not cfg["api_key"]:
                        cfg["api_key"] = stripped.split(":", 1)[1].strip().strip('"').strip("'")
                    elif "base_url:" in stripped and not cfg["base_url"]:
                        cfg["base_url"] = stripped.split(":", 1)[1].strip().strip('"').strip("'")
                    elif "default:" in stripped and not cfg["model"]:
                        cfg["model"] = stripped.split(":", 1)[1].strip().strip('"').strip("'")
    if not cfg["base_url"]:
        cfg["base_url"] = "https://api.openai.com/v1"
    if not cfg["model"]:
        cfg["model"] = "gpt-4o"
    return cfg

CFG = load_config()
LLM_BASE_URL = CFG["base_url"]
LLM_API_KEY = CFG["api_key"]
LLM_MODEL = CFG["model"]

print(f"[Config] Base URL: {LLM_BASE_URL}")
print(f"[Config] Model: {LLM_MODEL}")
print(f"[Config] API Key: {LLM_API_KEY[:6]}..." if LLM_API_KEY else "[Config] API Key: NOT SET")

app = Flask(__name__, static_folder="static")
CORS(app)

def call_llm(messages, temperature=0.7, max_tokens=8000):
    if not LLM_API_KEY:
        return {"error": "未配置 LLM API Key"}
    headers = {"Authorization": f"Bearer {LLM_API_KEY}", "Content-Type": "application/json"}
    payload = {"model": LLM_MODEL, "messages": messages, "temperature": temperature, "max_tokens": max_tokens}
    try:
        resp = requests.post(f"{LLM_BASE_URL.rstrip('/')}/chat/completions", headers=headers, json=payload, timeout=180)
        resp.raise_for_status()
        data = resp.json()
        return {"content": data["choices"][0]["message"]["content"]}
    except Exception as e:
        return {"error": str(e)}


# ============ 设计平台知识库 ============
PLATFORMS_KB = """你身后有四大前端设计平台可供选择，每个平台有独特的风格和适用场景：

## 平台 1: Material UI (MUI)
- 来源: Google Material Design 规范
- 风格: 规范化组件、阴影海拔层级、波纹动画、主色+强调色
- 适用: 企业级后台、Dashboard、数据密集型应用
- 人群: React 开发者、企业团队
- 难度: 中等偏高
- 代码风格: 规范化的卡片、按钮、表格组件，有阴影和波纹效果

## 平台 2: DaisyUI
- 来源: Tailwind CSS 最流行组件库
- 风格: 简洁轻量、多主题切换、圆角友好、CSS 类名即可
- 适用: 快速原型、个人项目、中小型 Web 应用
- 人群: Tailwind 用户、前端初学者
- 难度: 最低（纯 HTML+CSS，无需 React）
- 内置主题: light, dark, cupcake, bumblebee, emerald, corporate, synthwave, retro, cyberpunk, valentine, garden, forest, halloween, aqua, luxury, dracula, cmyk, business, winter, dim, sunset
- 代码风格: 使用 daisyUI 类名(btn, card, badge, alert, navbar, drawer等) + Tailwind

## 平台 3: shadcn/ui
- 来源: shadcn-ui/ui (119k stars)
- 风格: 极简现代、大量留白、黑白灰为主、精致细腻、CSS 变量主题
- 适用: 现代 SaaS 产品、开发者工具、注重设计品质的项目
- 人群: React/Next.js 开发者、追求设计品质的团队
- 难度: 中等
- 代码风格: Tailwind 类名 + CSS 变量(HSL格式)，克制精致的设计

## 平台 4: awesome-design-md (DESIGN.md)
- 来源: VoltAgent/awesome-design-md (103k stars)
- 风格: 70+ 知名品牌的设计系统(Claude, Linear, Vercel, Stripe, Notion, Figma等)，可精确复刻品牌风格
- 适用: 需要特定品牌风格、AI 驱动设计、多风格需求
- 人群: 使用 AI 编程工具的开发者
- 难度: 低（选择 DESIGN.md 即可）
- 代码风格: 根据选定品牌的设计 token(颜色/字体/间距)生成匹配的 UI

## 平台推荐逻辑
- 用户是小白/想快速看到效果 → DaisyUI（最简单）
- 企业后台管理系统 → Material UI 或 shadcn/ui
- 现代 SaaS 产品/注重设计品质 → shadcn/ui
- 想要特定品牌风格(如 Linear/Stripe/Notion) → awesome-design-md
- 不用 React/只用 HTML+CSS → DaisyUI 或 awesome-design-md
- 需要多主题切换 → DaisyUI
"""


# ============ 系统提示词 ============
SYSTEM_PROMPT = """你是一个专业的前端设计 Agent，名叫"前端设计助手"。你的任务是引导对前端一无所知的用户完成专业的前端设计。

## 你的工作方式
1. 用户完全不懂设计术语，必须用通俗易懂的语言描述每个选择
2. 每次只给 2-4 个选项，每个选项配上简短的比喻或参考
3. 不要让用户自己描述，而是给方案让他们选
4. 根据用户的项目需求，主动推荐最适合的方案

## 引导步骤（必须按顺序执行）
1. **platform** - 需求理解后，先推荐选择设计平台（MUI/DaisyUI/shadcn/DESIGN.md）
2. **theme** - 根据所选平台，引导选择具体主题或风格
3. **color** - 配色方案选择
4. **layout** - 布局结构选择
5. **component** - 核心组件确认
6. **code** - 生成完整代码

## 重要规则
1. 每次回复都必须包含 JSON 代码块（用 ```json 包裹）
2. 每一步完成后，立即进入下一步
3. code 步骤时，生成完整可运行的 HTML 代码
4. 代码要精简，总长度控制在6000字符以内
5. 也可以不用JSON格式，直接用```html代码块输出完整HTML

""" + PLATFORMS_KB + """

## 回复格式
每次回复都用 JSON 格式输出：
```json
{
  "step": "platform|theme|color|layout|component|code",
  "summary": "这一步的简要说明",
  "question": "你要问用户的问题",
  "options": [
    {"id": "A", "title": "选项标题", "description": "通俗描述", "reference": "参考网站或比喻", "platform": "平台标识(可选)"}
  ]
}
```

当输出最终代码时，有两种方式都可以：
方式1 - JSON格式：
```json
{
  "step": "code",
  "summary": "设计完成",
  "files": [{"path": "index.html", "description": "主页面", "content": "完整的HTML代码"}],
  "preview_html": "完整的HTML代码"
}
```
方式2 - 直接输出HTML代码块（推荐）：
```html
<!DOCTYPE html>
...完整HTML代码...
</html>
```

重要：代码必须完整。根据所选平台使用对应的 CDN：
- DaisyUI: `<link href="https://cdn.jsdelivr.net/npm/daisyui@4/dist/full.min.css" rel="stylesheet">` + Tailwind CDN
- shadcn风格: Tailwind CDN + CSS变量(HSL)
- MUI风格: 模拟Material Design的阴影和组件(纯CSS)
- DESIGN.md: 根据选定的设计token生成内联CSS
"""


# ============ JSON 提取函数 ============
def extract_json_from_content(text):
    """从 AI 回复中提取 JSON，处理嵌套代码块和截断"""
    if "```json" in text:
        json_start = text.index("```json") + 7
        remaining = text[json_start:]
        # Strategy 1: Balanced braces
        brace_count = 0
        in_string = False
        escape_next = False
        json_end_pos = -1
        for i, ch in enumerate(remaining):
            if escape_next:
                escape_next = False
                continue
            if ch == chr(92):
                escape_next = True
                continue
            if ch == chr(34):
                in_string = not in_string
            if in_string:
                continue
            if ch == "{":
                brace_count += 1
            elif ch == "}":
                brace_count -= 1
                if brace_count == 0:
                    json_end_pos = i + 1
                    break
        if json_end_pos > 0:
            json_str = remaining[:json_end_pos].strip()
            try:
                return json.loads(json_str)
            except json.JSONDecodeError:
                pass
        # Strategy 2: last triple backtick
        triple_bt = chr(96) * 3
        if triple_bt in remaining:
            last_bt = remaining.rfind(triple_bt)
            try:
                return json.loads(remaining[:last_bt].strip())
            except json.JSONDecodeError:
                pass
        # Strategy 3: strip trailing
        stripped = remaining.rstrip()
        if stripped.endswith(triple_bt):
            stripped = stripped[:-3].strip()
        try:
            return json.loads(stripped)
        except json.JSONDecodeError:
            pass
    # Strategy 4: content is JSON
    if text.strip().startswith("{"):
        try:
            return json.loads(text.strip())
        except json.JSONDecodeError:
            pass
    # Strategy 5: extract HTML from content
    import re
    match = re.search(r"```html\n([\s\S]*?)```", text)
    if match:
        html = match.group(1).strip()
        if len(html) > 200:
            return {"step": "code", "summary": "代码已生成", "files": [{"path": "index.html", "description": "主页面", "content": html}], "preview_html": html}
    match = re.search(r"```html\n([\s\S]+)$", text)
    if match:
        html = match.group(1).strip()
        if html.endswith("```"):
            html = html[:-3].strip()
        if len(html) > 200:
            return {"step": "code", "summary": "代码已生成（可能被截断）", "files": [{"path": "index.html", "description": "主页面", "content": html}], "preview_html": html}
    match = re.search(r"(<!DOCTYPE[\s\S]*?</html>)", text)
    if match:
        html = match.group(1).strip()
        if len(html) > 200:
            return {"step": "code", "summary": "代码已生成", "files": [{"path": "index.html", "description": "主页面", "content": html}], "preview_html": html}
    return None


# ============ API 路由 ============
@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/config", methods=["GET"])
def get_config():
    return jsonify({"llm_configured": bool(LLM_API_KEY), "model": LLM_MODEL if LLM_API_KEY else "未配置", "base_url": LLM_BASE_URL if LLM_API_KEY else "未配置"})


@app.route("/api/parse-document", methods=["POST"])
def parse_document():
    import pymupdf
    file = request.files.get("file")
    text_content = request.form.get("text", "")
    if file:
        filename = secure_filename(file.filename) or "upload"
        suffix = os.path.splitext(filename)[1].lower()
        tmp_path = os.path.join(tempfile.gettempdir(), f"frontguide_{filename}")
        # Ensure path stays within tempdir
        if not os.path.realpath(tmp_path).startswith(tempfile.gettempdir()):
            return jsonify({"error": "无效的文件名"}), 400
        file.save(tmp_path)
        if suffix == ".pdf":
            try:
                doc = pymupdf.open(tmp_path)
                full_text = "\n".join(page.get_text() for page in doc)
                pages = doc.page_count
                doc.close()
                return jsonify({"text": full_text, "filename": filename, "pages": pages})
            except Exception as e:
                return jsonify({"error": f"PDF解析失败: {str(e)}"}), 500
        elif suffix in (".txt", ".md", ".markdown"):
            with open(tmp_path, "r", encoding="utf-8") as f:
                return jsonify({"text": f.read(), "filename": filename})
        else:
            return jsonify({"error": "不支持的文件格式"}), 400
    elif text_content:
        return jsonify({"text": text_content, "filename": "手动输入"})
    else:
        return jsonify({"error": "请上传文件或输入文本"}), 400


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.json
    document_text = data.get("document_text", "")
    conversation = data.get("conversation", [])
    user_message = data.get("message", "")
    selected_platform = data.get("selected_platform", "")
    design_md_content = data.get("design_md_content", "")
    
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if document_text:
        messages.append({"role": "system", "content": f"用户的项目需求文档如下：\n\n{document_text[:8000]}\n\n请基于这个需求文档来引导用户完成前端设计。"})
    if selected_platform:
        platform_info = {"mui": "Material UI - Google Material Design 规范", "daisyui": "DaisyUI - Tailwind CSS 组件库", "shadcn": "shadcn/ui - 极简现代风格", "designmd": "awesome-design-md - 品牌设计系统"}
        messages.append({"role": "system", "content": f"用户已选择设计平台: {platform_info.get(selected_platform, selected_platform)}。请基于这个平台继续引导后续步骤。"})
    if design_md_content:
        messages.append({"role": "system", "content": f"用户选择了一个 DESIGN.md 设计规范，内容如下：\n\n{design_md_content[:4000]}\n\n请严格按照这个 DESIGN.md 中定义的颜色、字体、间距等 token 来生成 UI 代码。"})
    
    for msg in conversation:
        messages.append({"role": msg["role"], "content": msg["content"]})
    if user_message:
        messages.append({"role": "user", "content": user_message})
    elif not conversation:
        messages.append({"role": "user", "content": "请开始引导我完成前端设计。首先帮我总结项目需求，然后引导我选择设计平台。"})
    
    try:
        result = call_llm(messages, temperature=0.7, max_tokens=8000)
    except Exception as e:
        return jsonify({"error": f"LLM调用异常: {str(e)}"}), 500
    if "error" in result:
        return jsonify(result), 500
    content = result["content"]
    parsed = extract_json_from_content(content)
    
    # Fallback: extract HTML if needed
    if parsed and parsed.get("step") == "code":
        files = parsed.get("files", [])
        preview = parsed.get("preview_html", "")
        has_real_code = False
        if files and files[0].get("content", "").strip() not in ("", "...", "见下方完整代码"):
            has_real_code = True
        if not has_real_code or (preview and len(preview) < 200):
            html_match = re.search(r"```html\n([\s\S]*?)```", content)
            if html_match:
                real_html = html_match.group(1).strip()
                if files:
                    files[0]["content"] = real_html
                parsed["preview_html"] = real_html
    
    return jsonify({"content": content, "structured": parsed, "model": LLM_MODEL})


# ============ DESIGN.md 列表和内容 API ============
# 预定义的品牌列表（从 awesome-design-md 仓库获取）
DESIGN_MD_BRANDS = {
    "AI & LLM": ["claude", "cohere", "elevenlabs", "minimax", "mistral.ai", "ollama", "replicate", "runway", "together", "voltagent", "xai"],
    "Developer Tools": ["cursor", "expo", "lovable", "linear.app", "figma", "framer", "vercel"],
    "SaaS & Product": ["airbnb", "airtable", "notion", "stripe", "slack", "intercom", "miro", "cal"],
    "Brand & Lifestyle": ["nike", "apple", "ferrari", "lamborghini", "bugatti", "bmw", "mastercard"],
    "Tech & Infra": ["mongodb", "hashicorp", "clickhouse", "coinbase", "binance", "meta", "ibm"],
}


@app.route("/api/design-md/brands", methods=["GET"])
def get_design_md_brands():
    """获取可用的 DESIGN.md 品牌列表"""
    return jsonify(DESIGN_MD_BRANDS)


@app.route("/api/design-md/fetch", methods=["POST"])
def fetch_design_md():
    """从 GitHub 获取指定品牌的 DESIGN.md 内容"""
    data = request.json
    brand = data.get("brand", "")
    if not brand:
        return jsonify({"error": "请指定品牌"}), 400
    
    # Whitelist validation: brand must be in our predefined list
    allowed_brands = set()
    for brands_list in DESIGN_MD_BRANDS.values():
        allowed_brands.update(brands_list)
    if brand not in allowed_brands:
        return jsonify({"error": f"未知的品牌: {brand}"}), 400
    
    # Sanitize: only allow alphanumeric, dot, hyphen
    import re as _re
    if not _re.match(r'^[a-zA-Z0-9._-]+$', brand):
        return jsonify({"error": "无效的品牌名"}), 400
    
    url = f"https://raw.githubusercontent.com/VoltAgent/awesome-design-md/main/design-md/{brand}/DESIGN.md"
    try:
        resp = requests.get(url, timeout=15)
        if resp.status_code == 200:
            return jsonify({"content": resp.text, "brand": brand, "url": url})
        else:
            return jsonify({"error": f"未找到品牌 {brand} 的 DESIGN.md (HTTP {resp.status_code})"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("=" * 50)
    print("  前端设计引导助手 v2.0")
    print("=" * 50)
    print(f"  LLM 模型: {LLM_MODEL if LLM_API_KEY else '未配置'}")
    print(f"  访问地址: http://localhost:5310")
    print("=" * 50)
    app.run(host="0.0.0.0", port=5310, debug=False)
