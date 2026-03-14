# 使用轻量级 Nginx
FROM nginx:stable-alpine

# 将本地刚刚构建好的 dist 文件夹复制进镜像
COPY dist /usr/share/nginx/html

# 复制配置文件
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
