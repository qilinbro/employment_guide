# 就业信息推荐与指南系统 - 部署指南

## 系统要求

### 最低配置要求
- **操作系统**: Linux (Ubuntu 18.04+) / Windows 10+ / macOS 10.14+
- **Python版本**: Python 3.8 或更高版本
- **内存**: 最少 2GB RAM
- **存储**: 最少 5GB 可用空间
- **网络**: 可访问互联网（用于爬取数据和CDN资源）

### 推荐配置
- **CPU**: 2核心以上
- **内存**: 4GB+ RAM
- **存储**: 20GB+ SSD
- **带宽**: 10Mbps+

## 快速启动

### 1. 环境准备

```bash
# 克隆项目（或解压项目文件）
cd employment_guide

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境（Linux/macOS）
source venv/bin/activate

# 激活虚拟环境（Windows）
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 初始化数据库

```bash
# 初始化数据库和管理员账户
python app.py init-db

# 创建示例数据（可选）
python app.py create-sample-data

# 运行爬虫获取职位数据（可选）
python app.py run-crawler
```

### 3. 启动应用

```bash
# 开发模式启动
python app.py

# 或者使用Flask命令
flask run
```

应用将在 `http://localhost:5000` 启动

**默认管理员账户:**
- 用户名: `admin`
- 密码: `admin123`
- 管理后台: `http://localhost:5000/admin`

## 详细部署步骤

### 开发环境部署

1. **下载并安装依赖**
```bash
git clone <repository-url>  # 或解压项目文件
cd employment_guide
python -m venv venv
source venv/bin/activate  # Windows用户使用 venv\Scripts\activate
pip install -r requirements.txt
```

2. **配置环境变量**
```bash
# 创建 .env 文件（可选）
echo "FLASK_ENV=development" > .env
echo "SECRET_KEY=your-secret-key-here" >> .env
```

3. **初始化数据库**
```bash
python app.py init-db
python app.py create-sample-data
```

4. **启动开发服务器**
```bash
python app.py
```

### 生产环境部署

#### 使用 Gunicorn + Nginx

1. **安装 Gunicorn**
```bash
pip install gunicorn
```

2. **创建 Gunicorn 配置文件** (`gunicorn.conf.py`)
```python
bind = "127.0.0.1:8000"
workers = 4
worker_class = "sync"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 50
timeout = 30
keepalive = 2
user = "www-data"
group = "www-data"
```

3. **创建启动脚本** (`start.sh`)
```bash
#!/bin/bash
cd /path/to/employment_guide
source venv/bin/activate
gunicorn -c gunicorn.conf.py app:app
```

4. **配置 Nginx**
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /path/to/employment_guide/static;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

5. **创建系统服务** (`/etc/systemd/system/employment-guide.service`)
```ini
[Unit]
Description=Employment Guide Web Application
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/path/to/employment_guide
Environment="PATH=/path/to/employment_guide/venv/bin"
ExecStart=/path/to/employment_guide/venv/bin/gunicorn -c gunicorn.conf.py app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

6. **启动服务**
```bash
sudo systemctl daemon-reload
sudo systemctl enable employment-guide
sudo systemctl start employment-guide
sudo systemctl restart nginx
```

#### 使用 Docker 部署

1. **创建 Dockerfile**
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
```

2. **创建 docker-compose.yml**
```yaml
version: '3.8'

services:
  employment-guide:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - SECRET_KEY=your-secret-key-here
    volumes:
      - ./data:/app/data
    restart: unless-stopped
    
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf
      - ./static:/var/www/static
    depends_on:
      - employment-guide
    restart: unless-stopped
```

3. **启动 Docker 服务**
```bash
docker-compose up -d
```

## 配置说明

### 环境配置

在 `config.py` 中可以修改以下配置：

```python
class ProductionConfig(Config):
    DEBUG = False
    # 数据库配置
    SQLALCHEMY_DATABASE_URI = 'sqlite:///employment_guide.db'
    # 或 MySQL: 'mysql://user:pass@localhost/dbname'
    
    # 密钥配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key'
    
    # 爬虫配置
    CRAWLER_DELAY = 2  # 爬虫延迟（秒）
    MAX_CRAWLER_THREADS = 2  # 最大爬虫线程数
    
    # 分页配置
    POSTS_PER_PAGE = 20
    JOBS_PER_PAGE = 20
```

### 数据库配置

**SQLite (默认)**
```python
SQLALCHEMY_DATABASE_URI = 'sqlite:///employment_guide.db'
```

**MySQL**
```python
# 安装 PyMySQL: pip install PyMySQL
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://username:password@localhost/employment_guide?charset=utf8mb4'
```

**PostgreSQL**
```python
# 安装 psycopg2: pip install psycopg2-binary
SQLALCHEMY_DATABASE_URI = 'postgresql://username:password@localhost/employment_guide'
```

## 数据管理

### 数据备份

```bash
# SQLite 数据备份
cp employment_guide.db backup_$(date +%Y%m%d_%H%M%S).db

# MySQL 数据备份
mysqldump -u username -p employment_guide > backup_$(date +%Y%m%d_%H%M%S).sql
```

### 数据迁移

```bash
# 如果需要更新数据库结构
python app.py upgrade-db  # 需要实现迁移脚本
```

### 定时任务配置

使用 crontab 设置定时爬虫任务：

```bash
# 编辑 crontab
crontab -e

# 添加以下行（每天凌晨2点运行爬虫）
0 2 * * * cd /path/to/employment_guide && ./venv/bin/python app.py run-crawler >> logs/crawler.log 2>&1
```

## 监控和维护

### 日志管理

应用日志位置：
- 应用日志: `employment_guide.log`
- 爬虫日志: `logs/crawler.log`
- Nginx日志: `/var/log/nginx/`

### 性能监控

1. **系统资源监控**
```bash
# 查看系统资源使用
htop
df -h
free -h
```

2. **应用性能监控**
```bash
# 查看 Gunicorn 进程
ps aux | grep gunicorn

# 查看端口占用
netstat -tlnp | grep :8000
```

### 数据库维护

```bash
# SQLite 数据库维护
sqlite3 employment_guide.db "VACUUM;"
sqlite3 employment_guide.db "REINDEX;"

# 查看数据库大小
ls -lh employment_guide.db
```

## 常见问题解决

### 1. 端口被占用

```bash
# 查看端口占用
netstat -tlnp | grep :5000

# 杀死占用端口的进程
sudo kill -9 <PID>
```

### 2. 权限问题

```bash
# 修改文件权限
chmod +x start.sh
chown -R www-data:www-data /path/to/employment_guide
```

### 3. 静态文件不加载

检查 Nginx 配置和静态文件目录权限：
```bash
# 确保静态文件目录存在
ls -la static/

# 检查 Nginx 配置
nginx -t
```

### 4. 数据库连接失败

- 检查数据库配置
- 确认数据库服务运行状态
- 验证用户权限

### 5. 爬虫失败

- 检查网络连接
- 确认目标网站可访问
- 调整爬虫延迟和并发数

## 安全建议

1. **定期更新**
   - 及时更新 Python 依赖包
   - 更新操作系统安全补丁

2. **访问控制**
   - 使用防火墙限制访问
   - 配置 fail2ban 防止暴力破解

3. **数据保护**
   - 定期备份数据库
   - 启用 HTTPS (SSL/TLS)

4. **监控告警**
   - 设置日志监控
   - 配置性能告警

## 升级说明

### 升级步骤

1. **备份数据**
```bash
# 备份数据库
cp employment_guide.db backup.db

# 备份配置文件
cp config.py config.py.bak
```

2. **更新代码**
```bash
# 下载新版本代码
# 替换文件（保留配置和数据）
```

3. **更新依赖**
```bash
pip install -r requirements.txt --upgrade
```

4. **数据库迁移**
```bash
python app.py upgrade-db  # 如需要
```

5. **重启服务**
```bash
sudo systemctl restart employment-guide
sudo systemctl restart nginx
```

## 技术支持

如遇到问题，请检查：
1. 系统日志和应用日志
2. 数据库连接状态
3. 网络连接状况
4. 系统资源使用情况

联系方式：
- 邮件: support@employment-guide.com
- 文档: 查看系统设计文档和源代码注释