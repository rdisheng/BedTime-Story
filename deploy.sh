#!/bin/bash
# 一键部署脚本，在服务器上运行
set -e

echo "====== 睡前故事电台 部署脚本 ======"

# 1. 检查 Docker
if ! command -v docker &> /dev/null; then
    echo "安装 Docker..."
    curl -fsSL https://get.docker.com | sh
    systemctl enable docker
    systemctl start docker
fi

if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "安装 Docker Compose..."
    curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" \
         -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose
fi

echo "Docker 版本: $(docker --version)"

# 2. 检查 .env
if [ ! -f ".env" ]; then
    echo "错误：找不到 .env 文件，请先创建并填写配置"
    exit 1
fi

# 3. 构建并启动
echo "构建镜像并启动服务（首次较慢，约 5-10 分钟）..."
docker compose down --remove-orphans 2>/dev/null || true
docker compose up -d --build

# 4. 等待健康检查
echo "等待服务启动..."
sleep 10

# 5. 验证
if curl -sf http://localhost/health > /dev/null; then
    echo ""
    echo "====== 部署成功！======"
    echo "访问地址：http://$(curl -s ifconfig.me 2>/dev/null || echo '你的服务器IP')"
else
    echo "服务启动中，查看日志："
    docker compose logs --tail=30
fi
