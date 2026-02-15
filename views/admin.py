from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from flask_login import login_required, current_user
from functools import wraps
from models import db, User, JobInfo, GuideArticle, JobApplication, SystemLog, CrawlerRecord
from forms import ProfileForm
from sqlalchemy import desc, func
from datetime import datetime, timedelta
import os

admin = Blueprint('admin', __name__)

def admin_required(f):
    """管理员权限装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('您没有权限访问该页面。', 'error')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@admin.route('/')
@login_required
@admin_required
def dashboard():
    """管理后台首页"""
    # 统计数据
    stats = {
        'total_users': User.query.count(),
        'active_users': User.query.filter_by(is_active=True).count(),
        'total_jobs': JobInfo.query.count(),
        'active_jobs': JobInfo.query.filter_by(status='active').count(),
        'total_guides': GuideArticle.query.count(),
        'published_guides': GuideArticle.query.filter_by(is_published=True).count(),
        'total_applications': JobApplication.query.count(),
        'today_applications': JobApplication.query.filter(
            JobApplication.applied_at >= datetime.utcnow().date()
        ).count()
    }
    
    # 最近7天的数据统计
    week_ago = datetime.utcnow() - timedelta(days=7)
    
    # 每日新用户
    daily_users = db.session.query(
        func.date(User.created_at).label('date'),
        func.count(User.id).label('count')
    ).filter(User.created_at >= week_ago)\
     .group_by(func.date(User.created_at))\
     .order_by('date').all()
    
    # 每日新职位
    daily_jobs = db.session.query(
        func.date(JobInfo.created_at).label('date'),
        func.count(JobInfo.id).label('count')
    ).filter(JobInfo.created_at >= week_ago)\
     .group_by(func.date(JobInfo.created_at))\
     .order_by('date').all()
    
    # 每日申请数
    daily_applications = db.session.query(
        func.date(JobApplication.applied_at).label('date'),
        func.count(JobApplication.id).label('count')
    ).filter(JobApplication.applied_at >= week_ago)\
     .group_by(func.date(JobApplication.applied_at))\
     .order_by('date').all()
    
    # 最新活动日志
    recent_logs = SystemLog.query.order_by(desc(SystemLog.created_at)).limit(10).all()
    
    # 热门职位
    popular_jobs = JobInfo.query.filter_by(status='active')\
        .order_by(desc(JobInfo.view_count)).limit(10).all()
    
    return render_template('admin/dashboard.html',
                         title='管理后台',
                         stats=stats,
                         daily_users=daily_users,
                         daily_jobs=daily_jobs,
                         daily_applications=daily_applications,
                         recent_logs=recent_logs,
                         popular_jobs=popular_jobs)

@admin.route('/users')
@login_required
@admin_required
def users():
    """用户管理"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '').strip()
    
    query = User.query
    
    if search:
        query = query.filter(
            db.or_(
                User.username.contains(search),
                User.email.contains(search),
                User.real_name.contains(search)
            )
        )
    
    users_pagination = query.order_by(desc(User.created_at)).paginate(
        page=page,
        per_page=20,
        error_out=False
    )
    
    return render_template('admin/users.html',
                         title='用户管理',
                         users=users_pagination,
                         search=search)

@admin.route('/users/<int:id>')
@login_required
@admin_required
def user_detail(id):
    """用户详情"""
    user = User.query.get_or_404(id)
    
    # 用户申请记录
    applications = JobApplication.query.filter_by(user_id=user.id)\
        .order_by(desc(JobApplication.applied_at)).limit(20).all()
    
    # 用户操作日志
    logs = SystemLog.query.filter_by(user_id=user.id)\
        .order_by(desc(SystemLog.created_at)).limit(20).all()
    
    return render_template('admin/user_detail.html',
                         title=f'用户详情 - {user.username}',
                         user=user,
                         applications=applications,
                         logs=logs)

@admin.route('/users/<int:id>/toggle-status', methods=['POST'])
@login_required
@admin_required
def toggle_user_status(id):
    """切换用户状态"""
    user = User.query.get_or_404(id)
    
    if user.id == current_user.id:
        return jsonify({'success': False, 'message': '不能禁用自己的账户'})
    
    user.is_active = not user.is_active
    db.session.commit()
    
    status_text = '启用' if user.is_active else '禁用'
    
    # 记录操作日志
    log = SystemLog(
        user_id=current_user.id,
        action='toggle_user_status',
        description=f'管理员{status_text}了用户 {user.username}'
    )
    db.session.add(log)
    db.session.commit()
    
    return jsonify({
        'success': True, 
        'message': f'用户已{status_text}',
        'is_active': user.is_active
    })

@admin.route('/jobs')
@login_required
@admin_required
def jobs():
    """招聘信息管理"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()
    
    query = JobInfo.query
    
    if search:
        query = query.filter(
            db.or_(
                JobInfo.title.contains(search),
                JobInfo.company.contains(search)
            )
        )
    
    if status:
        query = query.filter(JobInfo.status == status)
    
    jobs_pagination = query.order_by(desc(JobInfo.created_at)).paginate(
        page=page,
        per_page=20,
        error_out=False
    )
    
    return render_template('admin/jobs.html',
                         title='招聘信息管理',
                         jobs=jobs_pagination,
                         search=search,
                         status=status)

@admin.route('/jobs/<int:id>/toggle-status', methods=['POST'])
@login_required
@admin_required
def toggle_job_status(id):
    """切换职位状态"""
    job = JobInfo.query.get_or_404(id)
    
    if job.status == 'active':
        job.status = 'inactive'
        message = '职位已下线'
    else:
        job.status = 'active'
        message = '职位已上线'
    
    db.session.commit()
    
    # 记录操作日志
    log = SystemLog(
        user_id=current_user.id,
        action='toggle_job_status',
        description=f'管理员切换了职位状态: {job.title} - {job.status}'
    )
    db.session.add(log)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': message,
        'status': job.status
    })

@admin.route('/jobs/<int:id>/toggle-featured', methods=['POST'])
@login_required
@admin_required
def toggle_job_featured(id):
    """切换职位推荐状态"""
    job = JobInfo.query.get_or_404(id)
    
    job.is_featured = not job.is_featured
    db.session.commit()
    
    status_text = '推荐' if job.is_featured else '取消推荐'
    
    # 记录操作日志
    log = SystemLog(
        user_id=current_user.id,
        action='toggle_job_featured',
        description=f'管理员{status_text}了职位: {job.title}'
    )
    db.session.add(log)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': f'职位已{status_text}',
        'is_featured': job.is_featured
    })

@admin.route('/guides')
@login_required
@admin_required
def guides():
    """就业指南管理"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '').strip()
    category = request.args.get('category', '').strip()
    
    query = GuideArticle.query
    
    if search:
        query = query.filter(
            db.or_(
                GuideArticle.title.contains(search),
                GuideArticle.content.contains(search)
            )
        )
    
    if category:
        query = query.filter(GuideArticle.category == category)
    
    guides_pagination = query.order_by(desc(GuideArticle.created_at)).paginate(
        page=page,
        per_page=20,
        error_out=False
    )
    
    return render_template('admin/guides.html',
                         title='就业指南管理',
                         guides=guides_pagination,
                         search=search,
                         category=category)

@admin.route('/guides/<int:id>/toggle-published', methods=['POST'])
@login_required
@admin_required
def toggle_guide_published(id):
    """切换指南发布状态"""
    guide = GuideArticle.query.get_or_404(id)
    
    guide.is_published = not guide.is_published
    db.session.commit()
    
    status_text = '发布' if guide.is_published else '下线'
    
    # 记录操作日志
    log = SystemLog(
        user_id=current_user.id,
        action='toggle_guide_published',
        description=f'管理员{status_text}了指南: {guide.title}'
    )
    db.session.add(log)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': f'指南已{status_text}',
        'is_published': guide.is_published
    })

@admin.route('/crawler')
@login_required
@admin_required
def crawler():
    """爬虫管理"""
    page = request.args.get('page', 1, type=int)
    
    records = CrawlerRecord.query.order_by(desc(CrawlerRecord.started_at)).paginate(
        page=page,
        per_page=20,
        error_out=False
    )
    
    return render_template('admin/crawler.html',
                         title='爬虫管理',
                         records=records)

@admin.route('/crawler/run', methods=['POST'])
@login_required
@admin_required
def run_crawler():
    """手动运行爬虫"""
    from crawler.job_crawler import JobCrawler
    
    try:
        crawler = JobCrawler()
        result = crawler.run_all()
        
        # 记录操作日志
        log = SystemLog(
            user_id=current_user.id,
            action='run_crawler',
            description='管理员手动运行爬虫'
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({'success': True, 'message': '爬虫任务已开始运行'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'爬虫运行失败: {str(e)}'})

@admin.route('/logs')
@login_required
@admin_required
def logs():
    """系统日志"""
    page = request.args.get('page', 1, type=int)
    action = request.args.get('action', '').strip()
    
    query = SystemLog.query
    
    if action:
        query = query.filter(SystemLog.action.contains(action))
    
    logs_pagination = query.order_by(desc(SystemLog.created_at)).paginate(
        page=page,
        per_page=50,
        error_out=False
    )
    
    return render_template('admin/logs.html',
                         title='系统日志',
                         logs=logs_pagination,
                         action=action)