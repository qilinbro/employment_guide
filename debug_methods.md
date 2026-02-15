# 前端数据查看方法

## 1. 浏览器开发者工具
启动Flask应用后，在浏览器中按F12打开开发者工具：

### Network标签页
- 查看HTTP请求和响应
- 查看表单提交的数据
- 监控API调用

### Console标签页  
- 查看JavaScript日志输出
- 执行JavaScript命令查看变量值
- 查看错误信息

### Elements标签页
- 查看DOM结构
- 检查表单元素的值
- 修改页面元素进行调试

## 2. Flask后端调试
在视图函数中添加调试代码：

```python
# 在views/main.py中添加
@main.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        # 打印所有表单数据
        print("=== 表单数据 ===")
        print(f"姓名: {request.form.get('name')}")
        print(f"邮箱: {request.form.get('email')}")
        print(f"消息: {request.form.get('message')}")
        print("=== 原始数据 ===")
        print(request.form)
        
        # 记录到日志
        current_app.logger.info(f"联系表单提交: {request.form.to_dict()}")
    
    return render_template('main/contact.html', title='联系我们')
```

## 3. 数据库查看方法

### 直接查询数据库
```bash
# SQLite命令行
sqlite3 employment_guide.db

# 查看表结构
.schema table_name

# 查看数据
SELECT * FROM table_name LIMIT 10;
```

### Python脚本查看
```python
# 创建数据查看脚本
import sqlite3

def view_data():
    conn = sqlite3.connect('employment_guide.db')
    cursor = conn.cursor()
    
    # 查看用户数据
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    print("用户数据:", users)
    
    # 查看职位数据  
    cursor.execute("SELECT title, company FROM job_info LIMIT 5")
    jobs = cursor.fetchall()
    print("职位数据:", jobs)
    
    conn.close()

if __name__ == '__main__':
    view_data()
```

## 4. 日志文件监控
```python
# 在app.py中配置日志
import logging
from logging.handlers import RotatingFileHandler

if not app.debug:
    if not os.path.exists('logs'):
        os.mkdir('logs')
    file_handler = RotatingFileHandler('logs/employment.log', maxBytes=10240, backupCount=10)
    file_handler.setFormatter(logging.Formatter('%(asctime)s %(levelname)s: %(message)s'))
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
```

## 5. Flask-SQLAlchemy调试
```python
# 在config.py中启用SQL日志
SQLALCHEMY_ECHO = True  # 在开发环境中启用

# 查看生成的SQL
from sqlalchemy import event
from sqlalchemy.engine import Engine

@event.listens_for(Engine, "before_cursor_execute")
def receive_before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    print("SQL:", statement)
    print("参数:", parameters)
```

## 快速启动调试

1. **启动Flask应用**:
   ```bash
   conda activate eg
   python app.py
   ```

2. **访问页面**: http://127.0.0.1:5000

3. **打开浏览器开发者工具**: 按F12键

4. **查看数据**: 
   - 填写表单 → Network标签查看提交
   - Console查看JS输出
   - Elements查看DOM值