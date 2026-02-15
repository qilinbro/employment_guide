from flask import Blueprint, render_template, request, current_app
from models import db, GuideArticle
from forms import GuideSearchForm
from sqlalchemy import desc, or_

guides = Blueprint('guides', __name__)

@guides.route('/')
def index():
    """就业指南列表"""
    form = GuideSearchForm()
    page = request.args.get('page', 1, type=int)
    
    # 构建查询
    query = GuideArticle.query.filter_by(is_published=True)
    
    # 搜索条件
    keyword = request.args.get('keyword', '').strip()
    category = request.args.get('category', '').strip()
    
    if keyword:
        query = query.filter(
            or_(
                GuideArticle.title.contains(keyword),
                GuideArticle.content.contains(keyword),
                GuideArticle.tags.contains(keyword)
            )
        )
    
    if category:
        query = query.filter(GuideArticle.category == category)
    
    # 排序
    sort_by = request.args.get('sort', 'newest')
    if sort_by == 'newest':
        query = query.order_by(desc(GuideArticle.created_at))
    elif sort_by == 'views':
        query = query.order_by(desc(GuideArticle.view_count))
    elif sort_by == 'featured':
        query = query.order_by(desc(GuideArticle.is_featured), desc(GuideArticle.created_at))
    
    # 分页
    articles = query.paginate(
        page=page,
        per_page=current_app.config['POSTS_PER_PAGE'],
        error_out=False
    )
    
    # 获取推荐文章
    featured_articles = GuideArticle.query.filter_by(
        is_published=True,
        is_featured=True
    ).order_by(desc(GuideArticle.created_at)).limit(5).all()
    
    # 获取热门文章
    popular_articles = GuideArticle.query.filter_by(is_published=True)\
        .order_by(desc(GuideArticle.view_count))\
        .limit(5).all()
    
    # 分类统计
    category_stats = db.session.query(
        GuideArticle.category,
        db.func.count(GuideArticle.id).label('count')
    ).filter_by(is_published=True).group_by(GuideArticle.category).all()
    
    return render_template('guides/index.html',
                         title='就业指南',
                         form=form,
                         articles=articles,
                         featured_articles=featured_articles,
                         popular_articles=popular_articles,
                         category_stats=category_stats,
                         keyword=keyword,
                         category=category,
                         sort_by=sort_by)

@guides.route('/<int:id>')
def detail(id):
    """指南详情"""
    article = GuideArticle.query.get_or_404(id)
    
    if not article.is_published:
        abort(404)
    
    # 增加浏览次数
    article.view_count += 1
    db.session.commit()
    
    # 相关文章
    related_articles = GuideArticle.query.filter(
        GuideArticle.id != article.id,
        GuideArticle.is_published == True,
        GuideArticle.category == article.category
    ).order_by(desc(GuideArticle.created_at)).limit(5).all()
    
    # 如果同类文章不足，获取其他热门文章
    if len(related_articles) < 5:
        additional_articles = GuideArticle.query.filter(
            GuideArticle.id != article.id,
            GuideArticle.is_published == True,
            GuideArticle.category != article.category
        ).order_by(desc(GuideArticle.view_count))\
        .limit(5 - len(related_articles)).all()
        related_articles.extend(additional_articles)
    
    return render_template('guides/detail.html',
                         title=article.title,
                         article=article,
                         related_articles=related_articles)

@guides.route('/category/<string:category_name>')
def category(category_name):
    """分类页面"""
    page = request.args.get('page', 1, type=int)
    
    # 分类名称映射
    category_names = {
        'policy': '政策解读',
        'resume': '简历指导',
        'interview': '面试技巧',
        'career': '职业规划'
    }
    
    if category_name not in category_names:
        abort(404)
    
    articles = GuideArticle.query.filter_by(
        category=category_name,
        is_published=True
    ).order_by(desc(GuideArticle.created_at)).paginate(
        page=page,
        per_page=current_app.config['POSTS_PER_PAGE'],
        error_out=False
    )
    
    return render_template('guides/category.html',
                         title=category_names[category_name],
                         category_name=category_name,
                         category_display=category_names[category_name],
                         articles=articles)

@guides.route('/tags/<string:tag>')
def tag(tag):
    """标签页面"""
    page = request.args.get('page', 1, type=int)
    
    articles = GuideArticle.query.filter(
        GuideArticle.tags.contains(tag),
        GuideArticle.is_published == True
    ).order_by(desc(GuideArticle.created_at)).paginate(
        page=page,
        per_page=current_app.config['POSTS_PER_PAGE'],
        error_out=False
    )
    
    return render_template('guides/tag.html',
                         title=f'标签: {tag}',
                         tag=tag,
                         articles=articles)