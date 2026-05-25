# 🌙 睡前故事电台「只给你听」

私人专属睡前故事网站。男友录制音频上传，女友手机收听。支持 PWA 添加到桌面。支持 AI 自动生成专属睡前故事脚本。

## 项目功能

- 🎵 睡前故事音频上传、播放（支持倍速、进度记忆、定时关闭）
- 💬 留言板（女友留言，男友查看）
- ❤️ 表情反应
- 📅 月历视图，按日期浏览故事
- ✨ **AI 故事创作助手**：通过对话让 AI（DeepSeek）生成专属故事脚本
- 📱 PWA，手机添加到桌面后像 App 一样使用

---

## 本地开发启动

### 环境准备

- Python 3.11+
- Node.js 18+ + pnpm
- MySQL 8.0（或使用 Docker 启动）

### 1. 配置环境变量

复制 `.env.example` 为 `.env`，填写真实配置：

```bash
cp .env.example .env
```

关键配置项：
- `DB_HOST` / `DB_PORT` / `DB_NAME` / `DB_USER` / `DB_PASSWORD` — MySQL 连接信息
- `PIN_CODE` — 上传/AI创作页面的访问密码（如 `ljr20210526`）
- `SECRET_KEY` — JWT 签名密钥（生产环境请修改）
- `DEEPSEEK_API_KEY` — DeepSeek API Key（在 [platform.deepseek.com](https://platform.deepseek.com) 获取）

### 2. 安装后端依赖

```bash
pip install -r requirements.txt
```

### 3. 初始化数据库

确保 MySQL 已启动，然后执行：

```bash
python -m alembic upgrade head
```

### 4. 启动后端

```bash
uvicorn backend.main:app --reload --port 8000
```

访问 http://localhost:8000/docs 查看 API 文档。

### 5. 安装前端依赖并启动

```bash
cd frontend
pnpm install
pnpm dev
```

访问 http://localhost:5173

---

## AI API Key 配置

本项目默认使用 **DeepSeek**（兼容 OpenAI SDK，国内访问友好，价格低廉）。

1. 前往 [platform.deepseek.com](https://platform.deepseek.com) 注册并获取 API Key
2. 在 `.env` 中填写：
   ```
   AI_PROVIDER=deepseek
   DEEPSEEK_API_KEY=sk-your-key-here
   ```

也可切换为 OpenAI：
```
AI_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here
```

---

## 云服务器 Docker 部署

### 前提

- 服务器已安装 Docker + Docker Compose
- 已配置域名（可选，用于 HTTPS）

### 部署步骤

```bash
# 1. 克隆代码
git clone <your-repo-url> bedtime-story
cd bedtime-story

# 2. 配置环境变量
cp .env.example .env
vim .env   # 填写 DB 密码、PIN、API Key 等

# 3. 构建并启动（前后端 + 数据库）
docker compose up -d --build

# 4. 查看日志
docker compose logs -f backend
```

更新部署：
```bash
git pull
docker compose up -d --build
```

---

## 目录结构

```
.
├── backend/              # Python FastAPI 后端
│   ├── main.py           # 应用入口
│   ├── config.py         # 配置（读取 .env）
│   ├── database.py       # 数据库连接
│   ├── models.py         # 数据模型
│   ├── schemas.py        # Pydantic 校验
│   ├── routers/          # API 路由
│   ├── services/         # AI 服务层
│   ├── utils/            # 工具函数
│   └── alembic/          # 数据库迁移
├── frontend/             # Vue 3 前端
│   ├── src/
│   │   ├── views/        # 页面组件
│   │   ├── components/   # 通用组件
│   │   ├── stores/       # Pinia 状态
│   │   ├── api/          # API 封装
│   │   └── utils/        # 工具函数
│   └── public/icons/     # PWA 图标
├── .env                  # 环境变量（不提交 Git）
├── .env.example          # 环境变量模板
└── requirements.txt      # Python 依赖
```

---

## PIN 码设置

在 `.env` 文件中修改 `PIN_CODE` 字段：

```
PIN_CODE=your_6digit_pin
```

上传管理页 (`/upload`) 和 AI 创作页 (`/ai-story`) 均需要输入此 PIN 码才能访问。

---

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python 3.11 + FastAPI + SQLAlchemy 2.0 |
| 数据库 | MySQL 8.0 |
| 前端 | Vue 3 + Vite 5 + Pinia + Vue Router 4 |
| AI | OpenAI SDK（接入 DeepSeek） |
| PWA | vite-plugin-pwa |
| 部署 | Docker Compose（Nginx + uvicorn + MySQL） |
