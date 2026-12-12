# 智慧社区信息管理系统 - 项目目录结构

```
smart_sysytem/
├── backup/
│   ├── smart_community_20251212_192434.db
│   ├── smart_community_20251212_203226.db
│   ├── smart_community_20251212_203604.db
│   ├── smart_community_20251212_204328.db
│   ├── smart_community_20251212_210729.db
│   ├── smart_community_20251212_210818.db
│   ├── smart_community_20251213_173051.db
│   └── smart_community_20251214_102000.db
├── config/
│   ├── activity_config.json
│   └── app_config.ini
├── data/
│   └── smart_community.db
├── docs/
│   ├── Project_structure.md
│   ├── resident_db_design_report.md
│   ├── resident_er.png
│   ├── resident_table_design.md
│   ├── test_cases.md
│   ├── test_report.html
│   ├── 《居民信息GUI界面设计报告》.md
│   ├── 公告模块测试用例.md
│   ├── 居民信息数据模型设计说明.md
│   ├── 物业报修管理模块设计报告.md
│   ├── 社区公告管理模块设计报告.md
│   ├── 社区数据统计与可视化模块设计报告.md
│   ├── 社区活动管理模块设计报告.md
│   ├── 社区系统技术选型报告.md
│   ├── 系统综合优化与部署报告.md
│   ├── 统计模块测试用例.txt
│   ├── 运维手册-故障处理.md
│   ├── 运维手册-日常操作.md
│   └── 部署说明书.txt
├── logs/
├── src/
│   ├── config/
│   │   ├── __init__.py
│   │   └── config_reader.py
│   ├── controller/
│   │   ├── __init__.py
│   │   ├── activity_controller.py
│   │   ├── announcement_controller.py
│   │   ├── auth_controller.py
│   │   ├── main_controller.py
│   │   ├── repair_controller.py
│   │   ├── resident_controller.py
│   │   └── statistic_controller.py
│   ├── core/
│   │   ├── activity_management/
│   │   │   ├── activity_crud.py
│   │   │   ├── activity_models.py
│   │   │   ├── activity_schema.py
│   │   │   └── config_manager.py
│   │   ├── announcement_management/
│   │   │   ├── __init__.py
│   │   │   ├── announcement_crud.py
│   │   │   ├── announcement_model.py
│   │   │   └── announcement_schema.py
│   │   ├── auth_management/
│   │   │   ├── __init__.py
│   │   │   ├── auth_crud.py
│   │   │   ├── auth_models.py
│   │   │   └── auth_schema.py
│   │   ├── repair_management/
│   │   │   ├── __init__.py
│   │   │   ├── repair_crud.py
│   │   │   ├── repair_model.py
│   │   │   └── repair_schema.py
│   │   ├── resident_management/
│   │   │   ├── __init__.py
│   │   │   ├── db_connection.py
│   │   │   ├── db_crud.py
│   │   │   ├── db_schema.py
│   │   │   └── resident_model.py
│   │   ├── shared/
│   │   │   ├── __init.py
│   │   │   ├── crud_response.py
│   │   │   └── data_extractor.py
│   │   ├── statistic_management/
│   │   │   ├── __init__.py
│   │   │   ├── data_adapter.py
│   │   │   └── statistic_model.py
│   │   ├── utils/
│   │   │   ├── data_backup.py
│   │   │   ├── db_index.py
│   │   │   └── mask_un.py
│   │   ├── __init__.py
│   │   └── exceptions.py
│   ├── view/
│   │   ├── __init__.py
│   │   ├── activity_view.py
│   │   ├── announcement_view.py
│   │   ├── auth_view.py
│   │   ├── backup_view.py
│   │   ├── home_page_view.py
│   │   ├── repair_view.py
│   │   ├── resident_profile_view.py
│   │   ├── resident_view.py
│   │   └── statistic_view.py
│   └── __init__.py
├── tests/
│   ├── __init__.py
│   ├── test_announcement_automation.py
│   ├── test_db_crud.py
│   ├── test_resident.py
│   ├── test_statistic.py
│   ├── test_system.py
│   ├── test_test_data_setup_announcement.py
│   └── unit3_db_test_report.txt
├── web/
│   ├── templates/
│   │   ├── index.html
│   │   └── login.html
│   └── app.py
├── 黄顺欣的智慧社区系统/
│   ├── backup/
│   │   ├── smart_community_20251212_192434.db
│   │   ├── smart_community_20251212_203226.db
│   │   ├── smart_community_20251212_203604.db
│   │   ├── smart_community_20251212_204328.db
│   │   ├── smart_community_20251212_210729.db
│   │   └── smart_community_20251212_210818.db
│   ├── config/
│   │   ├── activity_config.json
│   │   └── app_config.ini
│   ├── data/
│   │   └── smart_community.db
│   ├── logs/
│   ├── 使用说明.txt
│   └── 黄顺欣的智慧社区系统.exe
├── README.md
├── __init__.py
├── dir.py
├── fix_invalid_residents.py
├── main.py
├── package.py
├── requirements.txt
├── 创建账户.py
├── 居民信息.csv
├── 居民信息修正.py
└── 居民信息生成.py
```
