import requests
from bs4 import BeautifulSoup
import time
import random
from datetime import datetime, timedelta
import logging
from models import db, JobInfo, CrawlerRecord
from urllib.parse import urljoin, urlparse
import re

class JobCrawler:
    """招聘信息爬虫"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        # 配置日志
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # 爬虫配置
        self.delay_range = (1, 3)  # 请求间隔
        self.timeout = 10
        self.max_retries = 3
    
    def get_page(self, url, retries=0):
        """获取网页内容"""
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            response.encoding = response.apparent_encoding
            return response
        except Exception as e:
            if retries < self.max_retries:
                self.logger.warning(f"请求失败，重试 {retries + 1}/{self.max_retries}: {url}")
                time.sleep(random.uniform(*self.delay_range))
                return self.get_page(url, retries + 1)
            else:
                self.logger.error(f"请求最终失败: {url}, 错误: {e}")
                return None
    
    def parse_salary(self, salary_text):
        """解析薪资信息"""
        if not salary_text:
            return None, None, salary_text
        
        # 匹配各种薪资格式
        patterns = [
            r'(\d+)-(\d+)千',
            r'(\d+)-(\d+)万',
            r'(\d+)K-(\d+)K',
            r'(\d+)-(\d+)元',
            r'(\d+)-(\d+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, salary_text)
            if match:
                min_salary = int(match.group(1))
                max_salary = int(match.group(2))
                
                # 根据格式转换为月薪
                if '万' in salary_text:
                    min_salary *= 10000
                    max_salary *= 10000
                elif '千' in salary_text or 'K' in salary_text:
                    min_salary *= 1000
                    max_salary *= 1000
                
                return min_salary, max_salary, salary_text
        
        return None, None, salary_text
    
    def clean_text(self, text):
        """清理文本"""
        if not text:
            return ''
        return re.sub(r'\s+', ' ', text.strip())
    
    def crawl_zhaopin_com(self):
        """爬取智联招聘（示例）"""
        source_name = "智联招聘"
        base_url = "https://sou.zhaopin.com"
        
        record = CrawlerRecord(
            source_name=source_name,
            source_url=base_url
        )
        db.session.add(record)
        db.session.commit()
        
        try:
            # 搜索关键词列表
            keywords = ['Python开发', '前端开发', '数据分析', '产品经理', '运营专员']
            
            for keyword in keywords:
                self.logger.info(f"开始爬取关键词: {keyword}")
                
                # 构造搜索URL（这里是示例，实际需要根据网站结构调整）
                search_url = f"{base_url}/jobs/searchresult.ashx?jl=%E5%8C%97%E4%BA%AC&kw={keyword}&sm=0&p=1"
                
                response = self.get_page(search_url)
                if not response:
                    continue
                
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # 解析职位列表（需要根据实际网站结构调整选择器）
                job_items = soup.select('.newlist_list_content table tr')
                
                for item in job_items:
                    try:
                        # 提取职位信息（示例选择器，需要根据实际情况调整）
                        title_elem = item.select_one('.zwmc a')
                        if not title_elem:
                            continue
                        
                        title = self.clean_text(title_elem.get_text())
                        job_url = urljoin(base_url, title_elem.get('href', ''))
                        
                        company_elem = item.select_one('.gsmc a')
                        company = self.clean_text(company_elem.get_text()) if company_elem else ''
                        
                        location_elem = item.select_one('.gzdd')
                        location = self.clean_text(location_elem.get_text()) if location_elem else ''
                        
                        salary_elem = item.select_one('.zwyx')
                        salary_text = self.clean_text(salary_elem.get_text()) if salary_elem else ''
                        salary_min, salary_max, salary_desc = self.parse_salary(salary_text)
                        
                        # 检查是否已存在
                        existing_job = JobInfo.query.filter_by(
                            title=title,
                            company=company,
                            source_url=job_url
                        ).first()
                        
                        if existing_job:
                            continue
                        
                        # 创建职位记录
                        job = JobInfo(
                            title=title,
                            company=company,
                            location=location,
                            salary_min=salary_min,
                            salary_max=salary_max,
                            salary_desc=salary_desc,
                            source=source_name,
                            source_url=job_url,
                            expire_date=datetime.utcnow() + timedelta(days=30)
                        )
                        
                        # 获取详细信息
                        detail_info = self.get_job_detail(job_url)
                        if detail_info:
                            job.description = detail_info.get('description', '')
                            job.requirements = detail_info.get('requirements', '')
                            job.education_required = detail_info.get('education', '')
                            job.experience_required = detail_info.get('experience', '')
                            job.skills_required = detail_info.get('skills', '')
                        
                        db.session.add(job)
                        record.success_count += 1
                        
                    except Exception as e:
                        self.logger.error(f"解析职位信息失败: {e}")
                        record.failed_count += 1
                        continue
                
                # 随机延迟
                time.sleep(random.uniform(*self.delay_range))
            
            record.status = 'completed'
            record.completed_at = datetime.utcnow()
            record.total_crawled = record.success_count + record.failed_count
            
        except Exception as e:
            record.status = 'failed'
            record.error_message = str(e)
            record.completed_at = datetime.utcnow()
            self.logger.error(f"爬虫任务失败: {e}")
        
        finally:
            db.session.commit()
        
        return record
    
    def get_job_detail(self, job_url):
        """获取职位详细信息"""
        try:
            response = self.get_page(job_url)
            if not response:
                return None
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 解析详细信息（示例，需要根据实际网站结构调整）
            detail_info = {}
            
            # 职位描述
            desc_elem = soup.select_one('.describtion__detail-content')
            if desc_elem:
                detail_info['description'] = self.clean_text(desc_elem.get_text())
            
            # 任职要求
            req_elem = soup.select_one('.job-detail__requirements')
            if req_elem:
                detail_info['requirements'] = self.clean_text(req_elem.get_text())
            
            # 学历要求
            edu_elem = soup.select_one('.jobinfo__demand-edu')
            if edu_elem:
                detail_info['education'] = self.clean_text(edu_elem.get_text())
            
            # 经验要求
            exp_elem = soup.select_one('.jobinfo__demand-exp')
            if exp_elem:
                detail_info['experience'] = self.clean_text(exp_elem.get_text())
            
            return detail_info
            
        except Exception as e:
            self.logger.error(f"获取职位详情失败: {job_url}, 错误: {e}")
            return None
    
    def crawl_sample_data(self):
        """创建示例数据（用于测试）"""
        source_name = "示例数据源"
        
        record = CrawlerRecord(
            source_name=source_name,
            source_url="http://example.com"
        )
        db.session.add(record)
        db.session.commit()
        
        try:
            sample_jobs = [
                {
                    'title': 'Python后端开发工程师',
                    'company': '创新科技有限公司', 
                    'location': '北京市朝阳区',
                    'salary_min': 12000,
                    'salary_max': 20000,
                    'education_required': '本科',
                    'experience_required': '2-5年',
                    'skills_required': 'Python, Django, MySQL, Redis, Docker',
                    'description': '负责公司核心业务系统的后端开发，参与系统架构设计和优化。',
                    'requirements': '熟练掌握Python开发，有Web开发经验，熟悉数据库设计。',
                    'benefits': '五险一金，年终奖，带薪年假，技能培训',
                    'contact_email': 'hr@innovative-tech.com'
                },
                {
                    'title': 'React前端开发工程师',
                    'company': '互联网科技公司',
                    'location': '上海市浦东新区',
                    'salary_min': 15000,
                    'salary_max': 25000,
                    'education_required': '本科',
                    'experience_required': '3-5年',
                    'skills_required': 'React, JavaScript, TypeScript, CSS3, Webpack',
                    'description': '负责前端产品的开发和维护，提升用户体验。',
                    'requirements': '精通React框架，熟悉现代前端工程化工具，有移动端开发经验优先。',
                    'benefits': '弹性工作，股票期权，健身房，下午茶',
                    'contact_email': 'recruit@internet-tech.com'
                },
                {
                    'title': '数据分析师',
                    'company': '数据科技有限公司',
                    'location': '深圳市南山区',
                    'salary_min': 10000,
                    'salary_max': 18000,
                    'education_required': '本科',
                    'experience_required': '1-3年',
                    'skills_required': 'Python, SQL, Pandas, Matplotlib, 统计学',
                    'description': '负责业务数据分析，制作数据报告，支持业务决策。',
                    'requirements': '熟练使用Python进行数据分析，有统计学基础，会使用可视化工具。',
                    'benefits': '竞争力薪酬，学习津贴，团建活动',
                    'contact_email': 'jobs@data-tech.com'
                }
            ]
            
            for job_data in sample_jobs:
                # 检查是否已存在
                existing_job = JobInfo.query.filter_by(
                    title=job_data['title'],
                    company=job_data['company']
                ).first()
                
                if not existing_job:
                    job = JobInfo(
                        **job_data,
                        source=source_name,
                        source_url="http://example.com/job/" + str(record.id),
                        expire_date=datetime.utcnow() + timedelta(days=30),
                        is_featured=True  # 示例数据设为推荐
                    )
                    db.session.add(job)
                    record.success_count += 1
            
            record.status = 'completed'
            record.completed_at = datetime.utcnow()
            record.total_crawled = record.success_count
            
        except Exception as e:
            record.status = 'failed'
            record.error_message = str(e)
            record.completed_at = datetime.utcnow()
            
        finally:
            db.session.commit()
        
        return record
    
    def run_source(self, source_name):
        """运行指定数据源的爬虫"""
        if source_name == 'zhaopin':
            return self.crawl_zhaopin_com()
        elif source_name == 'sample':
            return self.crawl_sample_data()
        else:
            self.logger.error(f"未知的数据源: {source_name}")
            return None
    
    def run_all(self):
        """运行所有爬虫"""
        results = []
        
        # 可以添加更多数据源
        sources = ['sample']  # 暂时只运行示例数据
        
        for source in sources:
            result = self.run_source(source)
            if result:
                results.append(result)
        
        return results

if __name__ == '__main__':
    # 测试爬虫
    crawler = JobCrawler()
    results = crawler.run_all()
    print(f"爬虫完成，共处理 {len(results)} 个数据源")