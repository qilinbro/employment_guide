from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, SelectField, TextAreaField, IntegerField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError, Optional, NumberRange
from models import User

class LoginForm(FlaskForm):
    """登录表单"""
    username = StringField('用户名', validators=[DataRequired(), Length(1, 64)])
    password = PasswordField('密码', validators=[DataRequired()])
    remember_me = BooleanField('记住我')
    submit = SubmitField('登录')

class RegistrationForm(FlaskForm):
    """注册表单"""
    username = StringField('用户名', validators=[
        DataRequired(), Length(1, 64)])
    email = StringField('邮箱', validators=[DataRequired(), Length(1, 120), Email()])
    password = PasswordField('密码', validators=[
        DataRequired(), Length(6, 128)])
    password2 = PasswordField('确认密码', validators=[
        DataRequired(), EqualTo('password', message='密码不匹配')])
    submit = SubmitField('注册')
    
    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('用户名已存在')
    
    def validate_email(self, field):
        if User.query.filter_by(email=field.data).first():
            raise ValidationError('邮箱已被注册')

class ProfileForm(FlaskForm):
    """个人信息表单"""
    real_name = StringField('真실姓名', validators=[Optional(), Length(0, 50)])
    gender = SelectField('性别', choices=[('', '请选择'), ('男', '男'), ('女', '女')], validators=[Optional()])
    age = IntegerField('年龄', validators=[Optional(), NumberRange(16, 80, message='年龄应在16-80岁之间')])
    phone = StringField('手机号码', validators=[Optional(), Length(0, 20)])
    education = SelectField('学历', choices=[
        ('', '请选择'),
        ('高中', '高中'),
        ('大专', '大专'), 
        ('本科', '本科'),
        ('硕士', '硕士'),
        ('博士', '博士')
    ], validators=[Optional()])
    major = StringField('专业', validators=[Optional(), Length(0, 100)])
    skills = TextAreaField('技能特长', validators=[Optional()], 
                          render_kw={'placeholder': '请输入您的技能，用逗号分隔，如：Python, JavaScript, 数据分析'})
    work_experience = IntegerField('工作经验年限', validators=[Optional(), NumberRange(0, 50, message='工作经验应在0-50年之间')])
    
    # 求职意向
    target_city = StringField('意向城市', validators=[Optional(), Length(0, 100)],
                             render_kw={'placeholder': '如：北京, 上海, 深圳'})
    target_position = StringField('意向岗位', validators=[Optional(), Length(0, 100)],
                                 render_kw={'placeholder': '如：Python开发工程师, 数据分析师'})
    expected_salary_min = IntegerField('期望薪资下限', validators=[Optional(), NumberRange(1000, 100000)],
                                      render_kw={'placeholder': '单位：元/月'})
    expected_salary_max = IntegerField('期望薪资上限', validators=[Optional(), NumberRange(1000, 100000)],
                                      render_kw={'placeholder': '单位：元/月'})
    
    submit = SubmitField('更新个人信息')
    
    def validate_expected_salary_max(self, field):
        if field.data and self.expected_salary_min.data:
            if field.data < self.expected_salary_min.data:
                raise ValidationError('薪资上限不能小于下限')

class ChangePasswordForm(FlaskForm):
    """修改密码表单"""
    old_password = PasswordField('当前密码', validators=[DataRequired()])
    password = PasswordField('新密码', validators=[
        DataRequired(), Length(6, 128)])
    password2 = PasswordField('确认新密码', validators=[
        DataRequired(), EqualTo('password', message='密码不匹配')])
    submit = SubmitField('修改密码')

class JobSearchForm(FlaskForm):
    """职位搜索表单"""
    keyword = StringField('关键词', validators=[Optional()],
                         render_kw={'placeholder': '请输入职位名称或公司名称'})
    location = SelectField('工作地点', choices=[('', '不限')], validators=[Optional()])
    education = SelectField('学历要求', choices=[
        ('', '不限'),
        ('高中', '高中'),
        ('大专', '大专'), 
        ('本科', '本科'),
        ('硕士', '硕士'),
        ('博士', '博士')
    ], validators=[Optional()])
    experience = SelectField('工作经验', choices=[
        ('', '不限'),
        ('应届生', '应届生'),
        ('1年以下', '1年以下'),
        ('1-3年', '1-3年'),
        ('3-5年', '3-5年'),
        ('5-10年', '5-10年'),
        ('10年以上', '10年以上')
    ], validators=[Optional()])
    salary_min = IntegerField('最低薪资', validators=[Optional(), NumberRange(0, 100000)],
                             render_kw={'placeholder': '元/月'})
    salary_max = IntegerField('最高薪资', validators=[Optional(), NumberRange(0, 100000)],
                             render_kw={'placeholder': '元/月'})
    submit = SubmitField('搜索职位')

class GuideSearchForm(FlaskForm):
    """指南搜索表单"""
    keyword = StringField('关键词', validators=[Optional()],
                         render_kw={'placeholder': '请输入搜索关键词'})
    category = SelectField('分类', choices=[
        ('', '全部'),
        ('policy', '政策解读'),
        ('resume', '简历指导'),
        ('interview', '面试技巧'),
        ('career', '职业规划')
    ], validators=[Optional()])
    submit = SubmitField('搜索')