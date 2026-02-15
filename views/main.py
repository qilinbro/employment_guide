from flask import Blueprint, render_template, request, current_app
from models import db, JobInfo, GuideArticle, User
from sqlalchemy import desc, func
from datetime import datetime, timedelta

main = Blueprint('main', __name__)

@main.route('/')
def index():
    """首页"""
    # 获取最新招聘信息
    latest_jobs = JobInfo.query.filter_by(status='active')\
        .order_by(desc(JobInfo.created_at))\
        .limit(6).all()
    
    # 获取推荐职位
    featured_jobs = JobInfo.query.filter_by(status='active', is_featured=True)\
        .order_by(desc(JobInfo.created_at))\
        .limit(4).all()
    
    # 获取最新就业指南
    latest_guides = GuideArticle.query.filter_by(is_published=True)\
        .order_by(desc(GuideArticle.created_at))\
        .limit(4).all()
    
    # 统计数据
    stats = {
        'total_jobs': JobInfo.query.filter_by(status='active').count(),
        'total_users': User.query.filter_by(is_active=True).count(),
        'total_guides': GuideArticle.query.filter_by(is_published=True).count(),
        'new_jobs_this_week': JobInfo.query.filter(
            JobInfo.created_at >= datetime.utcnow() - timedelta(days=7),
            JobInfo.status == 'active'
        ).count()
    }
    
    return render_template('main/index.html', 
                         latest_jobs=latest_jobs,
                         featured_jobs=featured_jobs,
                         latest_guides=latest_guides,
                         stats=stats,
                         title='首页')

@main.route('/about')
def about():
    """关于我们"""
    # 统计数据
    stats = {
        'total_jobs': JobInfo.query.filter_by(status='active').count(),
        'total_users': User.query.filter_by(is_active=True).count(),
        'total_guides': GuideArticle.query.filter_by(is_published=True).count(),
        'new_jobs_this_week': JobInfo.query.filter(
            JobInfo.created_at >= datetime.utcnow() - timedelta(days=7),
            JobInfo.status == 'active'
        ).count()
    }
    
    return render_template('main/about.html',
                         title='关于我们',
                         stats=stats)

@main.route('/contact', methods=['GET', 'POST'])
def contact():
    """联系我们"""
    if request.method == 'POST':
        # 获取表单数据
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        subject = request.form.get('subject')
        message = request.form.get('message')
        
        # 打印调试信息
        print("=== 联系表单数据 ===")
        print(f"姓名: {name}")
        print(f"邮箱: {email}")
        print(f"电话: {phone}")
        print(f"主题: {subject}")
        print(f"消息: {message}")
        print("=== 原始表单数据 ===")
        print(dict(request.form))
        
        # 记录到应用日志
        current_app.logger.info(f"联系表单提交: 姓名={name}, 邮箱={email}, 主题={subject}")
        
        # 这里可以保存到数据库或发送邮件
        # 为了演示，我们只是返回成功消息
        from flask import flash, redirect, url_for
        flash('感谢您的留言！我们会尽快回复您。', 'success')
        return redirect(url_for('main.contact'))
    
    return render_template('main/contact.html', title='联系我们')

@main.route('/search')
def search():
    """全站搜索"""
    keyword = request.args.get('q', '').strip()
    page = request.args.get('page', 1, type=int)
    
    if not keyword:
        return render_template('main/search.html', title='搜索', keyword=keyword)
    
    # 搜索招聘信息
    job_query = JobInfo.query.filter_by(status='active').filter(
        db.or_(
            JobInfo.title.contains(keyword),
            JobInfo.company.contains(keyword),
            JobInfo.description.contains(keyword),
            JobInfo.skills_required.contains(keyword)
        )
    )
    
    jobs = job_query.order_by(desc(JobInfo.created_at))\
        .paginate(
            page=page, 
            per_page=current_app.config['JOBS_PER_PAGE'],
            error_out=False
        )
    
    # 搜索就业指南
    guide_query = GuideArticle.query.filter_by(is_published=True).filter(
        db.or_(
            GuideArticle.title.contains(keyword),
            GuideArticle.content.contains(keyword),
            GuideArticle.tags.contains(keyword)
        )
    )
    
    guides = guide_query.order_by(desc(GuideArticle.created_at)).limit(10).all()
    
    return render_template('main/search.html',
                         title=f'搜索: {keyword}',
                         keyword=keyword,
                         jobs=jobs,
                         guides=guides)