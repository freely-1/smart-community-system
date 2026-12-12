# 居民信息表结构设计文档
## 一、设计依据
完全基于《智慧社区信息管理系统实操任务书（V1.0）》单元三要求，为"居民管理模块"设计，支撑数据持久化与安全操作，符合第三范式。
## 二、表结构详情（含合规性说明）
字段名|数据类型|约束|字段说明|第三范式合规性
id|INTEGER|PRIMARYKEYAUTOINCREMENT|居民唯一标识（自增）|主键，无依赖，符合1/2/3NF
name|TEXT|NOTNULL|居民姓名（非空）|原子字段，完全依赖id，无传递依赖，符合3NF
|id_card|TEXT|NOTNULLUNIQUE|18位身份证号（唯一）|原子字段，完全依赖id，无传递依赖，符合3NF
address|TEXT|NOTNULL|居民住址（非空）|原子字段，完全依赖id，不存冗余信息，符合3NF
create_time|TIMESTAMP|DEFAULTCURRENT_TIMESTAMP|数据创建时间|自动生成，完全依赖id，符合3NF
update_time|TIMESTAMP|DEFAULTCURRENT_TIMESTAMP|数据更新时间|自动刷新，完全依赖id，符合3NF
## 三、ER图说明
ER图核心实体为"Resident（居民）"，无关联实体：
实体属性：与上表字段完全一致
约束标注：`id`标注"PK"（主键），`id_card`标注"UNIQUE"（唯一约束）
存储位置：`docs/resident_er.png`