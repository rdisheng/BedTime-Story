# 🌙 睡前故事电台「只给你听」— Claude Code 开发指令文档

## 你的角色
你是一个全栈开发工程师，负责从零开始构建这个项目。请严格按照本文档的要求开发，遇到问题自行解决，不要跳过任何模块。完成后输出一份《开发完成报告》说明每个模块的完成状态和本地启动方法。

---

## 项目概述
这是一个**私人专属睡前故事电台网站**，男友录制睡前故事音频，女友可以在手机浏览器上在线收听。网站支持 PWA，可添加到手机桌面像 App 一样使用。

---

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python 3.11 + FastAPI |
| 数据库 | MySQL 8.0 |
| ORM | SQLAlchemy 2.0 + alembic |
| 音频存储 | 本地文件系统（/media 目录） |
| 前端 | 原生 HTML + CSS + JavaScript（不使用任何前端框架） |
| PWA | manifest.json + service worker |
| 反向代理 | Nginx 配置文件（生成配置，不需要实际运行） |
| 依赖管理 | pip + requirements.txt |

---

## 项目目录结构

请严格按照以下结构创建文件：

```
bedtime-story/
├── backend/
│   ├── main.py                  # FastAPI 入口
│   ├── config.py                # 配置（数据库连接、密钥等）
│   ├── database.py              # 数据库连接
│   ├── models.py                # SQLAlchemy 数据模型
│   ├── schemas.py               # Pydantic 数据校验
│   ├── routers/
│   │   ├── stories.py           # 故事相关 API
│   │   ├── comments.py          # 留言相关 API
│   │   └── reactions.py         # 表情反应 API
│   ├── utils/
│   │   └── audio.py             # 音频处理工具
│   ├── media/                   # 音频和封面图存储目录
│   └── alembic/                 # 数据库迁移
├── frontend/
│   ├── index.html               # 首页
│   ├── story.html               # 播放页
│   ├── list.html                # 故事列表页
│   ├── upload.html              # 上传管理页（密码保护）
│   ├── board.html               # 留言板页
│   ├── css/
│   │   ├── main.css             # 全局样式
│   │   ├── player.css           # 播放器样式
│   │   └── mobile.css           # 移动端适配
│   ├── js/
│   │   ├── api.js               # 统一 API 请求封装
│   │   ├── player.js            # 播放器逻辑
│   │   ├── upload.js            # 上传逻辑
│   │   └── utils.js             # 工具函数
│   ├── manifest.json            # PWA 配置
│   └── sw.js                    # Service Worker
├── nginx/
│   └── bedtime-story.conf       # Nginx 配置文件
├── .env.example                 # 环境变量示例
├── requirements.txt
├── README.md                    # 启动说明
└── init_db.sql                  # 数据库初始化 SQL
```

---

## 数据库设计（MySQL）

### stories 表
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
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

### reactions 表
```sql
CREATE TABLE reactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    story_id INT NOT NULL,
    emoji VARCHAR(10) NOT NULL COMMENT '表情：moon/heart/sleep/cry',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (story_id) REFERENCES stories(id) ON DELETE CASCADE
);
```

### comments 表
```sql
CREATE TABLE comments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    story_id INT NOT NULL,
    nickname VARCHAR(30) DEFAULT '小可爱',
    content VARCHAR(500) NOT NULL,
    is_read BOOLEAN DEFAULT FALSE COMMENT '上传者是否已读',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (story_id) REFERENCES stories(id) ON DELETE CASCADE
);
```

---

## 后端 API 设计

Base URL: `http://localhost:8000/api`

### 故事接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /stories | 获取故事列表（支持分页、系列筛选） |
| GET | /stories/{id} | 获取单个故事详情 |
| POST | /stories | 上传新故事（需要 PIN 验证） |
| PUT | /stories/{id} | 编辑故事信息（需要 PIN 验证） |
| DELETE | /stories/{id} | 删除故事（需要 PIN 验证） |
| POST | /stories/{id}/play | 增加播放次数 |
| GET | /stories/calendar/{year}/{month} | 获取某月有故事的日期列表 |

### 留言接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /stories/{id}/comments | 获取某故事的留言 |
| POST | /stories/{id}/comments | 发表留言 |
| GET | /comments/unread-count | 获取未读留言数（需要 PIN 验证） |
| PUT | /comments/{id}/read | 标记留言已读（需要 PIN 验证） |

### 表情反应接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /stories/{id}/reactions | 获取某故事的表情统计 |
| POST | /stories/{id}/reactions | 添加表情反应 |

### 文件上传接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /upload/audio | 上传音频文件 |
| POST | /upload/cover | 上传封面图片 |

### PIN 验证接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /auth/verify | 验证 PIN 码，返回临时 token（有效期 24 小时） |

---

## 前端页面详细设计

### 全局设计规范

**色彩系统：**
```css
--bg-primary: #0f1b2d;        /* 深夜蓝背景 */
--bg-secondary: #1a2d45;      /* 卡片背景 */
--bg-card: #1e3352;           /* 深色卡片 */
--accent-moon: #f5d76e;       /* 月光黄主色 */
--accent-soft: #a8d8ea;       /* 柔和天蓝 */
--text-primary: #f0f0f0;      /* 主文字 */
--text-secondary: #9ab0c8;    /* 次要文字 */
--text-muted: #5a7a94;        /* 弱化文字 */
--border-color: #2a4060;      /* 边框色 */
```

**字体：**
- 中文：系统字体 `PingFang SC, Microsoft YaHei, sans-serif`
- 全局字号：16px base，移动端舒适阅读

**布局：**
- 最大宽度：480px（手机端优先）
- 底部固定导航栏（4个图标：首页/列表/留言/上传）
- 所有页面顶部有标题栏

---

### 首页（index.html）

布局从上到下：
1. **顶部标题栏**：网站名「只给你听 🌙」+ 右上角未读留言红点
2. **今日故事大卡片**：封面图（圆角大图）+ 标题 + 日期 + 播放按钮（点击进入播放页）
3. **本月日历**：7列网格日历，有故事的日期显示月光黄圆点，今天高亮，点击日期跳转对应故事
4. **连续收听统计**：「已连续收听 X 天 🔥」卡片
5. **最近故事列表**：最近5条，横向滚动卡片

---

### 播放页（story.html?id=xxx）

布局从上到下：
1. **返回按钮** + 故事标题
2. **封面图**：大圆形封面，播放时缓慢旋转动画
3. **标题 + 系列标签 + 日期**
4. **简介文字**（可展开折叠）
5. **音频播放器**：
   - 进度条（可拖拽）
   - 当前时间 / 总时长
   - 上一集 / 播放暂停 / 下一集 按钮
   - 倍速按钮（0.8x / 1.0x / 1.2x 循环切换）
   - 定时关闭按钮（点击循环：关闭 → 15分钟 → 30分钟 → 60分钟）
6. **表情反应区**：四个大表情按钮 🌙 ❤️ 😴 🥹，每个下方显示数量，点击后高亮
7. **留言区**：显示该故事留言列表 + 底部留言输入框

**播放进度记忆：**使用 localStorage 存储每个故事的播放进度，下次打开自动从上次位置继续。

---

### 故事列表页（list.html）

1. **顶部搜索框**（按标题搜索）
2. **系列筛选标签**（横向滚动，全部/默认/童话/随手录/...）
3. **故事列表**：每条显示封面缩略图 + 标题 + 日期 + 时长 + 播放次数
4. **分页加载**（每页10条，滚动到底部自动加载更多）

---

### 上传管理页（upload.html）

1. **PIN 码验证入口**：进入页面先弹出 PIN 输入框，验证通过后才显示内容
2. **新建故事表单**：
   - 故事标题（必填）
   - 系列分类（下拉选择 + 支持新建）
   - 简介（文本域）
   - 封面图上传（点击区域选择图片，预览显示）
   - 音频文件上传（支持 MP3/M4A/WAV，显示上传进度条）
   - 提交按钮
3. **已上传列表**：可编辑标题/简介，可删除
4. **未读留言提示**：红点 + 数量，点击跳转留言板

---

### 留言板页（board.html）

1. **故事筛选**：下拉选择查看某个故事的留言，或查看全部
2. **留言列表**：每条显示昵称 + 内容 + 时间 + 故事标题，未读的有高亮背景
3. **发留言入口**：底部固定输入区，选择故事 + 填写昵称 + 内容 + 发送

---

## PWA 配置要求

manifest.json 配置：
- name: "只给你听"
- short_name: "睡前故事"
- theme_color: "#0f1b2d"
- background_color: "#0f1b2d"
- display: "standalone"
- 提供 192x192 和 512x512 的图标（用 SVG 或 Canvas 生成月亮图标）

Service Worker：
- 缓存所有静态资源（HTML/CSS/JS）
- 音频文件不缓存（太大）
- 离线时显示离线提示页

---

## 安全要求

1. PIN 码存储在 `.env` 文件中，不硬编码
2. 上传接口必须验证 token，无效 token 返回 401
3. 文件上传限制：音频最大 200MB，图片最大 5MB
4. 允许的文件类型：音频（mp3/m4a/wav/ogg），图片（jpg/jpeg/png/webp）
5. 后端开启 CORS，允许前端域名访问
6. 音频文件通过后端接口流式传输，不直接暴露文件路径

---

## 环境变量（.env.example）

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

# 服务
BACKEND_PORT=8000
FRONTEND_PORT=3000
```

---

## 开发注意事项

1. **前端所有 API 请求地址**统一在 `js/api.js` 中配置，方便部署时修改
2. **前端静态文件**由 FastAPI 直接 serve（`StaticFiles`），不需要单独的前端服务器
3. **数据库迁移**：使用 alembic 管理，提供初始迁移文件
4. **错误处理**：所有 API 接口统一返回格式 `{"success": true/false, "data": ..., "message": "..."}`
5. **移动端适配**：所有点击区域最小 44x44px，输入框 font-size 不小于 16px（防止 iOS 自动缩放）
6. **音频流**：使用 FastAPI 的 `StreamingResponse` 支持音频 range request，保证播放器进度拖拽正常

---

## 完成后输出

请在项目根目录生成 `README.md`，包含：
1. 项目简介
2. 本地开发启动步骤（含 MySQL 初始化）
3. 生产部署步骤
4. 目录结构说明
5. 默认 PIN 码设置方法

并在终端输出一份简短的**《开发完成报告》**，列出每个模块的完成状态。

---

*文档版本：1.0 | 生成于 Claude claude.ai*
