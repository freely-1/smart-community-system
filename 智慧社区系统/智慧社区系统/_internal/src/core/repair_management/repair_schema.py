# src/core/repair_management/repair_schema.py
def create_repair_table() -> str:
    return """
    CREATE TABLE IF NOT EXISTS repair (
        repair_no TEXT PRIMARY KEY,
        id_card TEXT NOT NULL,
        content TEXT NOT NULL,
        status TEXT NOT NULL CHECK (status IN ('待受理', '维修中', '已完成', '已取消')),
        create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (id_card) REFERENCES resident(id_card)
    );
    """
if __name__ == "__main__":
    print("报修单表建表语句:")
    print(create_repair_table())
    