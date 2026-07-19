# 用户水平分级引导方案 v2（修订版）

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.
> **修订依据:** 五方专家联合评估（UX总监7.2 + 产品经理5.6 + 小白用户6.0 + 认知心理学4.5）

**Goal:** 为前端设计引导助手增加用户水平分级（引导/标准/专家），默认新手模式，顶部badge可切换，不增加流程步骤。

**Architecture:** 不在流程中增加"选择水平"步骤。默认进入引导模式（新手），在顶部导航栏放一个可点击的水平badge，用户可随时切换。后端根据水平选择不同的SYSTEM_PROMPT变体。新手模式在选项区下方保留"补充说明"输入框。水平选择持久化到localStorage（7天过期）。专业模式切换时弹出快捷入口面板。

**Tech Stack:** Flask (Python) + Vanilla JS + TailwindCSS CDN

---

## 修订要点（vs原方案）

| 原方案 | 修订方案 | 原因 |
|--------|---------|------|
| 第1步强制选水平 | 默认引导模式，无选择步骤 | 5/5专家反对前置选择 |
| 新手/高级/专业 | 引导模式/标准模式/专家模式 | PM建议，更准确的心智模型 |
| 新手只能选不能打字 | 新手有"补充说明"输入框 | 小白用户指出致命缺陷 |
| 5步流程 | 保持4步流程 | 减少决策疲劳 |
| 13个Task | 8个Task | PM建议降低成本 |
| localStorage永久 | 7天过期重评 | 认知心理学建议避免锚定 |
| 水平选择面板 | 顶部可点击badge | UX总监建议后置可选 |

---

### Task 1: 后端 — 定义3个水平的SYSTEM_PROMPT

**Objective:** 定义 guide/standard/expert 三套系统提示词

**Files:** Modify: app.py

**实现:** 将 `SYSTEM_PROMPT` 替换为 `SYSTEM_PROMPTS` 字典：

- `guide`（引导模式，替代beginner）：通俗语言、不出现术语、最多3选项、推荐DaisyUI、每步解释。**关键增加**：提示AI"用户可能通过补充说明提供业务细节，注意结合用户补充信息"
- `standard`（标准模式，替代advanced）：可用术语、3-4选项、暴露色值、允许跳过
- `expert`（专家模式，替代expert）：最少引导、可直接输入token、可跳过步骤

每个prompt末尾拼接 PLATFORMS_KB。保留 `SYSTEM_PROMPT = SYSTEM_PROMPTS["guide"]` 作默认。

**验证:** `python -c "import ast; ast.parse(open('app.py').read()); print('OK')"`

**Commit:** `git commit -m "feat: 3-level system prompts (guide/standard/expert)"`

---

### Task 2: 后端 — /api/chat接收user_level

**Objective:** chat endpoint根据user_level选择prompt，默认guide

**Files:** Modify: app.py 的 def chat()

**实现:**
1. 添加 `user_level = data.get("user_level", "guide")`
2. `system_prompt = SYSTEM_PROMPTS.get(user_level, SYSTEM_PROMPTS["guide"])`
3. messages使用system_prompt变量
4. 默认开场白根据水平差异化

**Commit:** `git commit -m "feat: /api/chat accepts user_level"`

---

### Task 3: 前端 — 顶部水平切换badge

**Objective:** 在标题栏下方放可点击的水平badge，替代水平选择面板

**Files:** Modify: static/index.html

**实现:**
1. 在标题和步骤条之间插入水平切换区域：
```html
<div class="flex items-center justify-center gap-2 mb-4">
  <span class="text-sm text-gray-400">当前模式：</span>
  <button id="levelBadge" class="text-sm px-4 py-1.5 bg-purple-100 text-purple-600 rounded-full font-medium hover:bg-purple-200 transition">🌱 引导模式</button>
</div>
```
2. 点击badge弹出3个选项的下拉菜单（引导/标准/专家）
3. 选中后更新badge文字+图标+state.userLevel
4. 如果切换到专家模式，弹出快捷入口面板
5. state对象添加 `userLevel: "guide"`（默认引导模式）

**Commit:** `git commit -m "feat: level switch badge in header"`

---

### Task 4: 前端 — 所有fetch传递user_level

**Objective:** sendMessageWithText和startChatWithPlatform传递user_level

**Files:** Modify: static/index.html

**实现:** 在两个fetch的JSON.stringify中添加 `user_level: state.userLevel || "guide"`

**Commit:** `git commit -m "feat: pass user_level in fetch requests"`

---

### Task 5: 前端 — 新手模式补充说明输入框

**Objective:** 引导模式下在选项区下方显示"补充说明"输入框

**Files:** Modify: static/index.html

**实现:**
1. 在 optionArea 之后、userInput之前插入：
```html
<div id="supplementArea" class="hidden mb-3">
  <label class="text-xs text-gray-400 block mb-1">补充说明（选填）</label>
  <input id="supplementInput" type="text" class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm" placeholder="比如：主色用品牌橙，要放3张优惠券...">
  <button id="supplementBtn" class="mt-1 text-xs text-indigo-500">添加到对话</button>
</div>
```
2. 当state.userLevel为guide时显示，其他模式隐藏
3. 点击supplementBtn时把输入内容作为用户消息发送
4. 水平切换时更新显示/隐藏

**Commit:** `git commit -m "feat: supplement input for guide mode"`

---

### Task 6: 前端 — 专家模式快捷入口

**Objective:** 切换到专家模式时弹出快捷面板

**Files:** Modify: static/index.html

**实现:**
1. 快捷面板（复用原计划设计，3个按钮：完整引导/直接生成代码/DESIGN.md模式）
2. 面板顶部加白话说明："这是为有经验的设计师准备的快捷入口，不确定可选'完整引导'"
3. 每个按钮下加一句白话说明
4. 切换到专家模式时显示，选其他模式不显示

**Commit:** `git commit -m "feat: expert mode quick access"`

---

### Task 7: 前端 — localStorage持久化+7天过期

**Objective:** 水平选择存localStorage，7天过期后重评

**Files:** Modify: static/index.html

**实现:**
```javascript
// 保存：{ level: "guide", timestamp: Date.now() }
// 读取时检查：if (Date.now() - saved.timestamp > 7*24*60*60*1000) → 忽略，用默认guide
// 重置时保留水平（用户水平不会变），但更新timestamp
```

**Commit:** `git commit -m "feat: localStorage with 7-day expiry"`

---

### Task 8: 验收测试

**验证步骤:**
1. 启动应用，默认显示引导模式badge
2. 不需要选水平，直接上传需求→选平台→AI引导（全程新手体验）
3. 点击badge切换到标准模式，验证AI回复变化（有术语、有色值）
4. 切换到专家模式，验证快捷面板弹出
5. 新手模式下补充说明输入框可见可用
6. 刷新页面，水平被记住（7天内）
7. API测试三种水平
8. 推送到远程

**Commit:** `git commit -m "test: verify 3-level grading system"`

---

## 风险评估

| 风险 | 等级 | 缓解措施 |
|------|------|---------|
| 用户不知道可以切换水平 | 低 | badge有hover效果+提示文字 |
| 专家误选后困惑 | 中 | 快捷面板有白话说明+返回引导 |
| Dunning-Kruger效应 | 中 | 默认引导模式（最保守）+7天重评 |
| token消耗增加 | 低 | 3个prompt共享PLATFORMS_KB，增量约30% |
| AI在新手模式用术语 | 低 | prompt明确禁止术语 |

## 删除的原Task（5个）
- ~~步骤条改为5步~~ → 保持4步
- ~~水平选择面板UI~~ → 改为badge
- ~~步骤流转调整~~ → 无需
- ~~重置功能清理~~ → 简化
- ~~水平标签显示~~ → 合并到badge
