# Multi-stage Dockerfile for Frontend
# Optimized for production deployment with security and performance

# Build stage
FROM node:18-alpine as builder

# Set build arguments
ARG BUILD_DATE
ARG GIT_SHA
ARG VERSION
ARG API_BASE_URL=http://localhost:8000

# Set work directory
WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci --only=production && npm cache clean --force

# Copy source code
COPY . .

# Set build environment variables
ENV NODE_ENV=production \
    VITE_API_BASE_URL=${API_BASE_URL} \
    VITE_VERSION=${VERSION} \
    VITE_GIT_SHA=${GIT_SHA} \
    VITE_BUILD_DATE=${BUILD_DATE}

# Build the application
RUN npm run build

# Verify build output
RUN ls -la dist/ && \
    test -f dist/index.html || (echo "Build failed: index.html not found" && exit 1)

# Production stage
FROM nginx:1.25-alpine as production

# Set metadata labels
LABEL maintainer="Broker Vol Team" \
    version="${VERSION}" \
    git-sha="${GIT_SHA}" \
    build-date="${BUILD_DATE}" \
    description="Broker Vol Richness Workbench Frontend"

# Install security updates
RUN apk update && apk upgrade && apk add --no-cache \
    curl \
    && rm -rf /var/cache/apk/*

# Create nginx user (if not exists)
RUN addgroup -g 1001 -S nginx-app && \
    adduser -S -D -H -u 1001 -h /var/cache/nginx -s /sbin/nologin -G nginx-app -g nginx-app nginx-app

# Remove default nginx configuration
RUN rm -rf /etc/nginx/conf.d/default.conf /var/www/html/*

# Copy custom nginx configuration
COPY frontend/nginx.conf /etc/nginx/nginx.conf
COPY frontend/nginx-default.conf /etc/nginx/conf.d/default.conf

# Copy built application from builder stage
COPY --from=builder --chown=nginx-app:nginx-app /app/dist /usr/share/nginx/html

# Create necessary directories with proper permissions
RUN mkdir -p /var/cache/nginx/client_temp \
    /var/cache/nginx/proxy_temp \
    /var/cache/nginx/fastcgi_temp \
    /var/cache/nginx/uwsgi_temp \
    /var/cache/nginx/scgi_temp \
    /var/log/nginx \
    /var/run && \
    chown -R nginx-app:nginx-app /var/cache/nginx /var/log/nginx /var/run /usr/share/nginx/html && \
    chmod -R 755 /var/cache/nginx /var/log/nginx /var/run

# Create health check script
RUN echo '#!/bin/sh\ncurl -f http://localhost:80/ || exit 1' > /usr/local/bin/healthcheck.sh && \
    chmod +x /usr/local/bin/healthcheck.sh

# Switch to non-root user
USER nginx-app

# Expose port
EXPOSE 80

# Add health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=20s --retries=3 \
    CMD /usr/local/bin/healthcheck.sh

# Start nginx
CMD ["nginx", "-g", "daemon off;"]

# Development stage (for local development with hot reload)
FROM node:18-alpine as development

# Set work directory
WORKDIR /app

# Copy package files
COPY package*.json ./

# Install all dependencies (including dev)
RUN npm ci

# Copy source code
COPY . .

# Set development environment
ENV NODE_ENV=development \
    VITE_API_BASE_URL=http://localhost:8000 \
    VITE_DEV_MODE=true

# Expose Vite dev server port
EXPOSE 5173

# Start development server with hot reload
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]

# Testing stage
FROM development as testing

# Install additional testing tools
RUN npm install -g @playwright/test

# Copy test files (if they exist)
COPY tests/ ./tests/ 2>/dev/null || true

# Set testing environment
ENV NODE_ENV=test \
    CI=true

# Run tests by default
CMD ["npm", "run", "test"]
