from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, SystemLog
from forms import LoginForm, RegistrationForm, ProfileForm, ChangePasswordForm
from datetime import datetime

auth = Blueprint('auth', __name__)

def log_action(action, description=''):
    """记录用户操作日志"""
    log = SystemLog(
        user_id=current_user.id if current_user.is_authenticated else None,
        action=action,
        description=description,
        ip_address=request.remote_addr,
        user_agent=request.headers.get('User-Agent', '')
    )
    db.session.add(log)
    db.session.commit()

@auth.route('/login', methods=['GET', 'POST'])
def login():
    """用户登录"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            if user.is_active:
                login_user(user, remember=form.remember_me.data)
                user.last_login = datetime.utcnow()
                db.session.commit()
                
                # 记录登录日志
                log_action('user_login', f'用户 {user.username} 登录系统')
                
                flash('登录成功！', 'success')
                next_page = request.args.get('next')
                return redirect(next_page) if next_page else redirect(url_for('main.index'))
            else:
                flash('账户已被禁用，请联系管理员。', 'error')
        else:
            flash('用户名或密码错误。', 'error')
    
    return render_template('auth/login.html', title='登录', form=form)

@auth.route('/logout')
@login_required
def logout():
    """用户退出"""
    log_action('user_logout', f'用户 {current_user.username} 退出系统')
    logout_user()
    flash('您已成功退出。', 'info')
    return redirect(url_for('main.index'))

@auth.route('/register', methods=['GET', 'POST'])
def register():
    """用户注册"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        
        # 记录注册日志
        log = SystemLog(
            action='user_register',
            description=f'新用户注册: {user.username}',
            ip_address=request.remote_addr,
            user_agent=request.headers.get('User-Agent', '')
        )
        db.session.add(log)
        db.session.commit()
        
        flash('注册成功！请登录。', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register.html', title='注册', form=form)

@auth.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """个人信息管理"""
    form = ProfileForm()
    
    if form.validate_on_submit():
        current_user.real_name = form.real_name.data
        current_user.gender = form.gender.data
        current_user.age = form.age.data
        current_user.phone = form.phone.data
        current_user.education = form.education.data
        current_user.major = form.major.data
        current_user.skills = form.skills.data
        current_user.work_experience = form.work_experience.data
        current_user.target_city = form.target_city.data
        current_user.target_position = form.target_position.data
        current_user.expected_salary_min = form.expected_salary_min.data
        current_user.expected_salary_max = form.expected_salary_max.data
        
        db.session.commit()
        log_action('profile_update', '更新个人信息')
        flash('个人信息更新成功！', 'success')
        return redirect(url_for('auth.profile'))
    
    elif request.method == 'GET':
        # 填充表单数据
        form.real_name.data = current_user.real_name
        form.gender.data = current_user.gender
        form.age.data = current_user.age
        form.phone.data = current_user.phone
        form.education.data = current_user.education
        form.major.data = current_user.major
        form.skills.data = current_user.skills
        form.work_experience.data = current_user.work_experience
        form.target_city.data = current_user.target_city
        form.target_position.data = current_user.target_position
        form.expected_salary_min.data = current_user.expected_salary_min
        form.expected_salary_max.data = current_user.expected_salary_max
    
    return render_template('auth/profile.html', title='个人信息', form=form)

@auth.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """修改密码"""
    form = ChangePasswordForm()
    
    if form.validate_on_submit():
        if current_user.check_password(form.old_password.data):
            current_user.set_password(form.password.data)
            db.session.commit()
            log_action('password_change', '修改密码')
            flash('密码修改成功！', 'success')
            return redirect(url_for('auth.profile'))
        else:
            flash('当前密码错误。', 'error')
    
    return render_template('auth/change_password.html', title='修改密码', form=form)