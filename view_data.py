#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
数据查看工具
用于查看和监控Flask应用中的数据
"""

import sqlite3
import json
from datetime import datetime
from app import create_app
from models import db, JobInfo, User, GuideArticle

def view_database_data():
    """查看数据库中的数据"""
    print("=" * 50)
    print("数据库数据查看")
    print("=" * 50)
    
    conn = sqlite3.connect('employment_guide.db')
    cursor = conn.cursor()
    
    # 查看用户数据
    print("\n[用户统计]:")
    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]
    print(f"总用户数: {user_count}")
    
    if user_count > 0:
        cursor.execute("SELECT username, email, real_name, created_at FROM users LIMIT 5")
        users = cursor.fetchall()
        print("\n最新用户:")
        for user in users:
            print(f"  - {user[0]} ({user[2]}) - {user[1]} - {user[3]}")
    
    # 查看职位数据
    print("\n[职位统计]:")
    cursor.execute("SELECT COUNT(*) FROM job_info WHERE status='active'")
    job_count = cursor.fetchone()[0]
    print(f"活跃职位数: {job_count}")
    
    if job_count > 0:
        cursor.execute("SELECT title, company, location, created_at FROM job_info WHERE status='active' ORDER BY created_at DESC LIMIT 5")
        jobs = cursor.fetchall()
        print("\n最新职位:")
        for job in jobs:
            print(f"  - {job[0]} @ {job[1]} ({job[2]}) - {job[3]}")
    
    # 查看指南文章
    print("\n📚 指南文章统计:")
    cursor.execute("SELECT COUNT(*) FROM guide_articles WHERE is_published=1")
    guide_count = cursor.fetchone()[0]
    print(f"已发布文章数: {guide_count}")
    
    if guide_count > 0:
        cursor.execute("SELECT title, category, created_at FROM guide_articles WHERE is_published=1 ORDER BY created_at DESC LIMIT 3")
        guides = cursor.fetchall()
        print("\n最新文章:")
        for guide in guides:
            print(f"  - {guide[0]} ({guide[1]}) - {guide[2]}")
    
    conn.close()

def view_flask_data():
    """使用Flask应用上下文查看数据"""
    print("\n" + "=" * 50)
    print("Flask应用数据查看")
    print("=" * 50)
    
    app = create_app()
    with app.app_context():
        # 统计数据
        stats = {
            'total_jobs': JobInfo.query.filter_by(status='active').count(),
            'total_users': User.query.filter_by(is_active=True).count(),
            'total_guides': GuideArticle.query.filter_by(is_published=True).count(),
        }
        
        print(f"\n📈 实时统计:")
        print(f"活跃职位: {stats['total_jobs']}")
        print(f"活跃用户: {stats['total_users']}")
        print(f"发布指南: {stats['total_guides']}")
        
        # 最新职位
        latest_jobs = JobInfo.query.filter_by(status='active')\
            .order_by(JobInfo.created_at.desc())\
            .limit(3).all()
        
        if latest_jobs:
            print(f"\n🔥 最新职位推荐:")
            for job in latest_jobs:
                print(f"  - {job.title} @ {job.company}")
                print(f"    📍 {job.location} | 💰 {job.salary_min}-{job.salary_max}")
                print(f"    🕒 {job.created_at.strftime('%Y-%m-%d %H:%M')}")

def monitor_requests(enable_logging=False):
    """监控Flask请求的工具函数"""
    print("\n" + "=" * 50)
    print("请求监控指南")
    print("=" * 50)
    
    print("""
🔍 如何查看前端输入数据:

1. 浏览器开发者工具:
   - 按F12打开开发者工具
   - Network标签: 查看HTTP请求/响应
   - Console标签: 查看JavaScript日志
   - Elements标签: 检查表单元素值

2. Flask服务器日志:
   - 在终端中查看print输出
   - 检查应用日志文件
   - 使用current_app.logger记录

3. 数据库查看:
   - 使用此脚本查看数据
   - SQLite命令行工具
   - 数据库管理GUI工具

4. 实时监控:
   - 启动Flask应用 (python app.py)
   - 填写联系表单
   - 查看终端输出的调试信息
    """)

def create_test_data():
    """创建测试数据用于演示"""
    print("\n" + "=" * 50)
    print("创建测试数据")
    print("=" * 50)
    
    app = create_app()
    with app.app_context():
        # 检查是否已有测试用户
        test_user = User.query.filter_by(username='testuser').first()
        if not test_user:
            test_user = User(
                username='testuser',
                email='test@example.com',
                real_name='测试用户',
                gender='男',
                age=25,
                phone='13800138000',
                education='本科',
                major='计算机科学',
                skills='Python, JavaScript, HTML, CSS',
                target_city='北京',
                target_position='Web开发工程师',
                expected_salary_min=8000,
                expected_salary_max=15000
            )
            test_user.set_password('test123')
            db.session.add(test_user)
            db.session.commit()
            print("✅ 创建测试用户: testuser (密码: test123)")
        else:
            print("ℹ️ 测试用户已存在")

if __name__ == '__main__':
    print("就业指南系统 - 数据查看工具")
    print(f"运行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # 基本数据查看
        view_database_data()
        
        # Flask应用数据查看
        view_flask_data()
        
        # 监控指南
        monitor_requests()
        
        # 创建测试数据
        create_test_data()
        
        print("\n" + "=" * 50)
        print("🚀 启动应用进行测试:")
        print("  conda activate eg")
        print("  python app.py")
        print("  浏览器访问: http://127.0.0.1:5000")
        print("=" * 50)
        
    except Exception as e:
        print(f"❌ 出现错误: {e}")
        import traceback
        traceback.print_exc()