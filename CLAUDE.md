# 🌙 睡前故事电台「只给你听」— 开发工作手册

## 项目定位

私人专属睡前故事网站。男友录制音频上传，女友手机收听。支持 PWA 添加到桌面。
新增 AI 故事创作功能：通过对话让 AI 生成专属睡前故事脚本，男友照着录音。

完整设计方案见：`文档/project_design_v2.md`（遇到细节不确定时以此为准）

---

## 技术栈

- 后端：Python 3.11 + FastAPI + SQLAlchemy 2.0 + alembic + MySQL 8.0
- 前端：Vue 3 (Composition API + `<script setup>`) + Vite 5 + Vue Router 4 + Pinia + axios
- AI：openai SDK（接入 DeepSeek，base_url 指向 DeepSeek）
- 部署：Docker Compose（frontend=Nginx, backend=uvicorn, db=MySQL）

---

## AI 故事默认设定

- 默认主角：**小兔子**（女主）和**小狐狸**（男主）
- 默认背景：**森林小屋附近**，四季变换，温馨治愈
- 默认风格：浪漫温馨，语言细腻，适合睡前朗读
- 系统 Prompt 中必须内置这个设定，用户可以在生成时覆盖

---

## 任务列表（严格按顺序执行）

### Phase 0 — 项目初始化
- [ ] 初始化 Git 仓库（`git init`），提交初始 commit
- [ ] 确认 `.gitignore` 存在且包含 `.env`、`backend/media/`、`frontend/node_modules/`、`frontend/dist/`
- [ ] 确认 `.env` 存在（已有，不要覆盖）
- [ ] 创建 `PROGRESS.md` 记录工作日志

**完成标准：** `git status` 干净，`.env` 不在 tracked 文件里

---

### Phase 1 — 后端基础框架
- [ ] `backend/config.py`：用 pydantic-settings 读取 `.env`，暴露所有配置项
- [ ] `backend/database.py`：SQLAlchemy async engine + SessionLocal
- [ ] `backend/models.py`：4张表（stories / reactions / comments / ai_stories / ai_conversations）
- [ ] `backend/schemas.py`：所有表的 Pydantic schema（Create / Response / List）
- [ ] `backend/main.py`：FastAPI 入口，挂载所有 router，配置 CORS，挂载 `/media` 静态目录
- [ ] `alembic` 初始化，生成第一个迁移文件，能跑通 `alembic upgrade head`
- [ ] `requirements.txt` 更新完整

**完成标准：** `uvicorn backend.main:app --reload` 启动无报错，访问 `http://localhost:8000/docs` 能看到 Swagger

---

### Phase 2 — 后端 API 实现
- [ ] `backend/routers/auth.py`：POST `/api/auth/verify`，验证 PIN，返回 JWT token（24小时有效）
- [ ] `backend/routers/stories.py`：故事 CRUD + 播放计数 + 日历接口（见设计文档第五章）
- [ ] `backend/routers/comments.py`：留言 CRUD + 未读统计 + 标记已读
- [ ] `backend/routers/reactions.py`：表情统计 + 添加表情
- [ ] `backend/routers/upload.py`：音频上传（最大200MB）+ 封面图上传（最大5MB），流式传输音频（range request）
- [ ] `backend/routers/ai.py`：AI 对话接口（SSE流式）+ 草稿 CRUD（见设计文档第五章）
- [ ] `backend/services/ai_service.py`：DeepSeek 适配层，系统 Prompt 内置小兔子和小狐狸设定，支持流式输出
- [ ] `backend/utils/audio.py`：获取音频时长工具函数

**完成标准：** 用 curl 能测通以下接口：
```bash
# PIN 验证
curl -X POST http://localhost:8000/api/auth/verify -H "Content-Type: application/json" -d '{"pin":"ljr20210526"}'
# 获取故事列表
curl http://localhost:8000/api/stories
# 健康检查
curl http://localhost:8000/health
```

---

### Phase 3 — 前端项目初始化
- [ ] `cd frontend && pnpm create vite . --template vue` 初始化（如已有 package.json 则跳过）
- [ ] 安装依赖：vue-router@4, pinia, axios, vite-plugin-pwa
- [ ] `frontend/vite.config.js`：配置开发代理（`/api` → `localhost:8000`，`/media` → `localhost:8000`）
- [ ] `frontend/src/router/index.js`：配置6个路由，`/upload` 和 `/ai-story` 加路由守卫（未登录弹 PIN 弹层）
- [ ] `frontend/src/stores/auth.js`：PIN 验证状态，token 存 localStorage
- [ ] `frontend/src/stores/player.js`：播放器全局状态，进度存 localStorage
- [ ] `frontend/src/stores/ai.js`：AI 生成状态，streamingContent 响应式
- [ ] `frontend/src/api/index.js`：axios 实例 + 所有接口函数，自动带 Authorization header
- [ ] `frontend/src/assets/styles/main.css`：CSS 变量（色彩系统，见设计文档第七章）
- [ ] `frontend/src/components/common/NavBar.vue`：底部导航栏，5个图标
- [ ] `frontend/src/components/common/TopBar.vue`：顶部标题栏
- [ ] `frontend/src/components/common/PinModal.vue`：PIN 输入弹层

**完成标准：** `pnpm dev` 启动，浏览器访问 `http://localhost:5173` 能看到页面（有导航栏），无控制台报错

---

### Phase 4 — 前端核心页面
- [ ] `HomeView.vue`：今日故事大卡片 + 月历组件 + 连续收听统计 + 最近5条故事
- [ ] `StoryView.vue`：封面旋转动画 + 音频播放器（进度/倍速/定时）+ 表情反应 + 留言区
- [ ] `ListView.vue`：搜索框（防抖）+ 系列标签筛选 + 无限滚动列表
- [ ] `BoardView.vue`：留言筛选 + 留言列表（未读高亮）
- [ ] `UploadView.vue`：PIN 验证 → 上传表单（含进度条）+ 已上传列表 + 从AI草稿导入入口
- [ ] `AiStoryView.vue`：参数表单 + SSE 流式对话区 + 结果展示 + 草稿抽屉
- [ ] `frontend/src/components/story/AudioPlayer.vue`：完整播放器组件
- [ ] `frontend/src/components/story/StoryCard.vue`：故事卡片组件
- [ ] `frontend/src/components/calendar/MonthCalendar.vue`：月历组件
- [ ] `frontend/src/components/ai/GenerateForm.vue`：AI 参数表单
- [ ] `frontend/src/components/ai/ChatBubble.vue`：对话气泡
- [ ] `frontend/src/components/ai/StoryResult.vue`：生成结果展示
- [ ] `frontend/src/components/ai/DraftDrawer.vue`：草稿抽屉

**完成标准：** `pnpm build` 无报错；在浏览器中能完成以下操作：
- 首页能看到故事列表（或空状态）
- 能进入上传页（输入 PIN 后）
- 能进入 AI 创作页（输入 PIN 后）
- 手机浏览器打开，底部导航栏正常显示

---

### Phase 5 — PWA 配置
- [ ] `vite.config.js` 配置 vite-plugin-pwa：name="只给你听"，short_name="睡前故事"，theme_color="#0f1b2d"
- [ ] 生成月亮形 SVG 图标，导出 192x192 和 512x512 PNG 到 `frontend/public/icons/`
- [ ] Service Worker 缓存策略：静态资源缓存，音频不缓存，离线显示提示页

**完成标准：** Chrome DevTools → Application → Manifest 能正常显示，Service Worker 已注册

---

### Phase 6 — Docker 配置（⏸ 暂缓，本地环境 Docker 待修复后再做）

> 跳过此 Phase，直接进入 Phase 7。

---

### Phase 7 — 收尾
- [ ] 完整 `README.md`（本地开发启动 + Docker 部署 + API Key 配置说明）
- [ ] 在 `PROGRESS.md` 写「所有任务完成」，附上完成时间

---

## 工作规则（必须遵守）

1. **严格按 Phase 顺序**，上一个 Phase 的完成标准未达到，不得开始下一个
2. **每个文件写完立刻验证**，不要积累一堆再测试
3. **测试失败时**，读完整报错信息，定位根因，修复后重新验证，不要绕过
4. **设计文档未说清楚的细节**，参考业界主流实现自行决策，在 PROGRESS.md 记录决策原因，继续工作，不要停下来等待
5. **遇到依赖冲突或版本问题**，选择稳定的 LTS 版本，记录在 PROGRESS.md
6. **不要修改 `.env` 文件**（已有真实配置），不要把密钥写进代码
7. **每完成一个 Phase**，在 PROGRESS.md 追加一条记录：`[Phase X] 完成于 HH:MM，遇到的问题：xxx，解决方案：xxx`

---

## 关键配置值（从 .env 读取，不要硬编码）

- 数据库：见 `.env`
- PIN 码：见 `.env`（用于验证上传/AI创作页面访问权限）
- DeepSeek API Key：见 `.env`（`DEEPSEEK_API_KEY`，需用户自行填写）
- AI Provider：`deepseek`，model：`deepseek-chat`，base_url：`https://api.deepseek.com`

---

## 目录结构参考

详见 `文档/project_design_v2.md` 第三章。目录骨架已创建完毕，直接在对应位置创建文件即可。

---

*工作手册版本：1.0 | 2026-05-25*





# 工作补充：

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.
