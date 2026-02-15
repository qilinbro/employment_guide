import re
import jieba
from datetime import datetime, timedelta
from flask import current_app
import hashlib
import random
import string

def extract_keywords(text, max_keywords=10):
    """从文本中提取关键词"""
    if not text:
        return []
    
    # 使用jieba分词
    words = jieba.lcut(text)
    
    # 过滤停用词和短词
    stop_words = {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这'}
    
    keywords = []
    for word in words:
        word = word.strip()
        if len(word) >= 2 and word not in stop_words and not word.isdigit():
            keywords.append(word)
    
    # 去重并限制数量
    unique_keywords = list(dict.fromkeys(keywords))
    return unique_keywords[:max_keywords]

def calculate_text_similarity(text1, text2):
    """计算两段文本的相似度"""
    if not text1 or not text2:
        return 0.0
    
    keywords1 = set(extract_keywords(text1))
    keywords2 = set(extract_keywords(text2))
    
    if not keywords1 or not keywords2:
        return 0.0
    
    # 计算Jaccard相似度
    intersection = len(keywords1.intersection(keywords2))
    union = len(keywords1.union(keywords2))
    
    return intersection / union if union > 0 else 0.0

def format_salary(min_salary, max_salary):
    """格式化薪资显示"""
    if not min_salary and not max_salary:
        return '面议'
    
    def format_number(num):
        if num >= 10000:
            return f"{num // 1000}K"
        else:
            return str(num)
    
    if min_salary and max_salary:
        return f"{format_number(min_salary)}-{format_number(max_salary)}"
    elif min_salary:
        return f"{format_number(min_salary)}起"
    else:
        return f"不超过{format_number(max_salary)}"

def time_ago(dt):
    """计算时间差，返回友好的时间描述"""
    if not dt:
        return ''
    
    now = datetime.utcnow()
    diff = now - dt
    
    if diff.days > 30:
        return f"{diff.days // 30}个月前"
    elif diff.days > 7:
        return f"{diff.days // 7}周前"
    elif diff.days > 0:
        return f"{diff.days}天前"
    elif diff.seconds > 3600:
        return f"{diff.seconds // 3600}小时前"
    elif diff.seconds > 60:
        return f"{diff.seconds // 60}分钟前"
    else:
        return "刚刚"

def truncate_text(text, length=100, suffix='...'):
    """截断文本"""
    if not text:
        return ''
    
    if len(text) <= length:
        return text
    
    return text[:length] + suffix

def clean_email(email):
    """清理和验证邮箱地址"""
    if not email:
        return None
    
    email = email.strip().lower()
    
    # 简单的邮箱格式验证
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if re.match(email_pattern, email):
        return email
    
    return None

def clean_phone(phone):
    """清理和验证手机号码"""
    if not phone:
        return None
    
    # 移除所有非数字字符
    phone = re.sub(r'\D', '', phone)
    
    # 中国手机号验证（简化版）
    if len(phone) == 11 and phone.startswith('1'):
        return phone
    
    return None

def generate_random_string(length=16):
    """生成随机字符串"""
    letters = string.ascii_lowercase + string.digits
    return ''.join(random.choice(letters) for _ in range(length))

def hash_password(password, salt=None):
    """密码哈希"""
    if not salt:
        salt = generate_random_string(16)
    
    hashed = hashlib.pbkdf2_hmac('sha256', 
                                password.encode('utf-8'), 
                                salt.encode('utf-8'), 
                                100000)
    return salt + hashed.hex()

def verify_password(password, hashed):
    """验证密码"""
    if len(hashed) < 16:
        return False
    
    salt = hashed[:16]
    stored_hash = hashed[16:]
    
    computed_hash = hashlib.pbkdf2_hmac('sha256',
                                       password.encode('utf-8'),
                                       salt.encode('utf-8'),
                                       100000)
    
    return computed_hash.hex() == stored_hash

def parse_work_experience(experience_text):
    """解析工作经验文本"""
    if not experience_text:
        return 0
    
    # 匹配各种经验格式
    patterns = [
        r'(\d+)-(\d+)年',
        r'(\d+)年以上',
        r'(\d+)年',
        r'应届生'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, experience_text)
        if match:
            if '应届生' in experience_text:
                return 0
            elif '以上' in experience_text:
                return int(match.group(1))
            elif '-' in experience_text:
                # 取中位数
                min_exp = int(match.group(1))
                max_exp = int(match.group(2))
                return (min_exp + max_exp) // 2
            else:
                return int(match.group(1))
    
    return 0

def normalize_education(education):
    """标准化学历"""
    if not education:
        return None
    
    education = education.strip()
    
    # 学历映射
    education_map = {
        '高中': '高中',
        '中专': '高中',
        '技校': '高中',
        '大专': '大专',
        '专科': '大专',
        '本科': '本科',
        '学士': '本科',
        '硕士': '硕士',
        '研究生': '硕士',
        '博士': '博士',
        'PhD': '博士'
    }
    
    for key, value in education_map.items():
        if key in education:
            return value
    
    return education

def calculate_match_percentage(score):
    """将匹配分数转换为百分比"""
    return min(100, max(0, int(score)))

def format_file_size(size_bytes):
    """格式化文件大小"""
    if size_bytes == 0:
        return "0B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f}{size_names[i]}"

def validate_url(url):
    """验证URL格式"""
    if not url:
        return False
    
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    
    return url_pattern.match(url) is not None

def safe_int(value, default=0):
    """安全转换为整数"""
    try:
        return int(value) if value is not None else default
    except (ValueError, TypeError):
        return default

def safe_float(value, default=0.0):
    """安全转换为浮点数"""
    try:
        return float(value) if value is not None else default
    except (ValueError, TypeError):
        return default

def get_client_ip(request):
    """获取客户端IP地址"""
    if request.environ.get('HTTP_X_FORWARDED_FOR'):
        return request.environ['HTTP_X_FORWARDED_FOR'].split(',')[0].strip()
    elif request.environ.get('HTTP_X_REAL_IP'):
        return request.environ['HTTP_X_REAL_IP']
    else:
        return request.environ.get('REMOTE_ADDR', '127.0.0.1')

def paginate_query(query, page, per_page):
    """分页查询辅助函数"""
    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    
    class Pagination:
        def __init__(self, page, per_page, total, items):
            self.page = page
            self.per_page = per_page
            self.total = total
            self.items = items
            self.pages = (total + per_page - 1) // per_page
            self.has_prev = page > 1
            self.has_next = page < self.pages
            self.prev_num = page - 1 if self.has_prev else None
            self.next_num = page + 1 if self.has_next else None
    
    return Pagination(page, per_page, total, items)

# Jinja2 模板函数
def register_template_functions(app):
    """注册模板函数"""
    
    @app.template_filter('time_ago')
    def template_time_ago(dt):
        return time_ago(dt)
    
    @app.template_filter('format_salary')
    def template_format_salary(min_salary, max_salary=None):
        if isinstance(min_salary, tuple):
            min_salary, max_salary = min_salary
        return format_salary(min_salary, max_salary)
    
    @app.template_filter('truncate_text')
    def template_truncate(text, length=100):
        return truncate_text(text, length)
    
    @app.template_filter('match_percentage')
    def template_match_percentage(score):
        return calculate_match_percentage(score)
    
    @app.template_global()
    def get_current_year():
        return datetime.now().year