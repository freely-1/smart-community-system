# 智慧社区信息管理系统

一个基于 Python、Tkinter 和 SQLite 开发的社区信息管理系统，同时提供 Flask Web 访问入口。系统面向社区管理员和普通居民，覆盖居民信息、物业报修、社区公告、活动报名、数据统计、账号权限及数据库备份等业务场景。

项目采用 MVC 分层架构，将数据模型、业务控制器和界面视图分离，并通过 PyInstaller 支持 Windows 桌面程序打包。

## 项目功能

### 管理员端

- 居民信息管理：新增、查询、修改、删除、分页浏览及 CSV 批量导入。
- 物业报修管理：查看全部报修单、更新处理状态、查询及删除报修记录。
- 社区公告管理：发布公告、查询公告、删除公告，支持全体推送和指定居民推送。
- 社区活动管理：创建活动、查看活动、统计报名情况，并根据时间自动更新活动状态。
- 数据统计：查看居民总数、楼栋居民分布、报修状态分布、公告发布趋势和报修量 TOP3 楼栋。
- 数据备份：创建数据库备份、查看备份列表、删除备份和恢复历史数据。
- 用户权限：区分管理员与普通居民，并控制功能入口和数据范围。

### 居民端

- 查看社区首页和个人信息。
- 修改个人住址。
- 查看全体公告及本人专属公告。
- 提交物业报修并查看自己的报修记录。
- 查看可报名的社区活动，完成报名或取消报名。
- 查看本人已报名的活动。

### Web 端

Web 端复用桌面的数据访问与业务逻辑，提供：

- 用户登录与退出。
- 居民、公告、报修和活动查询。
- 活动报名。
- 公告发布与删除。
- 报修提交、状态更新和删除。
- 社区数据统计及图表展示。
- 数据库备份。
- 管理员与普通居民权限控制。

## 技术栈

| 分类 | 技术 | 用途 |
| --- | --- | --- |
| 开发语言 | Python 3.9+ | 应用开发 |
| 桌面界面 | Tkinter / ttk | 桌面端 GUI |
| 数据库 | SQLite 3 | 本地数据持久化 |
| 软件架构 | MVC 分层架构 | 模型、控制器、视图解耦 |
| 数据可视化 | Matplotlib、NumPy | 桌面端统计图表 |
| Web 框架 | Flask、Jinja2 | Web 页面与 API 服务 |
| Web 前端 | HTML、CSS、JavaScript、Bootstrap 5、Chart.js | Web 界面及图表 |
| 数据处理 | CSV、JSON、ConfigParser | 数据导入及配置管理 |
| 异步处理 | threading | 耗时任务与界面响应优化 |
| 打包部署 | PyInstaller | 生成 Windows 应用程序 |
| 图像处理 | Pillow | 图片及程序图标处理 |

## 系统架构

```text
用户
 │
 ├── Tkinter 桌面端
 │     ├── View：界面展示与用户交互
 │     ├── Controller：业务逻辑与模块调度
 │     └── Model / CRUD：数据模型与数据库访问
 │
 └── Flask Web 端
       ├── Jinja2 页面
       ├── REST 风格 API
       └── 复用桌面端核心业务逻辑
                       │
                       ▼
                SQLite 数据库
```

### 核心目录

```text
smart_sysytem/
├── main.py                         # 桌面端启动入口
├── src/
│   ├── config/                     # 配置读取
│   ├── controller/                 # 控制器层
│   │   ├── main_controller.py
│   │   ├── auth_controller.py
│   │   ├── resident_controller.py
│   │   ├── repair_controller.py
│   │   ├── announcement_controller.py
│   │   ├── activity_controller.py
│   │   └── statistic_controller.py
│   ├── core/                       # 数据模型与业务核心
│   │   ├── resident_management/
│   │   ├── repair_management/
│   │   ├── announcement_management/
│   │   ├── activity_management/
│   │   ├── auth_management/
│   │   ├── statistic_management/
│   │   ├── shared/
│   │   └── utils/
│   └── view/                       # 界面视图层
├── web/
│   ├── app.py                      # Flask 启动入口
│   └── templates/                  # Web 页面模板
├── data/
│   └── smart_community.db          # SQLite 数据库
├── config/                         # 应用与活动配置
├── backup/                         # 数据库备份文件
├── logs/                           # 运行日志
├── tests/                          # 测试脚本
├── test_results/                   # 测试结果
├── docs/                           # 设计、测试及部署文档
├── requirements.txt
└── package.py                      # Windows 打包脚本
```

## 数据库设计

系统主要包含以下数据表：

| 数据表 | 说明 |
| --- | --- |
| `resident` | 居民基本信息 |
| `user_auth` | 用户账号、密码及角色信息 |
| `repair` | 物业报修记录 |
| `announcement` | 社区公告信息 |
| `activity` | 社区活动信息 |
| `activity_signup` | 居民活动报名记录 |

数据库通过外键、唯一约束、CHECK 约束和触发器维护数据完整性，并为身份证号、报修状态、公告发布时间、活动日期等高频查询字段建立索引。

## 环境要求

- Windows 10 或 Windows 11。
- Python 3.9 及以上版本。
- Python 需要包含 Tkinter 标准库。
- 建议使用虚拟环境运行。

## 快速开始

### 1. 创建并激活虚拟环境

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. 安装依赖

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Web 端还需要安装 Flask：

```powershell
python -m pip install flask
```

### 3. 启动桌面端

在项目根目录执行：

```powershell
python main.py
```

首次启动时，系统会自动检查数据库和权限表，并在必要时创建默认管理员账号。

### 4. 启动 Web 端

```powershell
python web/app.py
```

启动后访问：

```text
http://127.0.0.1:5000
```

Flask 默认监听 `0.0.0.0:5000`，同一局域网内的设备也可以通过服务器 IP 访问。

## 默认测试账号

| 角色 | 用户名 | 密码 |
| --- | --- | --- |
| 管理员 | `admin` | `Admin123` |
| 普通居民 | `user_6789` | `User6789` |

默认账号仅用于开发和演示。正式部署前请修改默认密码，并完善密码存储与权限校验机制。

## 测试

项目包含居民信息、数据库 CRUD、公告、报修、统计和系统集成等测试脚本。

运行全部测试：

```powershell
python tests/run_all_tests.py
```

当前仓库中的测试记录显示，最近一次测试共 44 项，通过 44 项，失败 0 项。具体结果可查看：

```text
test_results/latest.json
```

## Windows 打包

项目使用 PyInstaller 打包桌面端。执行：

```powershell
python package.py
```

打包完成后会生成可分发目录，目录中包含：

- 应用程序可执行文件。
- SQLite 数据库。
- 配置文件和备份目录。
- 运行时依赖。

建议将整个程序目录一起分发，避免单独移动可执行文件造成资源路径缺失。

## 配置说明

主要配置文件：

- `config/app_config.ini`：数据库路径及数据库名称。
- `config/activity_config.json`：活动功能相关配置。

数据库默认位置：

```text
data/smart_community.db
```

备份文件默认保存在：

```text
backup/
```

## 安全与部署说明

当前项目定位为学习实践和课程设计项目。若用于正式环境，建议完成以下改进：

- 使用哈希算法存储密码，禁止明文保存密码。
- 将 Flask `secret_key` 等敏感配置移出源码。
- 关闭 Flask `debug` 模式，并使用正式 WSGI 服务器部署。
- 在业务层和 API 层增加完整的权限校验。
- 增加操作审计日志和异常登录记录。
- 配置 HTTPS、访问控制和数据库定期异地备份。
- 对居民身份证号、手机号等敏感字段实施统一脱敏。

## 后续扩展方向

- 用户密码修改与密码找回。
- 居民年龄、性别等更多统计分析维度。
- 居民和报修数据导出为 Excel、CSV 或 PDF。
- 定时自动备份与备份文件清理策略。
- 公告实时推送和消息已读状态。
- 活动签到、取消截止时间和候补报名。
- 更完善的日志、审计及异常监控。
- 将 SQLite 平滑迁移至 MySQL 或 PostgreSQL。
- 提供移动端适配或微信小程序入口。

## 项目文档

更多设计说明和操作资料位于 `docs/` 目录，包括：

- 系统技术选型报告。
- 居民信息数据模型及 GUI 设计报告。
- 物业报修、社区公告、活动管理和统计模块设计报告。
- 测试用例与测试报告。
- 部署说明书。
- 日常操作及故障处理手册。

## 说明

本项目用于学习、课程设计和技术实践。使用或二次开发时，请根据实际部署环境补充许可证、账号安全、数据合规及运维规范。
