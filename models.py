from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """用户模型"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    
    # 个人信息
    real_name = db.Column(db.String(50))
    gender = db.Column(db.String(10))  # 男/女
    age = db.Column(db.Integer)
    phone = db.Column(db.String(20))
    education = db.Column(db.String(50))  # 学历：高中/大专/本科/硕士/博士
    major = db.Column(db.String(100))  # 专业
    skills = db.Column(db.Text)  # 技能，逗号分隔
    work_experience = db.Column(db.Integer, default=0)  # 工作经验年限
    
    # 求职意向
    target_city = db.Column(db.String(100))  # 意向城市
    target_position = db.Column(db.String(100))  # 意向岗位
    expected_salary_min = db.Column(db.Integer)  # 期望薪资下限
    expected_salary_max = db.Column(db.Integer)  # 期望薪资上限
    
    # 系统信息
    is_admin = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # 关联关系
    applications = db.relationship('JobApplication', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        """设置密码"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)
    
    def get_skills_list(self):
        """获取技能列表"""
        if self.skills:
            return [skill.strip() for skill in self.skills.split(',') if skill.strip()]
        return []
    
    def __repr__(self):
        return f'<User {self.username}>'

class JobInfo(db.Model):
    """招聘信息模型"""
    __tablename__ = 'job_info'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)  # 岗位名称
    company = db.Column(db.String(200), nullable=False)  # 招聘单位
    location = db.Column(db.String(100))  # 工作地点
    salary_min = db.Column(db.Integer)  # 薪资下限
    salary_max = db.Column(db.Integer)  # 薪资上限
    salary_desc = db.Column(db.String(100))  # 薪资描述
    
    # 职位要求
    education_required = db.Column(db.String(50))  # 学历要求
    experience_required = db.Column(db.String(50))  # 经验要求
    skills_required = db.Column(db.Text)  # 技能要求
    major_required = db.Column(db.String(200))  # 专业要求
    
    # 职位描述
    description = db.Column(db.Text)  # 职位描述
    requirements = db.Column(db.Text)  # 任职要求
    benefits = db.Column(db.Text)  # 福利待遇
    
    # 联系方式
    contact_person = db.Column(db.String(50))  # 联系人
    contact_phone = db.Column(db.String(20))  # 联系电话
    contact_email = db.Column(db.String(120))  # 联系邮箱
    application_method = db.Column(db.Text)  # 报名方式
    
    # 系统信息
    source = db.Column(db.String(100))  # 信息来源
    source_url = db.Column(db.String(500))  # 源链接
    status = db.Column(db.String(20), default='active')  # 状态：active/inactive/expired
    is_featured = db.Column(db.Boolean, default=False)  # 是否推荐
    view_count = db.Column(db.Integer, default=0)  # 浏览次数
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    expire_date = db.Column(db.DateTime)  # 过期时间
    
    # 关联关系
    applications = db.relationship('JobApplication', backref='job', lazy='dynamic')
    
    def get_skills_required_list(self):
        """获取技能要求列表"""
        if self.skills_required:
            return [skill.strip() for skill in self.skills_required.split(',') if skill.strip()]
        return []
    
    def is_expired(self):
        """检查是否过期"""
        if self.expire_date:
            return datetime.utcnow() > self.expire_date
        return False
    
    def __repr__(self):
        return f'<JobInfo {self.title} - {self.company}>'

class JobApplication(db.Model):
    """求职申请记录模型"""
    __tablename__ = 'job_applications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey('job_info.id'), nullable=False)
    
    status = db.Column(db.String(20), default='applied')  # applied/viewed/contacted/rejected
    notes = db.Column(db.Text)  # 备注
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<JobApplication {self.user_id} -> {self.job_id}>'

class GuideArticle(db.Model):
    """就业指南文章模型"""
    __tablename__ = 'guide_articles'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    summary = db.Column(db.Text)  # 文章摘要
    
    category = db.Column(db.String(50))  # 分类：policy/resume/interview/career
    tags = db.Column(db.String(200))  # 标签，逗号分隔
    
    author = db.Column(db.String(50))
    is_published = db.Column(db.Boolean, default=True)
    is_featured = db.Column(db.Boolean, default=False)
    view_count = db.Column(db.Integer, default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_tags_list(self):
        """获取标签列表"""
        if self.tags:
            return [tag.strip() for tag in self.tags.split(',') if tag.strip()]
        return []
    
    def __repr__(self):
        return f'<GuideArticle {self.title}>'

class SystemLog(db.Model):
    """系统日志模型"""
    __tablename__ = 'system_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    action = db.Column(db.String(100), nullable=False)  # 操作类型
    description = db.Column(db.Text)  # 操作描述
    ip_address = db.Column(db.String(50))  # IP地址
    user_agent = db.Column(db.String(500))  # 用户代理
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<SystemLog {self.action} by {self.user_id}>'

class CrawlerRecord(db.Model):
    """爬虫记录模型"""
    __tablename__ = 'crawler_records'
    
    id = db.Column(db.Integer, primary_key=True)
    source_name = db.Column(db.String(100), nullable=False)  # 数据源名称
    source_url = db.Column(db.String(500))  # 源URL
    
    total_crawled = db.Column(db.Integer, default=0)  # 爬取总数
    success_count = db.Column(db.Integer, default=0)  # 成功数量
    failed_count = db.Column(db.Integer, default=0)  # 失败数量
    
    status = db.Column(db.String(20), default='running')  # running/completed/failed
    error_message = db.Column(db.Text)  # 错误信息
    
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<CrawlerRecord {self.source_name} - {self.status}>'