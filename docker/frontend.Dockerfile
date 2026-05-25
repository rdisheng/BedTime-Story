FROM registry.cn-hangzhou.aliyuncs.com/library/node:20-alpine AS builder

WORKDIR /app
RUN npm install -g pnpm --registry https://registry.npmmirror.com

COPY frontend/package.json frontend/pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile

COPY frontend/ .
RUN pnpm build

# Stage 2: Nginx 静态服务
FROM registry.cn-hangzhou.aliyuncs.com/library/nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx/bedtime-story.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
