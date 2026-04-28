# AILearnEx 部署文档

## 服务器信息

| 配置 | 值 |
|------|------|
| 服务器 IP | 192.168.200.77 |
| 系统 | Linux |
| SSH 账号 | root |
| SSH 密码 | box@gridknow |
| 应用端口 | 5500 |

## SSH 连接

```bash
ssh root@192.168.200.77
# 密码: box@gridknow
```

## 部署目标路径

项目部署路径: `/opt/AILearnEx/` (建议)

## 服务器依赖

```bash
# Python 环境 + 文档转换
apt install python3 python3-pip python3-venv libreoffice

# Node.js (仅构建时需要)
apt install nodejs npm

# Nginx (反向代理)
apt install nginx
```

## 部署流程

### 1. 上传代码

```bash
# 从本地上传到服务器
scp -r ./backend root@192.168.200.77:/opt/AILearnEx/backend
scp -r ./frontend/dist root@192.168.200.77:/opt/AILearnEx/frontend/dist
```

### 2. 后端部署

```bash
# SSH 到服务器
ssh root@192.168.200.77

cd /opt/AILearnEx/backend

# 创建虚拟环境
python3 -m venv .venv
source .venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 设置数据库路径、SECRET_KEY 等

# 执行数据库迁移
alembic upgrade head

# 启动 (直接)
uvicorn app.main:app --host 0.0.0.0 --port 5000
```

### 3. 配置 Systemd 服务

```ini
# /etc/systemd/system/ailearnex.service
[Unit]
Description=AILearnEx Backend
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/AILearnEx/backend
ExecStart=/opt/AILearnEx/backend/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 5000
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload
systemctl enable ailearnex
systemctl start ailearnex
systemctl status ailearnex
```

### 4. Nginx 配置

```nginx
# /etc/nginx/conf.d/ailearnex.conf
server {
    listen 80;
    server_name 192.168.200.77;

    location / {
        root /opt/AILearnEx/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_buffering off;
    }

    location /uploads/ {
        alias /opt/AILearnEx/backend/uploads/;
        internal;
    }
}
```

```bash
nginx -t
systemctl restart nginx
```

### 5. 访问

- 前端: http://192.168.200.77
- 后端 API: http://192.168.200.77:5000/docs

## 日常运维

```bash
# 查看日志
journalctl -u ailearnex -f

# 重启服务
systemctl restart ailearnex

# 更新代码后重启
cd /opt/AILearnEx/backend
git pull  # 或直接覆盖文件
alembic upgrade head
systemctl restart ailearnex
```
