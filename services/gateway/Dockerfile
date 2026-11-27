# Build from the repository root:  docker build -f services/gateway/Dockerfile .
# Stage 1 builds the website; stage 2 is nginx with the bundle and the routing rules.
FROM node:22-alpine AS website
WORKDIR /web
COPY frontend/web/package.json frontend/web/package-lock.json ./
RUN npm ci
COPY frontend/web/ ./
RUN npm run build

FROM nginx:1.27-alpine
COPY services/gateway/default.conf.template /etc/nginx/templates/default.conf.template
COPY --from=website /web/dist /usr/share/nginx/html
# Production default: the site may not be framed by anyone.
ENV FRAME_ANCESTORS="'none'"
EXPOSE 80
