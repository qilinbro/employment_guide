# 就业信息推荐与指南系统 - 系统设计文档

## 1. 系统总体架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                        用户界面层 (Presentation Layer)                        │
├─────────────────────────────────────────────────────────────────┤
│  Web浏览器 (Chrome, Firefox, Safari, Edge)                       │
│  ├── HTML5 + CSS3 + Bootstrap 5                                │
│  ├── JavaScript + jQuery                                       │
│  └── 响应式设计 (桌面端 + 移动端)                                    │
└─────────────────────────────────────────────────────────────────┘
                                    │
                               HTTP/HTTPS
                                    │
┌─────────────────────────────────────────────────────────────────┐
│                        Web服务层 (Web Service Layer)                        │
├─────────────────────────────────────────────────────────────────┤
│  Flask Web Framework (Python)                                  │
│  ├── 路由管理 (Blueprint)                                        │
│  ├── 模板引擎 (Jinja2)                                          │
│  ├── 表单处理 (Flask-WTF)                                       │
│  ├── 用户认证 (Flask-Login)                                      │
│  └── 会话管理 (Flask-Session)                                    │
└─────────────────────────────────────────────────────────────────┘
                                    │
┌─────────────────────────────────────────────────────────────────┐
│                        业务逻辑层 (Business Logic Layer)                      │
├─────────────────────────────────────────────────────────────────┤
│  ├── 用户管理系统                                                  │
│  │   ├── 用户注册/登录                                            │
│  │   ├── 个人信息管理                                            │
│  │   └── 权限控制                                               │
│  │                                                           │
│  ├── 招聘信息系统                                                │
│  │   ├── 信息展示/搜索                                           │
│  │   ├── 筛选/排序                                              │
│  │   └── 申请记录                                               │
│  │                                                           │
│  ├── 智能匹配系统                                                │
│  │   ├── 用户画像分析                                            │
│  │   ├── 职位特征提取                                            │
│  │   └── 匹配算法                                               │
│  │                                                           │
│  ├── 内容管理系统                                                │
│  │   ├── 就业指南管理                                            │
│  │   ├── 内容分类                                               │
│  │   └── 内容推荐                                               │
│  │                                                           │
│  └── 数据采集系统                                                │
│      ├── 网络爬虫                                               │
│      ├── 数据清洗                                               │
│      └── 定时任务                                               │
└─────────────────────────────────────────────────────────────────┘
                                    │
┌─────────────────────────────────────────────────────────────────┐
│                        数据访问层 (Data Access Layer)                        │
├─────────────────────────────────────────────────────────────────┤
│  SQLAlchemy ORM                                                │
│  ├── 模型定义                                                    │
│  ├── 查询构建                                                    │
│  ├── 事务管理                                                    │
│  └── 连接池                                                     │
└─────────────────────────────────────────────────────────────────┘
                                    │
┌─────────────────────────────────────────────────────────────────┐
│                         数据存储层 (Data Storage Layer)                       │
├─────────────────────────────────────────────────────────────────┤
│  SQLite 数据库                                                  │
│  ├── 用户数据                                                    │
│  ├── 职位数据                                                    │
│  ├── 内容数据                                                    │
│  ├── 日志数据                                                    │
│  └── 系统配置                                                    │
└─────────────────────────────────────────────────────────────────┘
```

## 2. 功能结构图

```
就业信息推荐与指南系统
├── 前台用户系统
│   ├── 首页
│   │   ├── 系统介绍
│   │   ├── 统计数据展示
│   │   ├── 推荐职位
│   │   ├── 最新职位
│   │   └── 就业指南预览
│   │
│   ├── 用户认证
│   │   ├── 用户注册
│   │   ├── 用户登录
│   │   ├── 密码找回
│   │   └── 第三方登录 (可选)
│   │
│   ├── 个人中心
│   │   ├── 基本信息管理
│   │   ├── 求职意向设置
│   │   ├── 简历管理
│   │   ├── 申请记录
│   │   └── 密码修改
│   │
│   ├── 职位搜索
│   │   ├── 关键词搜索
│   │   ├── 高级筛选
│   │   ├── 地区筛选
│   │   ├── 薪资筛选
│   │   ├── 公司筛选
│   │   └── 排序功能
│   │
│   ├── 职位详情
│   │   ├── 职位信息展示
│   │   ├── 公司信息
│   │   ├── 匹配度显示
│   │   ├── 职位申请
│   │   ├── 相关职位
│   │   └── 分享功能
│   │
│   ├── 智能推荐
│   │   ├── 个性化推荐
│   │   ├── 匹配度排序
│   │   ├── 推荐理由
│   │   └── 反馈机制
│   │
│   ├── 就业指南
│   │   ├── 分类浏览
│   │   ├── 文章搜索
│   │   ├── 热门文章
│   │   ├── 最新文章
│   │   └── 文章详情
│   │
│   └── 其他功能
│       ├── 全站搜索
│       ├── 收藏夹
│       ├── 消息通知
│       └── 帮助中心
│
└── 后台管理系统
    ├── 仪表板
    │   ├── 数据统计
    │   ├── 图表展示
    │   ├── 最新动态
    │   └── 快速操作
    │
    ├── 用户管理
    │   ├── 用户列表
    │   ├── 用户详情
    │   ├── 用户状态管理
    │   └── 用户权限设置
    │
    ├── 职位管理
    │   ├── 职位列表
    │   ├── 职位审核
    │   ├── 职位编辑
    │   ├── 批量操作
    │   └── 职位统计
    │
    ├── 内容管理
    │   ├── 文章管理
    │   ├── 分类管理
    │   ├── 标签管理
    │   └── 内容审核
    │
    ├── 爬虫管理
    │   ├── 爬虫配置
    │   ├── 任务调度
    │   ├── 运行状态
    │   └── 数据质量
    │
    ├── 系统管理
    │   ├── 系统配置
    │   ├── 操作日志
    │   ├── 性能监控
    │   └── 数据备份
    │
    └── 统计分析
        ├── 用户统计
        ├── 职位统计  
        ├── 访问统计
        └── 报表生成
```

## 3. 数据库表设计

### 3.1 用户相关表

**用户表 (users)**
| 字段名 | 数据类型 | 约束 | 说明 |
|--------|----------|------|------|
| id | INTEGER | PRIMARY KEY | 用户ID |
| username | VARCHAR(80) | UNIQUE, NOT NULL | 用户名 |
| email | VARCHAR(120) | UNIQUE, NOT NULL | 邮箱 |
| password_hash | VARCHAR(128) | NOT NULL | 密码哈希 |
| real_name | VARCHAR(50) | | 真实姓名 |
| gender | VARCHAR(10) | | 性别 |
| age | INTEGER | | 年龄 |
| phone | VARCHAR(20) | | 手机号码 |
| education | VARCHAR(50) | | 学历 |
| major | VARCHAR(100) | | 专业 |
| skills | TEXT | | 技能(逗号分隔) |
| work_experience | INTEGER | DEFAULT 0 | 工作经验年限 |
| target_city | VARCHAR(100) | | 意向城市 |
| target_position | VARCHAR(100) | | 意向岗位 |
| expected_salary_min | INTEGER | | 期望薪资下限 |
| expected_salary_max | INTEGER | | 期望薪资上限 |
| is_admin | BOOLEAN | DEFAULT FALSE | 是否管理员 |
| is_active | BOOLEAN | DEFAULT TRUE | 是否激活 |
| created_at | DATETIME | DEFAULT NOW | 创建时间 |
| last_login | DATETIME | | 最后登录时间 |

### 3.2 招聘信息相关表

**招聘信息表 (job_info)**
| 字段名 | 数据类型 | 约束 | 说明 |
|--------|----------|------|------|
| id | INTEGER | PRIMARY KEY | 职位ID |
| title | VARCHAR(200) | NOT NULL | 岗位名称 |
| company | VARCHAR(200) | NOT NULL | 招聘单位 |
| location | VARCHAR(100) | | 工作地点 |
| salary_min | INTEGER | | 薪资下限 |
| salary_max | INTEGER | | 薪资上限 |
| salary_desc | VARCHAR(100) | | 薪资描述 |
| education_required | VARCHAR(50) | | 学历要求 |
| experience_required | VARCHAR(50) | | 经验要求 |
| skills_required | TEXT | | 技能要求 |
| major_required | VARCHAR(200) | | 专业要求 |
| description | TEXT | | 职位描述 |
| requirements | TEXT | | 任职要求 |
| benefits | TEXT | | 福利待遇 |
| contact_person | VARCHAR(50) | | 联系人 |
| contact_phone | VARCHAR(20) | | 联系电话 |
| contact_email | VARCHAR(120) | | 联系邮箱 |
| application_method | TEXT | | 报名方式 |
| source | VARCHAR(100) | | 信息来源 |
| source_url | VARCHAR(500) | | 源链接 |
| status | VARCHAR(20) | DEFAULT 'active' | 状态 |
| is_featured | BOOLEAN | DEFAULT FALSE | 是否推荐 |
| view_count | INTEGER | DEFAULT 0 | 浏览次数 |
| created_at | DATETIME | DEFAULT NOW | 创建时间 |
| updated_at | DATETIME | DEFAULT NOW | 更新时间 |
| expire_date | DATETIME | | 过期时间 |

**求职申请表 (job_applications)**
| 字段名 | 数据类型 | 约束 | 说明 |
|--------|----------|------|------|
| id | INTEGER | PRIMARY KEY | 申请ID |
| user_id | INTEGER | FOREIGN KEY | 用户ID |
| job_id | INTEGER | FOREIGN KEY | 职位ID |
| status | VARCHAR(20) | DEFAULT 'applied' | 申请状态 |
| notes | TEXT | | 备注 |
| applied_at | DATETIME | DEFAULT NOW | 申请时间 |

### 3.3 内容管理相关表

**就业指南表 (guide_articles)**
| 字段名 | 数据类型 | 约束 | 说明 |
|--------|----------|------|------|
| id | INTEGER | PRIMARY KEY | 文章ID |
| title | VARCHAR(200) | NOT NULL | 标题 |
| content | TEXT | NOT NULL | 内容 |
| summary | TEXT | | 摘要 |
| category | VARCHAR(50) | | 分类 |
| tags | VARCHAR(200) | | 标签(逗号分隔) |
| author | VARCHAR(50) | | 作者 |
| is_published | BOOLEAN | DEFAULT TRUE | 是否发布 |
| is_featured | BOOLEAN | DEFAULT FALSE | 是否推荐 |
| view_count | INTEGER | DEFAULT 0 | 浏览次数 |
| created_at | DATETIME | DEFAULT NOW | 创建时间 |
| updated_at | DATETIME | DEFAULT NOW | 更新时间 |

### 3.4 系统管理相关表

**系统日志表 (system_logs)**
| 字段名 | 数据类型 | 约束 | 说明 |
|--------|----------|------|------|
| id | INTEGER | PRIMARY KEY | 日志ID |
| user_id | INTEGER | FOREIGN KEY | 用户ID |
| action | VARCHAR(100) | NOT NULL | 操作类型 |
| description | TEXT | | 操作描述 |
| ip_address | VARCHAR(50) | | IP地址 |
| user_agent | VARCHAR(500) | | 用户代理 |
| created_at | DATETIME | DEFAULT NOW | 创建时间 |

**爬虫记录表 (crawler_records)**
| 字段名 | 数据类型 | 约束 | 说明 |
|--------|----------|------|------|
| id | INTEGER | PRIMARY KEY | 记录ID |
| source_name | VARCHAR(100) | NOT NULL | 数据源名称 |
| source_url | VARCHAR(500) | | 源URL |
| total_crawled | INTEGER | DEFAULT 0 | 爬取总数 |
| success_count | INTEGER | DEFAULT 0 | 成功数量 |
| failed_count | INTEGER | DEFAULT 0 | 失败数量 |
| status | VARCHAR(20) | DEFAULT 'running' | 状态 |
| error_message | TEXT | | 错误信息 |
| started_at | DATETIME | DEFAULT NOW | 开始时间 |
| completed_at | DATETIME | | 完成时间 |

## 4. 数据库关系图

```
users ||--o{ job_applications : applies
job_info ||--o{ job_applications : receives
users ||--o{ system_logs : generates

分类说明:
- ||--o{ : 一对多关系
- }o--|| : 多对一关系
- }o--o{ : 多对多关系
```

## 5. 技术选型说明

**后端技术栈:**
- Python 3.8+
- Flask 2.3.3 (Web框架)
- SQLAlchemy (ORM)
- Flask-Login (用户认证)
- Flask-WTF (表单处理)
- Requests + BeautifulSoup4 (网络爬虫)
- Jieba (中文分词)

**前端技术栈:**
- HTML5 + CSS3
- Bootstrap 5.1.3 (UI框架)
- jQuery 3.6.0 (JavaScript库)
- Bootstrap Icons (图标)

**数据库:**
- SQLite (开发/小规模部署)
- 可扩展至 MySQL/PostgreSQL

**部署环境:**
- Linux/Windows Server
- Nginx (Web服务器)
- Gunicorn (WSGI服务器)

## 6. 安全考虑

1. **用户认证安全**
   - 密码加密存储 (Werkzeug)
   - 会话管理
   - CSRF保护
   - 登录失败限制

2. **数据安全**
   - SQL注入防护 (ORM)
   - XSS防护 (模板转义)
   - 输入验证
   - 数据备份

3. **爬虫合规**
   - 遵守robots.txt
   - 请求频率限制
   - 只爬取公开信息
   - 用户代理标识

## 7. 性能优化

1. **数据库优化**
   - 添加必要索引
   - 查询优化
   - 分页加载
   - 连接池管理

2. **前端优化**
   - 静态资源CDN
   - 图片懒加载
   - 代码压缩
   - 浏览器缓存

3. **后端优化**
   - 缓存机制
   - 异步任务
   - 负载均衡
   - 监控报警