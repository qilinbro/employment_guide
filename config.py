import os
from datetime import timedelta

class Config:
    """应用配置类"""
    
    # 基本配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'employment-guide-secret-key-2026'
    
    # 数据库配置
    basedir = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'employment_guide.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 登录配置
    REMEMBER_COOKIE_DURATION = timedelta(days=7)
    
    # 分页配置
    POSTS_PER_PAGE = 10
    JOBS_PER_PAGE = 20
    
    # 爬虫配置
    CRAWLER_DELAY = 1  # 爬虫间隔时间（秒）
    MAX_CRAWLER_THREADS = 3  # 最大爬虫线程数
    
    # 文件上传配置
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    UPLOAD_FOLDER = os.path.join(basedir, 'static/uploads')
    
    # 日志配置
    LOG_LEVEL = 'INFO'
    LOG_FILE = 'employment_guide.log'

class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    
class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    
class TestingConfig(Config):
    """测试环境配置"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}