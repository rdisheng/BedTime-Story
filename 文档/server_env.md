# 服务器环境配置信息

## 基本信息

| 项目 | 值 |
|------|-----|
| 云服务商 | 阿里云 ECS |
| 公网 IP | 59.110.241.33 |
| 操作系统 | Ubuntu 22.04.5 LTS |
| 登录用户 | root |
| 项目目录 | /root/bedtime-story |
| 访问地址 | http://59.110.241.33 |

---

## 安全组端口

| 端口 | 协议 | 用途 |
|------|------|------|
| 22 | TCP | SSH 远程登录 |
| 80 | TCP | HTTP 网站访问 |
| 443 | TCP | HTTPS（备案通过后启用） |

---

## Docker 服务

| 服务 | 镜像 | 说明 |
|------|------|------|
| frontend | 自构建（nginx:alpine） | Vue3 前端 + Nginx 反向代理 |
| backend | 自构建（python:3.11-slim） | FastAPI 后端 |
| db | mysql:8.0 | MySQL 数据库 |

**Docker 镜像加速器：** `https://ljbs4spp.mirror.aliyuncs.com`（阿里云个人加速器）

配置文件位置：`/etc/docker/daemon.json`

---

## 代码仓库

| 平台 | 地址 | 用途 |
|------|------|------|
| GitHub | https://github.com/rdisheng/BedTime-Story.git | 主仓库 |
| Gitee | https://gitee.com/rongdisheng/bed-time-story.git | 国内部署用 |

---

## 常用运维命令

```bash
# SSH 登录
ssh root@59.110.241.33

# 进入项目目录
cd /root/bedtime-story

# 查看所有容器状态
docker compose ps

# 查看实时日志
docker compose logs -f

# 只看后端日志
docker compose logs -f backend

# 重启所有服务
docker compose restart

# 更新部署（代码有改动后）
git pull && bash deploy.sh

# 停止所有服务
docker compose down

# 查看数据卷（音频/数据库文件）
docker volume ls
```

---

## 更新代码流程

1. 本机修改代码并提交
2. 推送到 Gitee：
   ```bash
   git push gitee master
   ```
3. 服务器执行：
   ```bash
   cd /root/bedtime-story && git pull && bash deploy.sh
   ```

---

## 备案与 HTTPS

- 域名备案审核中，通过后绑定域名
- 备案通过后配置 Let's Encrypt 免费 HTTPS 证书（自动续期）
- 届时访问地址变更为 `https://你的域名`

---

## .env 关键配置

> ⚠️ 此文件不提交 Git，仅存在于服务器 `/root/bedtime-story/.env`

| 配置项 | 说明 |
|--------|------|
| PIN_CODE | 上传/AI创作页面访问密码 |
| SECRET_KEY | JWT 签名密钥 |
| DEEPSEEK_API_KEY | DeepSeek AI 接口密钥 |
| DB_PASSWORD | MySQL root 密码 |

---

*最后更新：2026-05-26*
