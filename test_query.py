#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sqlite3
from app import create_app
from models import db, JobInfo

def test_direct_sql():
    """测试直接SQL查询"""
    print("=== 测试直接SQL查询 ===")
    conn = sqlite3.connect('employment_guide.db')
    cursor = conn.cursor()
    
    # 检查总数
    cursor.execute('SELECT COUNT(*) FROM job_info WHERE status = ?', ('active',))
    count = cursor.fetchone()[0]
    print(f'活跃职位总数: {count}')
    
    # 测试原始查询 
    cursor.execute('SELECT title, company FROM job_info WHERE status = ? ORDER BY created_at DESC LIMIT ? OFFSET ?', 
                   ('active', 6, 0))
    results = cursor.fetchall()
    print(f'查询结果数量: {len(results)}')
    
    for i, (title, company) in enumerate(results):
        print(f'{i+1}. {title} - {company}')
    
    conn.close()

def test_sqlalchemy_query():
    """测试SQLAlchemy查询"""
    print("\n=== 测试SQLAlchemy查询 ===")
    app = create_app()
    
    with app.app_context():
        # 测试原始的查询逻辑
        latest_jobs = JobInfo.query.filter_by(status='active')\
            .order_by(JobInfo.created_at.desc())\
            .limit(6).all()
        
        print(f'SQLAlchemy查询结果数量: {len(latest_jobs)}')
        
        for i, job in enumerate(latest_jobs):
            print(f'{i+1}. {job.title} - {job.company}')

if __name__ == '__main__':
    test_direct_sql()
    test_sqlalchemy_query()