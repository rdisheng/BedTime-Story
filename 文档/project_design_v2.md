# 🌙 睡前故事电台「只给你听」— 完整项目设计方案 v2.0

> 版本：2.1 | 更新于 2026-05-25
> 在 v1.0 基础上新增「AI 故事创作助手」模块；前端升级为 Vue 3

---

## 一、项目概述

这是一个**私人专属睡前故事电台网站**，男友录制睡前故事音频，女友可以在手机浏览器上在线收听。

**v2.0 新增核心亮点：AI 故事创作助手**

男友不知道讲什么故事？让 AI 帮你写！通过对话告诉 AI 你的想法（比如「写一个我们在海边散步的浪漫故事」），AI 生成专属故事脚本，男友照着录音上传，就是独一无二的睡前礼物。

**支持的 AI 大模型：**
- DeepSeek（国内访问友好，价格低廉，推荐）
- Claude（Anthropic，文学质量高）
- OpenAI GPT-4o（通用能力强）
- 可通过配置随时切换，架构统一

---

## 二、技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python 3.11 + FastAPI |
| 数据库 | MySQL 8.0 |
| ORM | SQLAlchemy 2.0 + alembic |
| 音频存储 | 本地文件系统（/media 目录） |
| **前端框架** | **Vue 3（Composition API + `<script setup>`）** |
| **构建工具** | **Vite 5** |
| **路由** | **Vue Router 4** |
| **状态管理** | **Pinia** |
| **HTTP 客户端** | **axios** |
| **前端包管理** | **pnpm** |
| PWA | vite-plugin-pwa（manifest + service worker 自动生成） |
| 反向代理 | Nginx 配置文件 |
| 后端依赖管理 | pip + requirements.txt |
| **AI 接入** | **openai SDK（兼容 DeepSeek/Claude/OpenAI 多provider）** |
| **流式输出** | **FastAPI StreamingResponse + SSE（Server-Sent Events）** |

---

## 三、项目目录结构

```
bedtime-story/
├── backend/
│   ├── main.py                      # FastAPI 入口
│   ├── config.py                    # 配置（数据库连接、密钥、AI 配置等）
│   ├── database.py                  # 数据库连接
│   ├── models.py                    # SQLAlchemy 数据模型
│   ├── schemas.py                   # Pydantic 数据校验
│   ├── routers/
│   │   ├── stories.py               # 故事相关 API
│   │   ├── comments.py              # 留言相关 API
│   │   ├── reactions.py             # 表情反应 API
│   │   └── ai.py                    # ★ AI 对话与故事生成 API
│   ├── services/
│   │   └── ai_service.py            # ★ AI Provider 适配层（DeepSeek/Claude/OpenAI）
│   ├── utils/
│   │   └── audio.py                 # 音频处理工具
│   ├── media/                       # 音频和封面图存储目录
│   └── alembic/                     # 数据库迁移
├── frontend/                        # Vue 3 前端项目
│   ├── src/
│   │   ├── main.js                  # Vue 应用入口
│   │   ├── App.vue                  # 根组件（含路由出口）
│   │   ├── router/
│   │   │   └── index.js             # Vue Router 路由配置
│   │   ├── stores/
│   │   │   ├── auth.js              # PIN 验证状态（Pinia）
│   │   │   ├── player.js            # 播放器状态（Pinia）
│   │   │   └── ai.js                # ★ AI 生成状态（Pinia）
│   │   ├── api/
│   │   │   └── index.js             # axios 封装 + 所有接口定义
│   │   ├── views/
│   │   │   ├── HomeView.vue         # 首页
│   │   │   ├── StoryView.vue        # 播放页
│   │   │   ├── ListView.vue         # 故事列表页
│   │   │   ├── UploadView.vue       # 上传管理页（PIN 保护）
│   │   │   ├── BoardView.vue        # 留言板页
│   │   │   └── AiStoryView.vue      # ★ AI 故事创作助手页（PIN 保护）
│   │   ├── components/
│   │   │   ├── common/
│   │   │   │   ├── NavBar.vue       # 底部导航栏（5个图标）
│   │   │   │   ├── TopBar.vue       # 顶部标题栏
│   │   │   │   └── PinModal.vue     # PIN 验证弹层
│   │   │   ├── story/
│   │   │   │   ├── StoryCard.vue    # 故事卡片（列表/首页复用）
│   │   │   │   ├── AudioPlayer.vue  # 音频播放器（进度/倍速/定时）
│   │   │   │   ├── ReactionBar.vue  # 表情反应区
│   │   │   │   └── CommentList.vue  # 留言列表 + 输入框
│   │   │   ├── calendar/
│   │   │   │   └── MonthCalendar.vue # 月历组件
│   │   │   └── ai/
│   │   │       ├── GenerateForm.vue  # ★ 故事参数填写表单
│   │   │       ├── ChatBubble.vue    # ★ 对话气泡（用户/AI）
│   │   │       ├── StoryResult.vue   # ★ 生成结果展示 + 操作按钮
│   │   │       └── DraftDrawer.vue   # ★ 草稿列表侧抽屉
│   │   ├── assets/
│   │   │   ├── styles/
│   │   │   │   ├── main.css         # 全局样式 + CSS 变量（色彩系统）
│   │   │   │   └── player.css       # 播放器专属样式
│   │   │   └── icons/               # SVG 图标
│   │   └── utils/
│   │       └── index.js             # 工具函数（时间格式化、字数统计等）
│   ├── public/
│   │   └── icons/                   # PWA 图标（192x192 / 512x512）
│   ├── index.html                   # Vite 入口 HTML
│   ├── vite.config.js               # Vite 配置（含开发环境后端代理）
│   └── package.json
├── nginx/
│   └── bedtime-story.conf           # Nginx 配置文件（生产用，含反代和 SSL）
├── docker/
│   ├── backend.Dockerfile           # 后端镜像构建文件
│   └── frontend.Dockerfile          # 前端多阶段构建文件（build + nginx serve）
├── docker-compose.yml               # 生产环境编排（db + backend + frontend）
├── docker-compose.dev.yml           # 本地开发编排（仅启动 db，前后端本地跑）
├── .env.example                     # 环境变量模板（提交到 Git）
├── .env                             # 实际环境变量（加入 .gitignore，不提交）
├── .gitignore                       # Git 忽略规则
├── requirements.txt
├── README.md
└── init_db.sql                      # 数据库初始化 SQL
```

---

## 四、数据库设计（MySQL）

### 原有表（v1.0）

#### stories 表
```sql
CREATE TABLE stories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(100) NOT NULL COMMENT '故事标题',
    description TEXT COMMENT '简介',
    audio_url VARCHAR(255) NOT NULL COMMENT '音频文件路径',
    cover_url VARCHAR(255) COMMENT '封面图路径',
    series VARCHAR(50) DEFAULT '默认' COMMENT '系列分类',
    duration INT COMMENT '时长（秒）',
    play_count INT DEFAULT 0 COMMENT '播放次数',
    ai_story_id INT DEFAULT NULL COMMENT '关联的 AI 生成故事（可选）',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

#### reactions 表
```sql
CREATE TABLE reactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    story_id INT NOT NULL,
    emoji VARCHAR(10) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (story_id) REFERENCES stories(id) ON DELETE CASCADE
);
```

#### comments 表
```sql
CREATE TABLE comments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    story_id INT NOT NULL,
    nickname VARCHAR(30) DEFAULT '小可爱',
    content VARCHAR(500) NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (story_id) REFERENCES stories(id) ON DELETE CASCADE
);
```

---

### ★ 新增表（v2.0 AI 模块）

#### ai_stories 表（AI 生成的故事脚本）
```sql
CREATE TABLE ai_stories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(100) NOT NULL COMMENT '故事标题（AI 生成或手动填写）',
    content LONGTEXT NOT NULL COMMENT 'AI 生成的故事正文',
    style VARCHAR(50) DEFAULT '浪漫' COMMENT '风格：浪漫/童话/奇幻/温馨/治愈',
    length_type VARCHAR(20) DEFAULT '中篇' COMMENT '篇幅：短篇/中篇/长篇',
    custom_params JSON COMMENT '自定义参数（人名/地点/主题词等）',
    ai_provider VARCHAR(30) DEFAULT 'deepseek' COMMENT '使用的 AI 模型',
    status VARCHAR(20) DEFAULT 'draft' COMMENT 'draft草稿/recorded已录制',
    linked_story_id INT DEFAULT NULL COMMENT '对应已录制上传的 story id',
    word_count INT DEFAULT 0 COMMENT '字数',
    estimated_duration INT DEFAULT 0 COMMENT '预估朗读时长（秒，按每分钟150字估算）',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (linked_story_id) REFERENCES stories(id) ON DELETE SET NULL
);
```

#### ai_conversations 表（对话历史记录）
```sql
CREATE TABLE ai_conversations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ai_story_id INT DEFAULT NULL COMMENT '关联的故事草稿（可为空，表示独立对话）',
    role VARCHAR(20) NOT NULL COMMENT 'user/assistant/system',
    content TEXT NOT NULL COMMENT '消息内容',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (ai_story_id) REFERENCES ai_stories(id) ON DELETE CASCADE
);
```

---

## 五、后端 API 设计

Base URL: `http://localhost:8000/api`

### 原有接口（v1.0）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /stories | 获取故事列表（分页、系列筛选） |
| GET | /stories/{id} | 获取单个故事详情 |
| POST | /stories | 上传新故事（需要 PIN 验证） |
| PUT | /stories/{id} | 编辑故事信息（需要 PIN 验证） |
| DELETE | /stories/{id} | 删除故事（需要 PIN 验证） |
| POST | /stories/{id}/play | 增加播放次数 |
| GET | /stories/calendar/{year}/{month} | 获取某月有故事的日期 |
| GET | /stories/{id}/comments | 获取留言 |
| POST | /stories/{id}/comments | 发表留言 |
| GET | /comments/unread-count | 获取未读留言数（需 PIN） |
| PUT | /comments/{id}/read | 标记留言已读（需 PIN） |
| GET | /stories/{id}/reactions | 获取表情统计 |
| POST | /stories/{id}/reactions | 添加表情反应 |
| POST | /upload/audio | 上传音频文件 |
| POST | /upload/cover | 上传封面图片 |
| POST | /auth/verify | 验证 PIN 码 |

---

### ★ 新增接口（v2.0 AI 模块，均需 PIN 验证）

#### AI 对话接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /ai/chat | 发送对话消息，**流式返回**（SSE），AI 实时打字输出 |
| POST | /ai/chat/story | 一键生成完整故事（含标题+正文+简介），流式返回 |

**POST /ai/chat 请求体：**
```json
{
  "ai_story_id": 1,          // 可选，关联草稿 id（续写已有对话）
  "message": "帮我写一个我们在海边看日落的浪漫故事",
  "style": "浪漫",            // 风格：浪漫/童话/奇幻/温馨/治愈
  "length_type": "中篇",      // 篇幅：短篇(500字)/中篇(1000字)/长篇(1500字)
  "custom_params": {
    "character_a": "小明",    // 男主角名字（可填写男友名）
    "character_b": "小美",    // 女主角名字（可填写女友名）
    "location": "海边小镇",   // 故事发生地点
    "theme_keywords": ["温柔", "星空", "初见"]  // 主题关键词
  }
}
```

**流式响应（SSE）格式：**
```
data: {"type": "content", "delta": "从前，在一个"}
data: {"type": "content", "delta": "宁静的海边小镇..."}
data: {"type": "done", "ai_story_id": 1, "word_count": 1024}
```

#### AI 故事草稿管理

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /ai/stories | 获取所有 AI 生成的故事草稿列表 |
| GET | /ai/stories/{id} | 获取某个故事草稿详情（含对话历史） |
| POST | /ai/stories | 手动保存故事草稿（不经过 AI） |
| PUT | /ai/stories/{id} | 编辑草稿（修改标题/内容） |
| DELETE | /ai/stories/{id} | 删除草稿 |
| POST | /ai/stories/{id}/mark-recorded | 标记为已录制，关联已上传的 story_id |
| POST | /ai/stories/{id}/regenerate | 基于同样参数重新生成故事 |

**GET /ai/stories 返回示例：**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "title": "海边的约定",
      "style": "浪漫",
      "length_type": "中篇",
      "word_count": 1024,
      "estimated_duration": 410,
      "status": "draft",
      "ai_provider": "deepseek",
      "created_at": "2026-05-25T22:00:00"
    }
  ]
}
```

---

## 六、AI 服务层设计（services/ai_service.py）

采用统一适配层，后端一套代码，切换 provider 只需改 `.env` 配置：

```python
# 支持的 Provider
PROVIDERS = {
    "deepseek": {
        "base_url": "https://api.deepseek.com",
        "model": "deepseek-chat",
        "env_key": "DEEPSEEK_API_KEY"
    },
    "claude": {
        "base_url": "https://api.anthropic.com/v1",
        "model": "claude-sonnet-4-6",
        "env_key": "CLAUDE_API_KEY"
    },
    "openai": {
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4o",
        "env_key": "OPENAI_API_KEY"
    }
}
```

**系统 Prompt（中文睡前故事专属）：**

AI 会被设定为「温柔的故事讲述者」角色，专门创作：
- 语言温柔细腻，适合睡前朗读
- 节奏舒缓，画面感强
- 以爱情/温情为主基调
- 结尾留有余韵，不过于圆满（让听者带着美好入睡）
- 可以自然融入用户提供的人名、地点等细节

---

## 七、前端页面设计（Vue 3）

### 全局设计规范

**色彩系统（定义在 `src/assets/styles/main.css`）：**
```css
--bg-primary: #0f1b2d;        /* 深夜蓝背景 */
--bg-secondary: #1a2d45;      /* 卡片背景 */
--bg-card: #1e3352;           /* 深色卡片 */
--accent-moon: #f5d76e;       /* 月光黄主色 */
--accent-soft: #a8d8ea;       /* 柔和天蓝 */
--accent-ai: #b8a9e8;         /* ★ AI 紫色调 */
--text-primary: #f0f0f0;
--text-secondary: #9ab0c8;
--text-muted: #5a7a94;
--border-color: #2a4060;
```

**路由配置（Vue Router 4）：**

| 路由路径 | 组件 | 说明 |
|---------|------|------|
| `/` | `HomeView.vue` | 首页 |
| `/story/:id` | `StoryView.vue` | 播放页 |
| `/list` | `ListView.vue` | 故事列表 |
| `/board` | `BoardView.vue` | 留言板 |
| `/ai-story` | `AiStoryView.vue` | AI 创作（PIN 路由守卫） |
| `/upload` | `UploadView.vue` | 上传管理（PIN 路由守卫） |

PIN 路由守卫写在 `router/index.js` 中，检查 `authStore.isAuthenticated`，未验证则弹出 `PinModal`。

**导航栏（`NavBar.vue`，底部固定，5个图标）：**
- 首页 / 列表 / 留言 / ★AI创作 / 上传

**状态管理（Pinia Stores）：**

```js
// stores/auth.js — PIN 验证
const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('pin_token') || '')
  const isAuthenticated = computed(() => !!token.value)
  async function verify(pin) { /* 调用 /api/auth/verify */ }
  return { token, isAuthenticated, verify }
})

// stores/player.js — 播放器全局状态（跨页面保持播放）
const usePlayerStore = defineStore('player', () => {
  const currentStory = ref(null)
  const isPlaying = ref(false)
  const progress = ref(0)   // localStorage 记忆进度
  // ...
})

// stores/ai.js — AI 生成状态
const useAiStore = defineStore('ai', () => {
  const isGenerating = ref(false)
  const streamingContent = ref('')   // 流式输出实时内容
  const currentDraft = ref(null)
  const drafts = ref([])
  // ...
})
```

---

### 各 View 页面说明

**HomeView.vue（首页）：**
- 使用 `<MonthCalendar>` 组件渲染月历
- 使用 `<StoryCard>` 展示今日故事和最近故事列表
- 顶部显示未读留言红点（从 `authStore` 判断是否显示）

**StoryView.vue（播放页）：**
- `<AudioPlayer>` 组件：进度条/倍速/定时关闭，`playerStore` 管理状态
- `<ReactionBar>` 组件：表情统计，点击后高亮防重复点击
- `<CommentList>` 组件：留言列表 + 底部输入框
- 封面图旋转动画：`:class="{ spinning: playerStore.isPlaying }"`

**ListView.vue（故事列表）：**
- 搜索框双向绑定 + 防抖请求
- 系列标签横向滚动筛选
- 无限滚动：`IntersectionObserver` 监听底部占位元素

**UploadView.vue（上传管理）：**
- 进入页面触发 `PinModal`，验证通过后展示内容
- 「从 AI 草稿导入」按钮：打开弹层选择草稿，自动填入表单
- 上传进度条：`axios` 的 `onUploadProgress` 回调

**BoardView.vue（留言板）：**
- 故事下拉筛选
- 未读留言高亮背景

---

### ★ 新增：AiStoryView.vue（AI 故事创作助手）

**访问限制：** 路由守卫检查 `authStore.isAuthenticated`，未验证则弹 `PinModal`，仅男友可用

**页面布局（上→下）：**

#### 1. 顶部标题栏
```
← 返回    ✨ AI 故事创作助手    [草稿列表]
```

#### 2. 快速生成面板（折叠式，默认展开）

用户填写参数，点击「生成故事」直接一键出稿：

```
┌─────────────────────────────────┐
│  🎭 故事风格                    │
│  [浪漫] [童话] [奇幻] [温馨] [治愈] │
│                                 │
│  📏 故事篇幅                    │
│  [短篇·3分钟] [中篇·5分钟] [长篇·10分钟] │
│                                 │
│  👫 人物设定（可选）             │
│  男主角名：[________]           │
│  女主角名：[________]           │
│                                 │
│  📍 故事地点（可选）             │
│  [________________]            │
│                                 │
│  💡 主题关键词（可选）           │
│  [________________]            │
│  如：星空、初见、雨天、咖啡馆    │
│                                 │
│  ✨ 你的想法（可选，更个性化）    │
│  ┌────────────────────────┐    │
│  │ 比如：写一个两人在图书  │    │
│  │ 馆偶然相遇的故事，有一  │    │
│  │ 点点心动的感觉...       │    │
│  └────────────────────────┘    │
│                                 │
│  [  ✨ 一键生成故事  ]          │
└─────────────────────────────────┘
```

#### 3. AI 对话区（聊天气泡式）

支持多轮对话，可以让 AI 不断修改和完善故事：

```
┌─────────────────────────────────┐
│  对话记录                        │
│                                 │
│  [用户气泡] 帮我写一个海边的故事  │
│                                 │
│  [AI气泡]  ✨ 《海边的约定》     │
│            从前，在一个宁静的    │
│            海边小镇...（流式打字）│
│                                 │
│  [用户气泡] 结尾改得更有余韵一点 │
│                                 │
│  [AI气泡] 好的，我来修改结尾... │
└─────────────────────────────────┘

[___ 继续和 AI 对话，比如「把男主角改成叫小明」___] [发送]
```

#### 4. 生成结果展示区

AI 生成完毕后，故事全文展示，带操作按钮：

```
┌─────────────────────────────────┐
│  📖《海边的约定》               │
│  字数：1024字 | 预计朗读：7分钟  │
│                                 │
│  [故事正文全文，可上下滚动...]   │
│                                 │
│  ─────────────────────────────  │
│  [📋 复制全文] [✏️ 编辑] [🔄 重新生成] │
│  [💾 保存草稿] [✅ 标记已录制]  │
└─────────────────────────────────┘
```

#### 5. 草稿列表（侧边抽屉 or 独立弹层）

```
历史草稿
────────
📝 《海边的约定》    浪漫·中篇   草稿  05-25
📝 《星空下的秘密》  奇幻·短篇   草稿  05-24
✅ 《雨天的咖啡馆》  温馨·中篇   已录  05-20  → 去听
```

---

### UploadView.vue 更新

在新建故事表单中，新增**「从 AI 草稿导入」**入口：

```
┌── 新建故事 ──────────────────────┐
│  [从 AI 草稿导入]  ← 新增快捷入口 │
│  点击后弹出弹层选择草稿          │
│  选中后 aiStore 中的草稿数据     │
│  自动填入表单 title / description │
└──────────────────────────────────┘
```

---

## 八、用户使用流程（AI 功能）

### 男友侧（创作→录制→上传）

```
1. 进入「AI 故事创作助手」页面（输入 PIN）
         ↓
2. 填写故事参数（风格/篇幅/人名/关键词）
         ↓
3. 点击「一键生成故事」，等待 AI 流式输出
         ↓
4. 不满意？继续在输入框告诉 AI 如何修改
   ├── 「把结尾改得悲伤一些」
   ├── 「加一段两人互送礼物的细节」
   └── 「整体短一点，只要 500 字」
         ↓
5. 满意后「保存草稿」，拿手机对着屏幕录音
         ↓
6. 录音完成，进入「上传管理」页面
         ↓
7. 「从 AI 草稿导入」选中刚才的故事
         ↓
8. 上传音频，发布！女友可以听到了
```

### 女友侧（收听体验不变）

```
进入首页 → 看今日故事 → 点击播放 → 听男友声音 → 发表情/留言
```

---

## 九、安全要求

1. PIN 码存储在 `.env` 文件中，不硬编码
2. AI 接口全部需要 PIN 验证，**女友不可见 AI 创作后台**
3. AI API Key 只存在服务端 `.env`，绝不暴露到前端
4. 上传接口验证 token，无效 token 返回 401
5. 文件上传限制：音频最大 200MB，图片最大 5MB
6. 允许的文件类型：音频（mp3/m4a/wav/ogg），图片（jpg/jpeg/png/webp）
7. 后端开启 CORS，允许前端域名访问
8. 音频文件通过后端接口流式传输，不直接暴露文件路径
9. AI 对话内容存储在数据库，不对外公开

---

## 十、环境变量（.env.example）

```env
# 数据库
DB_HOST=localhost
DB_PORT=3306
DB_NAME=bedtime_story
DB_USER=root
DB_PASSWORD=your_password

# 安全
PIN_CODE=your_pin_code
SECRET_KEY=your_secret_key_here

# 文件存储
MEDIA_DIR=./media
MAX_AUDIO_SIZE_MB=200
MAX_IMAGE_SIZE_MB=5

# 服务端口
BACKEND_PORT=8000
FRONTEND_PORT=3000

# ★ AI 配置（填写你使用的 provider 对应的 key，其余留空）
AI_PROVIDER=deepseek           # 当前使用的 provider：deepseek / claude / openai

DEEPSEEK_API_KEY=sk-xxx        # DeepSeek API Key（推荐，价格低）
CLAUDE_API_KEY=sk-ant-xxx      # Claude API Key
OPENAI_API_KEY=sk-xxx          # OpenAI API Key

# AI 生成参数（可选，有默认值）
AI_MAX_TOKENS=2000             # 最大生成 token 数
AI_TEMPERATURE=0.8             # 创意度（0.0-1.0，越高越有创意）
AI_SYSTEM_PROMPT_EXTRA=        # 额外追加的系统提示词（可留空）
```

---

## 十一、各模块实现要点

### 流式输出（SSE）实现

后端使用 FastAPI `StreamingResponse`，前端使用 `EventSource` 或 `fetch` + `ReadableStream`：

```python
# 后端 ai.py router 示意
@router.post("/ai/chat")
async def ai_chat(request: AIChatRequest, token: str = Depends(verify_pin)):
    async def generate():
        async for chunk in ai_service.stream_chat(request):
            yield f"data: {chunk.json()}\n\n"
        yield "data: {\"type\": \"done\"}\n\n"
    return StreamingResponse(generate(), media_type="text/event-stream")
```

```vue
<!-- AiStoryView.vue 或 stores/ai.js 中 -->
<script setup>
import { useAiStore } from '@/stores/ai'
import { useAuthStore } from '@/stores/auth'

const aiStore = useAiStore()
const authStore = useAuthStore()

async function streamGenerate(params) {
  aiStore.isGenerating = true
  aiStore.streamingContent = ''

  const response = await fetch('/api/ai/chat/story', {
    method: 'POST',
    body: JSON.stringify(params),
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${authStore.token}`
    }
  })

  const reader = response.body.getReader()
  const decoder = new TextDecoder()

  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    const lines = decoder.decode(value).split('\n')
    for (const line of lines) {
      if (!line.startsWith('data: ')) continue
      const data = JSON.parse(line.slice(6))
      if (data.type === 'content') {
        aiStore.streamingContent += data.delta  // 响应式，模板自动更新
      } else if (data.type === 'done') {
        aiStore.isGenerating = false
        await aiStore.fetchDrafts()  // 刷新草稿列表
      }
    }
  }
}
</script>
```

### DeepSeek 接入（最推荐，兼容 OpenAI SDK）

DeepSeek API 完全兼容 OpenAI SDK，只需改 `base_url`：

```python
from openai import AsyncOpenAI

client = AsyncOpenAI(
    api_key=settings.DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com"
)

response = await client.chat.completions.create(
    model="deepseek-chat",
    messages=[...],
    stream=True
)
```

### 故事生成 Prompt 工程

系统 Prompt 模板（已内置到 `ai_service.py`，用户无需手动设置）：

```
你是一位专门创作中文睡前故事的温柔作家。
你的故事有以下特点：
- 语言细腻温柔，画面感强，适合睡前朗读
- 节奏舒缓，不急促，有停顿感
- 以爱情、温情、治愈为主基调
- 结尾留有余韵，让听者带着美好慢慢入睡
- 篇幅控制：短篇约500字，中篇约1000字，长篇约1500字
- 如果用户提供了人名、地点等信息，请自然地融入故事

生成格式：
第一行：《故事标题》
空一行
正文开始...
```

---

## 十二、依赖包

### 后端（requirements.txt）

```txt
fastapi>=0.110.0
uvicorn[standard]>=0.29.0
sqlalchemy>=2.0.0
alembic>=1.13.0
pymysql>=1.1.0
python-multipart>=0.0.9
python-dotenv>=1.0.0
pydantic>=2.6.0
pydantic-settings>=2.2.0
aiofiles>=23.2.1

# ★ AI 依赖
openai>=1.30.0          # 兼容 DeepSeek/OpenAI
anthropic>=0.28.0       # 原生 Claude SDK（备用）
httpx>=0.27.0
```

### 前端（frontend/package.json）

```json
{
  "dependencies": {
    "vue": "^3.4.0",
    "vue-router": "^4.3.0",
    "pinia": "^2.1.0",
    "axios": "^1.6.0"
  },
  "devDependencies": {
    "vite": "^5.2.0",
    "@vitejs/plugin-vue": "^5.0.0",
    "vite-plugin-pwa": "^0.20.0"
  }
}
```

**Vite 开发代理配置（`vite.config.js`）：**

```js
export default {
  plugins: [vue(), VitePWA({ ... })],
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://localhost:8000',   // 开发时转发到 FastAPI
      '/media': 'http://localhost:8000'
    }
  }
}
```

生产构建后，`frontend/dist/` 由 FastAPI `StaticFiles` 或 Nginx 直接 serve。

---

## 十三、Docker 部署方案

### 整体架构

```
云服务器
└── Docker Compose
    ├── frontend  (Nginx)        ← 对外 80/443 端口，serve 前端静态文件 + 反代 API
    ├── backend   (FastAPI/uvicorn) ← 仅内网，不对外暴露
    └── db        (MySQL 8.0)    ← 仅内网，数据持久化到 volume
```

前端容器的 Nginx 同时承担两个职责：serve Vue 打包产物 + 反向代理 `/api` 到后端容器，不需要独立的 Nginx 服务器层。

---

### 后端 Dockerfile（`docker/backend.Dockerfile`）

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# 先复制依赖文件，利用 Docker 层缓存
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ .

# media 目录在容器内创建，由 volume 挂载保证持久化
RUN mkdir -p /app/media

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

### 前端 Dockerfile（`docker/frontend.Dockerfile`，多阶段构建）

```dockerfile
# Stage 1: 构建 Vue 应用
FROM node:20-alpine AS builder

WORKDIR /app
RUN npm install -g pnpm

COPY frontend/package.json frontend/pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile

COPY frontend/ .
RUN pnpm build      # 产物输出到 /app/dist

# Stage 2: Nginx 服务
FROM nginx:alpine

# 复制 Vue 打包产物
COPY --from=builder /app/dist /usr/share/nginx/html

# 复制 Nginx 配置（含反代 /api 到 backend 容器）
COPY nginx/bedtime-story.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
```

---

### Nginx 配置（`nginx/bedtime-story.conf`）

```nginx
server {
    listen 80;

    # 前端静态文件（Vue history 模式，所有路由回落到 index.html）
    location / {
        root /usr/share/nginx/html;
        try_files $uri $uri/ /index.html;
    }

    # 反向代理到后端容器（Docker 内网 hostname 为服务名 "backend"）
    location /api/ {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;

        # SSE 流式响应需要关闭缓冲
        proxy_buffering off;
        proxy_cache off;
        proxy_read_timeout 300s;
    }

    # 音频媒体文件代理（后端流式传输）
    location /media/ {
        proxy_pass http://backend:8000;
        proxy_buffering off;
    }
}
```

> **SSL**：推荐在云服务器用 Certbot 申请证书后，挂载到前端容器并在 Nginx 中配置 443，或者使用云厂商的负载均衡层卸载 HTTPS。

---

### docker-compose.yml（生产环境）

```yaml
version: '3.8'

services:
  db:
    image: mysql:8.0
    restart: always
    environment:
      MYSQL_ROOT_PASSWORD: ${DB_PASSWORD}
      MYSQL_DATABASE: ${DB_NAME}
    volumes:
      - mysql_data:/var/lib/mysql          # 数据持久化
      - ./init_db.sql:/docker-entrypoint-initdb.d/init.sql  # 首次启动初始化
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "localhost"]
      interval: 10s
      timeout: 5s
      retries: 5

  backend:
    build:
      context: .
      dockerfile: docker/backend.Dockerfile
    restart: always
    depends_on:
      db:
        condition: service_healthy
    env_file: .env
    volumes:
      - media_data:/app/media             # 音频/图片持久化
    # 不暴露端口到宿主机，只在 Docker 内网通信

  frontend:
    build:
      context: .
      dockerfile: docker/frontend.Dockerfile
    restart: always
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      - backend
    volumes:
      - ./nginx/certs:/etc/nginx/certs    # SSL 证书挂载（可选）

volumes:
  mysql_data:
  media_data:
```

---

### docker-compose.dev.yml（本地开发，仅启动数据库）

本地开发时前后端直接跑，只用 Docker 启一个 MySQL，避免本地装数据库：

```yaml
version: '3.8'

services:
  db:
    image: mysql:8.0
    ports:
      - "3306:3306"                        # 暴露给本地后端直连
    environment:
      MYSQL_ROOT_PASSWORD: devpassword
      MYSQL_DATABASE: bedtime_story
    volumes:
      - mysql_dev_data:/var/lib/mysql
      - ./init_db.sql:/docker-entrypoint-initdb.d/init.sql

volumes:
  mysql_dev_data:
```

本地启动命令：
```bash
# 1. 启动数据库
docker compose -f docker-compose.dev.yml up -d

# 2. 启动后端
cd backend && uvicorn main:app --reload --port 8000

# 3. 启动前端
cd frontend && pnpm dev   # Vite 代理到 localhost:8000
```

---

### 云服务器部署流程

```bash
# 1. 服务器安装 Docker + Docker Compose
curl -fsSL https://get.docker.com | sh

# 2. 克隆代码
git clone <your-repo-url> bedtime-story
cd bedtime-story

# 3. 复制并填写环境变量
cp .env.example .env
vim .env   # 填写 DB 密码、PIN、AI API Key 等

# 4. 构建并启动
docker compose up -d --build

# 5. 查看日志
docker compose logs -f backend
```

更新部署（代码有变更时）：
```bash
git pull
docker compose up -d --build   # 重新构建变更的镜像，自动重启
```

---

## 十四、Git 版本控制

### .gitignore

```gitignore
# ===== Python =====
__pycache__/
*.py[cod]
*.egg-info/
.venv/
venv/
dist/
build/

# ===== 环境变量（含密钥，绝对不能提交）=====
.env
*.env.local

# ===== 媒体文件（音频/图片太大，用 volume 管理）=====
backend/media/

# ===== 前端构建产物 =====
frontend/dist/
frontend/node_modules/

# ===== 数据库 =====
*.sql.bak

# ===== IDE =====
.vscode/
.idea/
*.swp

# ===== Docker =====
docker-compose.override.yml

# ===== 日志 =====
*.log
logs/
```

---

### 推荐 Git 分支策略

```
main          ← 生产分支，云服务器 git pull 部署的就是这个
  └── dev     ← 开发分支，日常功能开发在这里提交
        ├── feature/ai-story     ← 新功能开发
        ├── feature/pwa          ← 某个具体功能
        └── fix/player-bug       ← bug 修复
```

开发完成 → 合并到 `dev` 测试 → 确认没问题 → 合并到 `main` → 云服务器 `git pull && docker compose up -d --build`

---

### 提交规范（建议）

```
feat: 新增 AI 故事生成功能
fix: 修复播放器进度条拖拽问题
style: 调整首页卡片间距
refactor: 重构 AI Service 适配层
docs: 更新部署文档
```

---

### .env 管理原则

| 文件 | 是否提交 Git | 说明 |
|------|------------|------|
| `.env.example` | ✅ 提交 | 模板，所有 key 但 value 为空或示例值 |
| `.env` | ❌ 不提交 | 真实密钥，加入 .gitignore |

云服务器的 `.env` 单独手动创建（或用 CI/CD 的 secret 注入），绝对不出现在 Git 历史里。

---

## 十五、开发阶段建议

| 阶段 | 内容 | 优先级 |
|------|------|--------|
| Phase 0 | 初始化 Git 仓库，搭建 Docker 开发环境（仅 db 容器） | 基础设施 |
| Phase 1 | 完成原有 v1.0 全部功能（故事上传/播放/留言/表情） | 必须 |
| Phase 2 | AI 故事生成（接入 DeepSeek，实现流式输出） | 核心新功能 |
| Phase 3 | AI 多轮对话修改（续写、改写、调整篇幅） | 体验提升 |
| Phase 4 | 草稿管理 + 上传页导入草稿 | 工作流打通 |
| Phase 5 | 编写 Dockerfile + docker-compose，云服务器完整部署验证 | 上线准备 |
| Phase 6 | 支持 Claude/OpenAI 切换 + Prompt 调优 | 可选增强 |

---

## 十六、完成后输出

请在项目根目录生成 `README.md`，包含：
1. 项目简介（含 AI 功能说明）
2. 本地开发启动步骤：
   - `docker compose -f docker-compose.dev.yml up -d`（启动 MySQL）
   - 后端：`cd backend && uvicorn main:app --reload`
   - 前端：`cd frontend && pnpm install && pnpm dev`
3. AI API Key 配置方法（DeepSeek 为主）
4. 云服务器 Docker 部署步骤（含 git clone → .env 配置 → docker compose up）
5. 目录结构说明
6. 默认 PIN 码设置方法

并在终端输出**《开发完成报告》**，列出每个模块的完成状态。

---

*文档版本：2.2 | 新增 Docker 部署方案 + Git 版本控制规范 | 2026-05-25*
