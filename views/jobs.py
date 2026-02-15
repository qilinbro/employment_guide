from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for, current_app
from flask_login import login_required, current_user
from models import db, JobInfo, JobApplication, User
from forms import JobSearchForm
from sqlalchemy import desc, and_, or_
from datetime import datetime
import jieba
import re

jobs = Blueprint('jobs', __name__)

def calculate_match_score(user, job):
    """计算用户与职位的匹配度"""
    if not user:
        return 0
    
    score = 0
    max_score = 100
    
    # 学历匹配 (20分)
    education_scores = {
        '高中': 1, '大专': 2, '本科': 3, '硕士': 4, '博士': 5
    }
    
    if user.education and job.education_required:
        user_edu_score = education_scores.get(user.education, 0)
        job_edu_score = education_scores.get(job.education_required, 0)
        if user_edu_score >= job_edu_score:
            score += 20
        elif user_edu_score == job_edu_score - 1:
            score += 10
    
    # 技能匹配 (30分)
    if user.skills and job.skills_required:
        user_skills = set([skill.strip().lower() for skill in user.skills.split(',')])
        job_skills = set([skill.strip().lower() for skill in job.skills_required.split(',')])
        
        if job_skills:
            match_count = len(user_skills.intersection(job_skills))
            skill_score = min(30, (match_count / len(job_skills)) * 30)
            score += skill_score
    
    # 地区匹配 (15分)
    if user.target_city and job.location:
        user_cities = [city.strip() for city in user.target_city.split(',')]
        if any(city in job.location for city in user_cities):
            score += 15
    
    # 薪资匹配 (20分)
    if user.expected_salary_min and job.salary_min:
        if job.salary_min >= user.expected_salary_min:
            if user.expected_salary_max and job.salary_max:
                if job.salary_max <= user.expected_salary_max:
                    score += 20
                elif job.salary_min <= user.expected_salary_max:
                    score += 15
            else:
                score += 20
        elif user.expected_salary_max and job.salary_max:
            if job.salary_max >= user.expected_salary_min:
                score += 10
    
    # 岗位匹配 (15分)
    if user.target_position and job.title:
        target_keywords = jieba.lcut(user.target_position.lower())
        job_keywords = jieba.lcut(job.title.lower())
        
        match_count = len(set(target_keywords).intersection(set(job_keywords)))
        if match_count > 0:
            position_score = min(15, (match_count / len(target_keywords)) * 15)
            score += position_score
    
    return min(score, max_score)

@jobs.route('/')
def index():
    """招聘信息列表"""
    form = JobSearchForm()
    page = request.args.get('page', 1, type=int)
    
    # 构建查询
    query = JobInfo.query.filter_by(status='active')
    
    # 搜索条件
    keyword = request.args.get('keyword', '').strip()
    location = request.args.get('location', '').strip()
    education = request.args.get('education', '').strip()
    experience = request.args.get('experience', '').strip()
    salary_min = request.args.get('salary_min', type=int)
    salary_max = request.args.get('salary_max', type=int)
    
    if keyword:
        query = query.filter(
            or_(
                JobInfo.title.contains(keyword),
                JobInfo.company.contains(keyword),
                JobInfo.description.contains(keyword),
                JobInfo.skills_required.contains(keyword)
            )
        )
    
    if location:
        query = query.filter(JobInfo.location.contains(location))
    
    if education:
        query = query.filter(JobInfo.education_required == education)
    
    if experience:
        query = query.filter(JobInfo.experience_required.contains(experience))
    
    if salary_min:
        query = query.filter(JobInfo.salary_min >= salary_min)
    
    if salary_max:
        query = query.filter(JobInfo.salary_max <= salary_max)
    
    # 排序
    sort_by = request.args.get('sort', 'newest')
    if sort_by == 'newest':
        query = query.order_by(desc(JobInfo.created_at))
    elif sort_by == 'salary_high':
        query = query.order_by(desc(JobInfo.salary_max))
    elif sort_by == 'salary_low':
        query = query.order_by(JobInfo.salary_min)
    elif sort_by == 'views':
        query = query.order_by(desc(JobInfo.view_count))
    
    # 分页
    jobs_pagination = query.paginate(
        page=page,
        per_page=current_app.config['JOBS_PER_PAGE'],
        error_out=False
    )
    
    # 获取地区选项
    locations = db.session.query(JobInfo.location)\
        .filter(JobInfo.status == 'active', JobInfo.location.isnot(None))\
        .distinct().limit(20).all()
    location_choices = [('', '不限')] + [(loc[0], loc[0]) for loc in locations if loc[0]]
    form.location.choices = location_choices
    
    return render_template('jobs/index.html',
                         title='招聘信息',
                         form=form,
                         jobs=jobs_pagination,
                         keyword=keyword,
                         location=location,
                         education=education,
                         experience=experience,
                         salary_min=salary_min,
                         salary_max=salary_max,
                         sort_by=sort_by)


@jobs.route('/<int:id>')
def detail(id):
    """职位详情"""
    job = JobInfo.query.get_or_404(id)
    
    # 增加浏览次数
    job.view_count += 1
    db.session.commit()
    
    # 计算匹配度
    match_score = 0
    if current_user.is_authenticated:
        match_score = calculate_match_score(current_user, job)
    
    # 检查是否已申请
    has_applied = False
    if current_user.is_authenticated:
        has_applied = JobApplication.query.filter_by(
            user_id=current_user.id,
            job_id=job.id
        ).first() is not None
    
    # 相关职位
    related_jobs = JobInfo.query.filter(
        JobInfo.id != job.id,
        JobInfo.status == 'active'
    ).filter(
        or_(
            JobInfo.company == job.company,
            JobInfo.skills_required.contains(job.skills_required.split(',')[0] if job.skills_required else ''),
            JobInfo.location == job.location
        )
    ).limit(5).all()
    
    return render_template('jobs/detail.html',
                         title=job.title,
                         job=job,
                         match_score=match_score,
                         has_applied=has_applied,
                         related_jobs=related_jobs)

@jobs.route('/apply/<int:id>', methods=['POST'])
@login_required
def apply(id):
    """申请职位"""
    job = JobInfo.query.get_or_404(id)
    
    # 检查是否已申请
    existing_application = JobApplication.query.filter_by(
        user_id=current_user.id,
        job_id=job.id
    ).first()
    
    if existing_application:
        return jsonify({'success': False, 'message': '您已经申请过这个职位了'})
    
    # 创建申请记录
    application = JobApplication(
        user_id=current_user.id,
        job_id=job.id,
        status='applied'
    )
    db.session.add(application)
    db.session.commit()
    
    return jsonify({'success': True, 'message': '申请成功！'})

@jobs.route('/recommendations')
@login_required
def recommendations():
    """智能推荐"""
    page = request.args.get('page', 1, type=int)
    
    # 获取活跃职位
    all_jobs = JobInfo.query.filter_by(status='active').all()
    
    # 计算匹配度并排序
    job_scores = []
    for job in all_jobs:
        score = calculate_match_score(current_user, job)
        if score > 0:  # 只显示有匹配度的职位
            job_scores.append((job, score))
    
    # 按匹配度排序
    job_scores.sort(key=lambda x: x[1], reverse=True)
    
    # 分页处理
    per_page = current_app.config['JOBS_PER_PAGE']
    total = len(job_scores)
    start = (page - 1) * per_page
    end = start + per_page
    
    jobs_with_scores = job_scores[start:end]
    
    # 构造分页对象
    class JobsPagination:
        def __init__(self, items, page, per_page, total):
            self.items = items
            self.page = page
            self.per_page = per_page
            self.total = total
            self.pages = (total + per_page - 1) // per_page
            self.has_prev = page > 1
            self.has_next = page < self.pages
            self.prev_num = page - 1 if self.has_prev else None
            self.next_num = page + 1 if self.has_next else None
    
    pagination = JobsPagination(jobs_with_scores, page, per_page, total)
    
    return render_template('jobs/recommendations.html',
                         title='智能推荐',
                         pagination=pagination)

@jobs.route('/my-applications')
@login_required
def my_applications():
    """我的申请"""
    page = request.args.get('page', 1, type=int)
    
    applications = JobApplication.query.filter_by(user_id=current_user.id)\
        .order_by(desc(JobApplication.applied_at))\
        .paginate(
            page=page,
            per_page=current_app.config['POSTS_PER_PAGE'],
            error_out=False
        )
    
    return render_template('jobs/my_applications.html',
                         title='我的申请',
                         applications=applications)