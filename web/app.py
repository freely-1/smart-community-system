from flask import Flask, render_template, request, jsonify, session, redirect
import sys
import os
import json

# 导入项目核心模块（复用原有数据库逻辑）
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.resident_management.db_crud import get_all_residents
from src.core.activity_management.activity_crud import get_activities_by_status, get_signup_count_by_activity
from src.core.auth_management.auth_crud import validate_login
from src.core.utils.data_backup import DataBackup

# 初始化 Flask 应用
app = Flask(__name__)
app.secret_key = "smart_community_2024"  # 用于 session 加密（生产环境需修改为复杂密钥）
app.config["TEMPLATES_AUTO_RELOAD"] = True  # 模板自动重载，便于开发

# 添加session配置（重要！）
app.config['SESSION_TYPE'] = 'filesystem'
app.config['PERMANENT_SESSION_LIFETIME'] = 1800  # 30分钟

# --- 路由定义 ---
@app.route("/")
def index():
    """首页：未登录跳转登录页，已登录显示主界面（单页面应用）"""
    print(f"=== index() 被调用 ===")
    print(f"session 内容: {dict(session)}")
    print(f"username in session: {'username' in session}")
    print(f"session username: {session.get('username')}")
    print(f"session role: {session.get('role')}")
    
    if "username" not in session:
        print("未登录，跳转到登录页")
        return render_template("login.html")
    
    print(f"已登录，用户: {session['username']}, 角色: {session['role']}")
    return render_template("index.html", username=session["username"], role=session["role"])

@app.route("/login", methods=["POST"])
def login():
    """登录接口：验证账号密码，创建 session"""
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    
    print(f"=== login() 被调用 ===")
    print(f"收到的用户名: {username}")
    print(f"收到的密码: {password}")

    # 调用原有登录校验逻辑
    user_auth = validate_login(username, password)
    print(f"登录校验结果: {user_auth}")
    
    if not user_auth:
        return jsonify({"code": 1, "msg": "用户名或密码错误"})

    # 存储用户信息到 session
    session["username"] = username
    session["role"] = user_auth.role.value
    
    print(f"session 设置完成:")
    print(f"  username: {session['username']}")
    print(f"  role: {session['role']}")
    
    return jsonify({"code": 0, "msg": "登录成功", "role": user_auth.role.value})

@app.route("/logout")
def logout():
    """退出登录：清除 session，重定向到首页"""
    session.clear()
    return redirect("/")

# --- API 接口 ---

@app.route("/api/residents")
def get_residents():
    """API：获取居民列表（仅管理员可访问）"""
    print(f"=== get_residents() 被调用 ===")
    print(f"当前 session role: {session.get('role')}")
    
    if session.get("role") != "admin":
        return jsonify({"code": 1, "msg": "无权限访问"})

    result = get_all_residents()
    residents = result.get('residents', [])
    
    # 简化处理：直接获取三个属性
    data = []
    for resident in residents:
        # 使用 getattr 安全获取属性
        id_card = getattr(resident, 'id_card', '')
        name = getattr(resident, 'name', '')
        address = getattr(resident, 'address', '')
        
        data.append({
            "id_card": id_card,
            "name": name,
            "address": address
        })
    
    print(f"返回居民数据条数: {len(data)}")
    if data:
        print(f"第一条数据: {data[0]}")
    
    return jsonify({"code": 0, "data": data})

@app.route("/api/activities")
def get_activities():
    """API: 获取活动列表（所有登录用户可访问）"""
    if "username" not in session:
        return jsonify({"code": 1, "msg": "请先登录"})

    # 调用原有活动查询逻辑（获取所有状态活动）
    from src.core.activity_management.activity_models import Activity
    
    all_activities = []
    try:
        # 尝试获取不同状态的活动
        for status in [0, 1, 2]:  # 未开始、报名中、已结束
            activities = get_activities_by_status(status)
            if activities:
                all_activities.extend(activities)
    except:
        # 如果 LEGAL_STATUSES 不存在，直接查询所有状态
        all_activities = get_activities_by_status(None) or []

    # 格式化数据（含报名人数）
    data = []
    for act in all_activities:
        try:
            # 获取报名人数
            current_people = 0
            if hasattr(act, 'activity_no'):
                current_people = get_signup_count_by_activity(act.activity_no)
            elif isinstance(act, dict) and 'activity_no' in act:
                current_people = get_signup_count_by_activity(act['activity_no'])
            
            # 添加活动数据
            if hasattr(act, 'activity_no'):
                data.append({
                    "activity_no": act.activity_no,
                    "name": act.name,
                    "activity_date": act.activity_date.strftime("%Y-%m-%d") if hasattr(act.activity_date, 'strftime') else str(act.activity_date),
                    "location": act.location,
                    "max_people": act.max_people,
                    "current_people": current_people,
                    "status_text": getattr(act, 'status_text', '未知')
                })
            elif isinstance(act, dict):
                data.append({
                    "activity_no": act.get("activity_no", ""),
                    "name": act.get("name", ""),
                    "activity_date": act.get("activity_date", ""),
                    "location": act.get("location", ""),
                    "max_people": act.get("max_people", 0),
                    "current_people": current_people,
                    "status_text": act.get("status_text", "未知")
                })
        except Exception as e:
            print(f"处理活动数据时出错: {e}")
            continue
    
    return jsonify({"code": 0, "data": data})

@app.route("/api/backup", methods=["POST"])
def backup_data():
    """API: 执行数据备份（仅管理员可访问）"""
    if session.get("role") != "admin":
        return jsonify({"code": 1, "msg": "无权限访问"})

    # 调用原有备份逻辑
    backup_tool = DataBackup()
    try:
        backup_path = backup_tool.backup()
        return jsonify({"code": 0, "msg": f"备份成功，路径：{backup_path}"})
    except Exception as e:
        return jsonify({"code": 1, "msg": f"备份失败：{str(e)}"})

# 可选：添加统计数据的API接口（为首页提供统计数据）
@app.route("/api/stats")
def get_statistics():
    """API: 获取系统统计数据"""
    if "username" not in session:
        return jsonify({"code": 1, "msg": "请先登录"})
    
    try:
        # 导入模块
        from src.core.resident_management.db_crud import get_all_residents
        from src.core.activity_management.activity_crud import get_activities_by_status
        from src.core.announcement_management.announcement_crud import get_all_announcements
        
        # 居民数量
        result = get_all_residents()
        resident_count = len(result.get('residents', []))
        
        # 活动数量
        all_activities = []
        for status in [0, 1, 2]:
            activities = get_activities_by_status(status)
            if activities:
                all_activities.extend(activities)
        activity_count = len(all_activities)
        
        # 待处理报修数量（状态为0：待受理）
        try:
            from src.core.repair_management.repair_crud import get_repairs_by_status
            # 注意：get_repairs_by_status接受文本状态，不是数字
            pending_repairs = get_repairs_by_status("待受理")
            pending_repair_count = len(pending_repairs) if pending_repairs else 0
        except Exception as e:
            print(f"获取报修数量失败: {e}")
            pending_repair_count = 0
        
        # 公告数量
        try:
            announcements = get_all_announcements()
            announcement_count = len(announcements) if announcements else 0
        except Exception as e:
            print(f"获取公告数量失败: {e}")
            announcement_count = 0
        
        return jsonify({
            "code": 0,
            "data": {
                "resident_count": resident_count,
                "pending_repairs": pending_repair_count,
                "announcement_count": announcement_count,
                "activity_count": activity_count
            }
        })
    except Exception as e:
        print(f"获取统计数据失败: {e}")
        return jsonify({
            "code": 1,
            "msg": f"获取统计数据失败：{str(e)}",
            "data": {
                "resident_count": 0,
                "pending_repairs": 0,
                "announcement_count": 0,
                "activity_count": 0
            }
        })
    
@app.route("/debug/data")
def debug_data():
    """调试页面：查看原始数据"""
    result = get_all_residents()
    residents = result.get('residents', [])
    
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>居民数据调试</title>
        <style>
            table { border-collapse: collapse; width: 100%; }
            th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
            th { background-color: #f2f2f2; }
            pre { background: #f5f5f5; padding: 10px; }
        </style>
    </head>
    <body>
        <h1>居民数据调试</h1>
        <p>居民总数: """ + str(len(residents)) + """</p>
    """
    
    if residents:
        # 显示第一个居民的详细信息
        first_resident = residents[0]
        html += "<h2>第一个居民详情</h2>"
        
        if hasattr(first_resident, '__dict__'):
            html += "<pre>" + str(first_resident.__dict__) + "</pre>"
            html += "<h3>属性列表:</h3><ul>"
            for key in first_resident.__dict__.keys():
                html += f"<li>{key}: {first_resident.__dict__[key]}</li>"
            html += "</ul>"
        elif isinstance(first_resident, dict):
            html += "<pre>" + str(first_resident) + "</pre>"
        else:
            html += f"<p>类型: {type(first_resident)}</p>"
            html += f"<p>值: {first_resident}</p>"
    
    html += """
        <h2>API 返回数据预览</h2>
        <button onclick="fetchData()">获取API数据</button>
        <pre id="apiData"></pre>
        
        <script>
            function fetchData() {
                fetch('/api/residents')
                    .then(res => res.json())
                    .then(data => {
                        document.getElementById('apiData').textContent = JSON.stringify(data, null, 2);
                    });
            }
        </script>
    </body>
    </html>
    """
    
    return html

@app.route("/api/activity/signup", methods=["POST"])
def signup_activity():
    """API: 报名活动 - 用户名就是身份证号"""
    if "username" not in session:
        return jsonify({"code": 1, "msg": "请先登录"})
    
    data = request.get_json()
    activity_no = data.get("activity_no")
    
    if not activity_no:
        return jsonify({"code": 1, "msg": "缺少活动编号"})
    
    try:
        from src.core.activity_management.activity_crud import (
            add_signup, 
            get_activity_by_no,
            get_signup_by_id_activity,
            get_signup_count_by_activity
        )
        from src.core.activity_management.activity_models import ActivitySignup
        from src.core.resident_management.db_crud import get_resident_by_id_card
        from datetime import datetime
        
        # 用户名就是身份证号
        id_card = session["username"]
        print(f"正在为居民 {id_card} 报名活动 {activity_no}")
        
        # 验证身份证号格式
        if not id_card or len(id_card) < 15:
            return jsonify({
                "code": 1, 
                "msg": "身份证号格式不正确"
            })
        
        # 检查居民是否存在
        resident = get_resident_by_id_card(id_card)
        if not resident:
            print(f"居民不存在: {id_card}")
            return jsonify({
                "code": 1, 
                "msg": "居民信息不存在，请确认身份证号"
            })
        
        # 获取居民姓名（用于调试）
        resident_name = getattr(resident, 'name', '未知')
        print(f"居民姓名: {resident_name}")
        
        # 检查活动是否存在且可报名
        activity = get_activity_by_no(activity_no)
        if not activity:
            print(f"活动不存在: {activity_no}")
            return jsonify({"code": 1, "msg": "活动不存在"})
        
        # 检查活动状态
        activity_status = getattr(activity, 'status', None)
        if activity_status is None:
            # 尝试从字典中获取
            if isinstance(activity, dict):
                activity_status = activity.get('status')
        
        print(f"活动状态: {activity_status}")
        if activity_status != 1:  # 1 表示"报名中"
            status_text = getattr(activity, 'status_text', 
                                 "未知" if activity_status is None else 
                                 "未开始" if activity_status == 0 else 
                                 "已结束" if activity_status == 2 else "未知")
            return jsonify({
                "code": 1, 
                "msg": f"活动当前状态为「{status_text}」，不可报名"
            })
        
        # 检查是否已报名
        existing_signup = get_signup_by_id_activity(id_card, activity_no)
        if existing_signup:
            return jsonify({"code": 1, "msg": "您已经报名过此活动"})
        
        # 检查人数是否已满
        current_count = get_signup_count_by_activity(activity_no)
        max_people = getattr(activity, 'max_people', 0)
        if current_count >= max_people:
            return jsonify({
                "code": 1, 
                "msg": f"活动人数已满（{current_count}/{max_people}）"
            })
        
        print(f"当前报名人数: {current_count}/{max_people}")
        
        # 创建报名记录
        signup = ActivitySignup(
            id_card=id_card,
            activity_no=activity_no,
            signup_time=datetime.now()
        )
        
        # 添加报名记录
        success = add_signup(signup)
        if success:
            print(f"报名成功: 居民 {resident_name}({id_card[-4:]}****) 报名活动 {activity_no}")
            return jsonify({
                "code": 0, 
                "msg": f"报名成功！已为 {resident_name} 报名活动"
            })
        else:
            return jsonify({"code": 1, "msg": "报名失败"})
            
    except Exception as e:
        print(f"报名活动出错: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"code": 1, "msg": f"报名出错：{str(e)}"})
    

@app.route("/api/announcements")
def get_announcements():
    """API: 获取公告列表（根据用户角色和推送范围）"""
    if "username" not in session:
        return jsonify({"code": 1, "msg": "请先登录"})
    
    try:
        from src.core.announcement_management.announcement_crud import (
            get_announcements_by_scope,
            get_all_announcements
        )
        
        role = session.get("role")
        id_card = session.get("username")  # 用户名就是身份证号
        
        if role == "admin":
            # 管理员查看所有公告
            all_announcements = get_all_announcements()
            data = []
            for ann in all_announcements:
                data.append({
                    "ann_no": ann.ann_no,
                    "title": ann.title,
                    "content": ann.content,
                    "push_scope": ann.push_scope,
                    "push_scope_text": "全体推送" if ann.push_scope == 0 else "定向推送",
                    "related_ids": ann.related_ids if ann.push_scope == 1 else [],
                    "publish_time": ann.publish_time.strftime("%Y-%m-%d %H:%M:%S")
                })
            return jsonify({"code": 0, "data": data})
        else:
            # 普通居民：获取全体推送 + 定向给自己的公告
            public_anns = get_announcements_by_scope(0)
            private_anns = get_announcements_by_scope(1, id_card)
            
            # 合并并去重
            all_anns = []
            seen_nos = set()
            
            for ann in public_anns + private_anns:
                if ann.ann_no not in seen_nos:
                    seen_nos.add(ann.ann_no)
                    all_anns.append({
                        "ann_no": ann.ann_no,
                        "title": ann.title,
                        "content": ann.content,
                        "push_scope": ann.push_scope,
                        "push_scope_text": "全体公告" if ann.push_scope == 0 else "专属公告",
                        "publish_time": ann.publish_time.strftime("%Y-%m-%d %H:%M:%S")
                    })
            
            # 按发布时间倒序排序
            all_anns.sort(key=lambda x: x["publish_time"], reverse=True)
            
            return jsonify({"code": 0, "data": all_anns})
            
    except Exception as e:
        print(f"获取公告列表失败: {e}")
        return jsonify({"code": 1, "msg": f"获取公告失败：{str(e)}", "data": []})

@app.route("/api/announcement/add", methods=["POST"])
def add_announcement():
    """API: 新增公告（仅管理员）"""
    if session.get("role") != "admin":
        return jsonify({"code": 1, "msg": "无权限访问"})
    
    try:
        data = request.get_json()
        title = data.get("title")
        content = data.get("content")
        push_scope = data.get("push_scope", 0)
        related_ids = data.get("related_ids", [])
        
        if not title or not content:
            return jsonify({"code": 1, "msg": "标题和内容不能为空"})
        
        from src.core.announcement_management.announcement_model import Announcement
        from src.core.announcement_management.announcement_crud import add_announcement as add_ann
        from datetime import datetime
        
        # 创建公告对象
        ann = Announcement(
            title=title,
            content=content,
            push_scope=push_scope,
            related_ids=related_ids if push_scope == 1 else [],
            publish_time=datetime.now()
        )
        
        # 调用CRUD函数
        success = add_ann(ann)
        if success:
            return jsonify({"code": 0, "msg": "发布公告成功", "ann_no": ann.ann_no})
        else:
            return jsonify({"code": 1, "msg": "发布公告失败"})
            
    except ValueError as e:
        return jsonify({"code": 1, "msg": str(e)})
    except Exception as e:
        print(f"新增公告失败: {e}")
        return jsonify({"code": 1, "msg": f"发布失败：{str(e)}"})

@app.route("/api/announcement/delete", methods=["POST"])
def delete_announcement():
    """API: 删除公告（仅管理员）"""
    if session.get("role") != "admin":
        return jsonify({"code": 1, "msg": "无权限访问"})
    
    try:
        data = request.get_json()
        ann_no = data.get("ann_no")
        
        if not ann_no:
            return jsonify({"code": 1, "msg": "请提供公告编号"})
        
        from src.core.announcement_management.announcement_crud import delete_announcement as delete_ann
        
        success = delete_ann(ann_no)
        if success:
            return jsonify({"code": 0, "msg": "删除公告成功"})
        else:
            return jsonify({"code": 1, "msg": "删除公告失败，公告可能不存在或发布时间不足3天"})
            
    except Exception as e:
        print(f"删除公告失败: {e}")
        return jsonify({"code": 1, "msg": f"删除失败：{str(e)}"})

@app.route("/api/residents/search", methods=["POST"])
def search_residents():
    """API: 搜索居民（用于定向推送选择）"""
    if session.get("role") != "admin":
        return jsonify({"code": 1, "msg": "无权限访问"})
    
    try:
        data = request.get_json()
        keyword = data.get("keyword", "").strip()
        
        from src.core.resident_management.db_crud import get_all_residents
        
        result = get_all_residents()
        residents = result.get('residents', [])
        
        filtered_residents = []
        for resident in residents:
            # 获取居民属性
            id_card = getattr(resident, 'id_card', '')
            name = getattr(resident, 'name', '')
            address = getattr(resident, 'address', '')
            
            # 按姓名或身份证号搜索
            if keyword:
                if keyword.lower() in name.lower() or keyword in id_card:
                    filtered_residents.append({
                        "id_card": id_card,
                        "name": name,
                        "address": address
                    })
            else:
                # 无关键词时返回所有居民
                filtered_residents.append({
                    "id_card": id_card,
                    "name": name,
                    "address": address
                })
        
        return jsonify({"code": 0, "data": filtered_residents[:100]})  # 限制最多返回100条
        
    except Exception as e:
        print(f"搜索居民失败: {e}")
        return jsonify({"code": 1, "msg": f"搜索失败：{str(e)}", "data": []})
    

# --- 报修管理相关接口 ---

@app.route("/api/repairs")
def get_repairs():
    """API: 获取报修列表（管理员查看所有，居民查看自己的）"""
    if "username" not in session:
        return jsonify({"code": 1, "msg": "请先登录"})
    
    try:
        from src.core.repair_management.repair_crud import (
            get_all_repairs, 
            get_repairs_by_id_card
        )
        
        role = session.get("role")
        id_card = session.get("username")  # 用户名就是身份证号
        
        if role == "admin":
            # 管理员查看所有报修单
            all_repairs = get_all_repairs()
            data = []
            for repair in all_repairs:
                data.append({
                    "repair_no": repair.repair_no,
                    "id_card": repair.id_card,
                    "content": repair.content,
                    "status": repair.status,
                    "status_text": "待受理" if repair.status == 0 else 
                                 "维修中" if repair.status == 1 else 
                                 "已完成" if repair.status == 2 else 
                                 "已取消" if repair.status == 3 else "未知",
                    "create_time": repair.create_time.strftime("%Y-%m-%d %H:%M:%S") if repair.create_time else "",
                    "update_time": repair.update_time.strftime("%Y-%m-%d %H:%M:%S") if hasattr(repair, 'update_time') and repair.update_time else ""
                })
        else:
            # 普通居民查看自己的报修记录
            my_repairs = get_repairs_by_id_card(id_card)
            data = []
            for repair in my_repairs:
                data.append({
                    "repair_no": repair.repair_no,
                    "content": repair.content,
                    "status": repair.status,
                    "status_text": "待受理" if repair.status == 0 else 
                                 "维修中" if repair.status == 1 else 
                                 "已完成" if repair.status == 2 else 
                                 "已取消" if repair.status == 3 else "未知",
                    "create_time": repair.create_time.strftime("%Y-%m-%d %H:%M:%S") if repair.create_time else "",
                    "update_time": repair.update_time.strftime("%Y-%m-%d %H:%M:%S") if hasattr(repair, 'update_time') and repair.update_time else ""
                })
        
        return jsonify({"code": 0, "data": data})
        
    except Exception as e:
        print(f"获取报修列表失败: {e}")
        return jsonify({"code": 1, "msg": f"获取报修列表失败：{str(e)}", "data": []})

@app.route("/api/repair/add", methods=["POST"])
def add_repair():
    """API: 新增报修单（普通居民和管理员都可以创建）"""
    if "username" not in session:
        return jsonify({"code": 1, "msg": "请先登录"})
    
    try:
        data = request.get_json()
        content = data.get("content")
        
        if not content:
            return jsonify({"code": 1, "msg": "报修内容不能为空"})
        
        # 用户名就是身份证号
        id_card = session["username"]
        
        from src.core.repair_management.repair_model import Repair
        from src.core.repair_management.repair_crud import add_repair as add_repair_crud
        from datetime import datetime
        
        # 创建报修对象
        repair = Repair(
            id_card=id_card,
            content=content,
            status=0,  # 默认待受理状态
            create_time=datetime.now()
        )
        
        # 调用CRUD函数
        success = add_repair_crud(repair)
        if success:
            return jsonify({
                "code": 0, 
                "msg": "提交报修成功", 
                "repair_no": repair.repair_no,
                "data": {
                    "repair_no": repair.repair_no,
                    "content": content,
                    "status": 0,
                    "status_text": "待受理",
                    "create_time": repair.create_time.strftime("%Y-%m-%d %H:%M:%S") if repair.create_time else ""
                }
            })
        else:
            return jsonify({"code": 1, "msg": "提交报修失败"})
            
    except ValueError as e:
        return jsonify({"code": 1, "msg": str(e)})
    except Exception as e:
        print(f"新增报修失败: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"code": 1, "msg": f"提交失败：{str(e)}"})

@app.route("/api/repair/update", methods=["POST"])
def update_repair():
    """API: 更新报修状态（仅管理员）"""
    if session.get("role") != "admin":
        return jsonify({"code": 1, "msg": "无权限访问"})
    
    try:
        data = request.get_json()
        repair_no = data.get("repair_no")
        new_status = data.get("status")
        
        if not repair_no or new_status is None:
            return jsonify({"code": 1, "msg": "请提供报修单号和状态"})
        
        # 验证状态值
        try:
            new_status = int(new_status)
            if new_status not in [0, 1, 2, 3]:
                return jsonify({"code": 1, "msg": "状态值无效，必须是0-3之间的数字"})
        except ValueError:
            return jsonify({"code": 1, "msg": "状态值必须是数字"})
        
        from src.core.repair_management.repair_crud import update_repair_status
        
        status_text_map = {
            0: "待受理",
            1: "维修中", 
            2: "已完成",
            3: "已取消"
        }
        
        # 将数字状态转换为文本状态
        status_text = status_text_map.get(new_status, "未知")
        
        success = update_repair_status(repair_no, status_text)
        if success:
            return jsonify({
                "code": 0, 
                "msg": f"更新状态成功，已改为「{status_text}」"
            })
        else:
            return jsonify({"code": 1, "msg": "更新状态失败"})
            
    except Exception as e:
        print(f"更新报修状态失败: {e}")
        return jsonify({"code": 1, "msg": f"更新失败：{str(e)}"})

@app.route("/api/repair/delete", methods=["POST"])
def delete_repair():
    """API: 删除报修单（仅管理员）"""
    if session.get("role") != "admin":
        return jsonify({"code": 1, "msg": "无权限访问"})
    
    try:
        data = request.get_json()
        repair_no = data.get("repair_no")
        
        if not repair_no:
            return jsonify({"code": 1, "msg": "请提供报修单号"})
        
        from src.core.repair_management.repair_crud import delete_repair as delete_repair_crud
        
        success = delete_repair_crud(repair_no)
        if success:
            return jsonify({"code": 0, "msg": "删除报修单成功"})
        else:
            return jsonify({"code": 1, "msg": "删除报修单失败，报修单可能不存在或状态不允许删除"})
            
    except Exception as e:
        print(f"删除报修单失败: {e}")
        return jsonify({"code": 1, "msg": f"删除失败：{str(e)}"})

@app.route("/api/statistics/chart")
def get_statistics_chart():
    """API: 获取统计图表数据"""
    if "username" not in session:
        return jsonify({"code": 1, "msg": "请先登录"})
    
    if session.get("role") != "admin":
        return jsonify({"code": 1, "msg": "无权限访问"})
    
    try:
        # 导入统计模型
        from src.core.statistic_management.statistic_model import StatisticModel
        
        # 获取所有统计数据
        resident_total = StatisticModel.get_resident_total()
        building_dist = StatisticModel.get_resident_by_building()  # 这里已经是排序后的
        
        # 打印调试信息
        print(f"楼栋分布数据: {building_dist}")
        
        repair_status = StatisticModel.get_repair_status_distribution()
        top3_repair = StatisticModel.get_top3_repair_building()
        
        # 获取最近30天公告趋势
        announcement_trend = StatisticModel.get_announcement_trend(days=30)
        
        # 格式化数据用于图表
        building_labels = list(building_dist.keys())
        building_data = list(building_dist.values())
        
        # 确保数据排序正确
        print(f"楼栋标签: {building_labels}")
        print(f"楼栋数据: {building_data}")
        
        # 如果数据量较大，可以只显示部分（比如前20栋楼）
        if len(building_labels) > 20:
            building_labels = building_labels[:20]
            building_data = building_data[:20]
        
        repair_labels = list(repair_status.keys())
        repair_data = list(repair_status.values())
        
        top3_labels = [item[0] for item in top3_repair]
        top3_data = [item[1] for item in top3_repair]
        
        trend_labels = [item[0] for item in announcement_trend]
        trend_data = [item[1] for item in announcement_trend]
        
        return jsonify({
            "code": 0,
            "data": {
                "resident_total": resident_total,
                "building_distribution": {
                    "labels": building_labels,
                    "data": building_data,
                    "sorted": True  # 添加标记表示已排序
                },
                "repair_status": {
                    "labels": repair_labels,
                    "data": repair_data
                },
                "top3_repair_building": {
                    "labels": top3_labels,
                    "data": top3_data
                },
                "announcement_trend": {
                    "labels": trend_labels,
                    "data": trend_data
                }
            }
        })
        
    except Exception as e:
        print(f"获取统计图表数据失败: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "code": 1,
            "msg": f"获取统计数据失败：{str(e)}",
            "data": {}
        })
    
# --- 启动 Web 服务 ---
if __name__ == "__main__":
    # 开发环境启动（生产环境需用 Gunicorn 等 WSGI 服务器）
    app.run(
        host="0.0.0.0",  # 允许局域网访问
        port=5000,       # 端口号
        debug=True       # 开发模式（生产环境需设为 False）
    )

