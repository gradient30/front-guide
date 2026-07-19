# 四大前端设计平台知识库

## 1. Material UI (MUI)
- **GitHub**: mui/material-ui (98.6k stars)
- **核心理念**: Google Material Design 规范的实现
- **风格特点**: 
  - 遵循 Material Design 设计语言，有明确的海拔（elevation）和阴影层级
  - 使用规范化的组件（按钮、卡片、对话框等都有标准化的交互模式）
  - 波纹动画（ripple effect）是标志性交互
  - 色彩体系基于 Material Design 色板，主色+强调色组合
- **适用场景**: 企业级后台管理系统、Dashboard、数据密集型应用、需要规范化组件库的项目
- **目标人群**: React 开发者、企业级项目团队、需要成熟稳定组件库的团队
- **难易度**: 中等偏高（需要理解 Material Design 概念，React 生态）
- **技术栈**: React + TypeScript
- **设计 token**: 主题定制系统（theme），支持暗色/亮色模式
- **生成代码时**: 使用 MUI 组件类名和样式，引入 @mui/material CDN

## 2. DaisyUI
- **GitHub**: saadeghi/daisyui (41.7k stars)
- **核心理念**: Tailwind CSS 的组件库，最流行的 Tailwind 组件方案
- **风格特点**:
  - 基于 Tailwind CSS，简洁轻量
  - 内置多套主题（light, dark, cupcake, bumblebee, emerald, corporate, synthwave, retro, etc.）
  - 组件样式用 CSS 类名即可（btn, card, badge, alert等），无需写复杂 CSS
  - 支持快速切换主题，配色方案丰富
  - 圆角风格友好，不像 Material Design 那么正式
- **适用场景**: 快速原型开发、个人项目、小型到中型 Web 应用、需要多主题切换的项目
- **目标人群**: Tailwind CSS 用户、前端初学者、追求开发效率的开发者
- **难易度**: 低（只需了解 CSS 类名，无需 JavaScript 框架）
- **技术栈**: Tailwind CSS（纯 HTML + CSS，无需 React）
- **设计 token**: daisyUI 主题系统（CSS 变量）
- **生成代码时**: 使用 daisyUI 类名 + Tailwind CDN

## 3. shadcn/ui
- **GitHub**: shadcn-ui/ui (119k stars)
- **核心理念**: 不是传统组件库，而是"复制粘贴"的组件集合，代码归你所有
- **风格特点**:
  - 极简现代风格，大量留白
  - 基于 Radix UI 原语 + Tailwind CSS 样式
  - 黑白灰为主色调，强调克制和精致
  - 组件设计精致细腻，动效流畅自然
  - 支持 CSS 变量主题定制，暗色模式优雅
  - "New York" 和 "Default" 两套风格变体
- **适用场景**: 现代 SaaS 产品、开发者工具、注重设计品质的项目、需要完全可控组件代码的团队
- **目标人群**: React/Next.js 开发者、注重设计品质的开发者、追求"owned code"的团队
- **难易度**: 中等（需要 React + Tailwind 基础）
- **技术栈**: React + Tailwind CSS + Radix UI
- **设计 token**: CSS 变量（HSL格式），支持完整主题定制
- **生成代码时**: 使用 shadcn 风格的 Tailwind 类名 + CSS 变量

## 4. awesome-design-md (VoltAgent)
- **GitHub**: VoltAgent/awesome-design-md (103k stars)
- **核心理念**: DESIGN.md 规范 — 用 Markdown 文件描述设计系统，让 AI 生成匹配的 UI
- **风格特点**:
  - 不是一个组件库，而是一套"设计语言描述规范"
  - 收集了 70+ 知名品牌的设计系统（Claude, Linear, Vercel, Stripe, Notion, Figma 等）
  - 每个 DESIGN.md 包含: 颜色、字体、间距、圆角、组件规范
  - YAML front matter（机器可读的设计 token）+ Markdown 说明
  - 可以精确复刻某个品牌的设计风格
- **适用场景**: 需要特定品牌风格的项目、想让 AI 生成一致风格 UI 的场景、有多种设计风格需求
- **目标人群**: 使用 AI 编程工具的开发者、需要品牌一致性的团队、想要精确控制设计风格的用户
- **难易度**: 低（选择一个 DESIGN.md 放入项目即可，AI 自动遵循）
- **技术栈**: 与框架无关（纯 Markdown 描述）
- **设计 token**: YAML 格式的完整设计 token 系统
- **生成代码时**: 根据选定的 DESIGN.md 中的颜色、字体、间距等 token 生成匹配的 HTML/CSS

## 平台选择引导逻辑

### 推荐决策树
1. 用户是 React 开发者 + 企业级项目 → **Material UI**
2. 用户想要快速出原型 + 不用 React → **DaisyUI**
3. 用户注重设计品质 + 现代 SaaS 风格 → **shadcn/ui**
4. 用户想要特定品牌风格 + AI 驱动 → **awesome-design-md**
5. 用户是小白 + 想快速看到效果 → **DaisyUI**（最简单）
6. 用户要企业后台管理系统 → **Material UI** 或 **shadcn/ui**

### 各平台生成代码的 CDN 引入方式
- MUI: 需要 React 运行时（较重，不推荐纯 CDN，可生成 styled HTML 模拟）
- DaisyUI: `<link href="https://cdn.jsdelivr.net/npm/daisyui@4/dist/full.min.css" rel="stylesheet">` + Tailwind CDN
- shadcn/ui: 使用 Tailwind CDN + CSS 变量模拟 shadcn 风格
- awesome-design-md: 根据选定的 DESIGN.md token 生成内联 CSS
