import os
import click
from flask import Flask
from flask_login import LoginManager
from config import config
from models import db, User
from utils.helpers import register_template_functions

def create_app(config_name=None):
    """应用工厂函数"""
    if config_name is None:
        config_name = os.environ.get('FLASK_CONFIG', 'default')
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # 创建必要的目录
    os.makedirs(app.config.get('UPLOAD_FOLDER', 'static/uploads'), exist_ok=True)
    
    # 初始化扩展
    db.init_app(app)
    
    # 初始化登录管理器
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '请先登录以访问此页面。'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # 注册模板函数
    register_template_functions(app)
    
    # 注册蓝图
    from views.main import main as main_blueprint
    app.register_blueprint(main_blueprint)
    
    from views.auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint, url_prefix='/auth')
    
    from views.jobs import jobs as jobs_blueprint
    app.register_blueprint(jobs_blueprint, url_prefix='/jobs')
    
    from views.guides import guides as guides_blueprint
    app.register_blueprint(guides_blueprint, url_prefix='/guides')
    
    from views.admin import admin as admin_blueprint
    app.register_blueprint(admin_blueprint, url_prefix='/admin')
    
    # CLI命令
    @app.cli.command()
    def init_db():
        """初始化数据库"""
        db.create_all()
        click.echo('数据库初始化完成!')
        
        # 创建管理员账户
        admin_user = User.query.filter_by(username='admin').first()
        if not admin_user:
            admin_user = User(
                username='admin',
                email='admin@employment.com',
                real_name='系统管理员',
                is_admin=True
            )
            admin_user.set_password('admin123')
            db.session.add(admin_user)
            db.session.commit()
            click.echo('管理员账户创建完成! 用户名: admin, 密码: admin123')
    
    @app.cli.command()
    def create_sample_data():
        """创建示例数据"""
        from models import JobInfo, GuideArticle
        from datetime import datetime, timedelta
        
        # 创建示例招聘信息
        sample_jobs = [
            {
                'title': 'Python后端开发工程师',
                'company': '科技创新公司',
                'location': '北京市',
                'salary_min': 8000,
                'salary_max': 15000,
                'education_required': '本科',
                'experience_required': '1-3年',
                'skills_required': 'Python, Flask, MySQL, Redis',
                'description': '负责后端API开发，参与系统架构设计。',
                'requirements': '熟悉Python Web开发，数据库设计经验。',
                'contact_email': 'hr@tech.com',
                'expire_date': datetime.utcnow() + timedelta(days=30)
            },
            {
                'title': '前端开发工程师',
                'company': '互联网科技公司',
                'location': '上海市',
                'salary_min': 10000,
                'salary_max': 18000,
                'education_required': '本科',
                'experience_required': '2-5年',
                'skills_required': 'JavaScript, Vue, React, CSS',
                'description': '负责前端页面开发和用户体验优化。',
                'requirements': '熟悉现代前端框架，有移动端开发经验。',
                'contact_email': 'recruit@internet.com',
                'expire_date': datetime.utcnow() + timedelta(days=30)
            }
        ]
        
        for job_data in sample_jobs:
            if not JobInfo.query.filter_by(title=job_data['title']).first():
                job = JobInfo(**job_data)
                db.session.add(job)
        
        # 创建示例就业指南
        sample_articles = [
            {
                'title': '如何写出优秀的简历',
                'content': '''一份优秀的简历应该包含以下要素：
1. 清晰的个人信息
2. 突出的工作经验
3. 相关的技能证书
4. 简洁明了的排版
5. 针对性的内容定制

简历制作技巧：
- 使用行动词汇描述工作成果
- 量化你的成就
- 保持格式一致性
- 避免语法错误''',
                'category': 'resume',
                'tags': '简历,求职技巧',
                'author': '就业指导专家'
            },
            {
                'title': '面试准备的完整指南',
                'content': '''面试前的准备工作：
1. 研究目标公司背景
2. 了解职位要求
3. 准备常见问题答案
4. 整理个人作品集
5. 选择合适的着装

面试技巧：
- 保持自信的肢体语言
- 准备STAR法则回答
- 准备有质量的问题
- 展示你的学习能力''',
                'category': 'interview',
                'tags': '面试,求职准备',
                'author': 'HR专家'
            }
        ]
        
        for article_data in sample_articles:
            if not GuideArticle.query.filter_by(title=article_data['title']).first():
                article = GuideArticle(**article_data)
                db.session.add(article)
        
        db.session.commit()
        click.echo('示例数据创建完成!')
    
    @app.cli.command()
    @click.option('--source', default='all', help='爬取数据源')
    def run_crawler(source):
        """运行爬虫"""
        from crawler.job_crawler import JobCrawler
        crawler = JobCrawler()
        if source == 'all':
            crawler.run_all()
        else:
            crawler.run_source(source)
        click.echo(f'爬虫任务完成: {source}')
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)