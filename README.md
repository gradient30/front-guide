# 前端设计引导助手 v2.0

整合 Material UI / DaisyUI / shadcn/ui / awesome-design-md 四大设计平台，让前端小白也能设计出优秀的 UI。

## 快速启动

```bash
cd D:\workDir\github_desktop\front-guide
pip install -r requirements.txt
python app.py
# 浏览器打开 http://localhost:5310
```

或双击 `start.bat`。

## 使用流程

1. **上传需求** — 上传 PDF/TXT/MD 需求文档，或输入项目描述
2. **选择平台** — 从 4 个设计平台中选择：
   - 🌼 DaisyUI — 最简单，纯 HTML+CSS，多主题，小白友好
   - ✨ shadcn/ui — 极简现代风格，适合 SaaS 产品
   - 📐 Material UI — Google 设计规范，适合企业级后台
   - 🎯 DESIGN.md — 40 个品牌设计系统（Claude, Linear, Stripe 等），精确复刻品牌风格
3. **设计引导** — AI 逐步引导选择主题/配色/布局/组件
4. **生成代码** — 生成完整可预览的前端代码

## 四大平台特点

| 平台 | 风格 | 适用场景 | 难度 |
|------|------|---------|------|
| DaisyUI | 简洁轻量、多主题 | 快速原型、个人项目 | 最低 |
| shadcn/ui | 极简现代、精致 | SaaS 产品、开发者工具 | 中等 |
| Material UI | 规范化、阴影层级 | 企业级后台、Dashboard | 中高 |
| DESIGN.md | 品牌复刻 | 需要特定品牌风格 | 低 |

## DESIGN.md 品牌列表

支持 40 个品牌：Claude, Linear, Vercel, Stripe, Notion, Figma, Apple, Nike, Ferrari 等。

## 技术栈

- 后端: Flask + pymupdf + requests
- 前端: TailwindCSS (CDN)
- AI: OpenAI 兼容 API (自动读取 Hermes config.yaml)
- DESIGN.md: 从 VoltAgent/awesome-design-md 仓库实时获取
