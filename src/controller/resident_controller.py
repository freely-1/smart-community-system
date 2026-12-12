# src/controller/resident_controller.py
import tkinter as tk
from tkinter import messagebox
import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, project_root)

from src.view.resident_view import ResidentMainView, AddResidentForm, SearchResidentForm,ImportResidentForm
from src.core.resident_management.resident_model import Resident
from src.core.resident_management.db_crud import add_resident, get_resident_by_id_card, search_resident, get_all_residents_simple

class ResidentController:
    """居民信息控制器 (MVC 控制器层)"""
    
    def __init__(self, root):
        self.root = root
        
        # 初始化视图层
        self.view = ResidentMainView(root)
        self.view.set_controller(self)
        
        # 初始化时刷新表格
        self._refresh_resident_table()
    
    # --- 主界面交互逻辑 ---
    def show_add_form(self):
        """显示新增居民表单"""
        self.add_form = AddResidentForm(self.view.root)
        self.add_form.set_confirm_callback(self.handle_add_resident)
        self.add_form.set_import_callback(self.show_import_form)
    
    def show_search_form(self):
        """显示查询居民表单"""
        self.search_form = SearchResidentForm(self.view.root)
        self.search_form.set_confirm_callback(self.handle_search_resident)
    
    def _refresh_resident_table(self):
        """刷新表格"""
        try:
            all_residents = self.get_all_residents()
            self.view.update_table(all_residents)
        except Exception as e:
            messagebox.showerror("刷新失败", f"获取居民信息出错: {str(e)}")
    
    def show_import_form(self):
        """显示导入居民表单"""
        self.import_form = ImportResidentForm(self.view.root)
        self.import_form.set_confirm_callback(self.handle_import_residents)

    # --- 核心业务逻辑 ---
    def handle_add_resident(self, name, id_card, address):
        """处理新增居民"""
        try:
            new_resident = Resident(name=name, id_card=id_card, address=address)
            add_resident(new_resident)
            messagebox.showinfo("新增成功", f"居民{name} (身份证号: {id_card}) 新增成功!")
            self._refresh_resident_table()
        except ValueError as e:
            messagebox.showerror("新增失败 (数据验证)", f"输入数据不合法: {str(e)}")
        except Exception as e:
            messagebox.showerror("新增失败 (数据库操作)", f"数据库处理出错: {str(e)}")
    
    def handle_search_resident(self, search_type, keyword):
        """处理查询居民"""
        try:
            if search_type == "id_card":
                resident = get_resident_by_id_card(keyword)
                residents = [resident] if resident else []
            else:
                residents = search_resident(keyword, field="name")
            
            self.view.update_table(residents)
            
            if not residents:
                messagebox.showwarning("查询结果", f"未找到「{keyword}」相关的居民信息!")
        except Exception as e:
            messagebox.showerror("查询失败", f"数据库操作出错: {str(e)}")
    
    def handle_import_residents(self, file_path):
        """处理居民信息导入"""
        try:
            if not file_path:
                return
        
            # 调用导入函数
            success_count, error_count = self._import_from_csv(file_path)
        
            if success_count > 0:
                messagebox.showinfo(
                    "导入成功", 
                    f"居民信息导入完成！\n成功: {success_count} 条\n失败: {error_count} 条")
                self._refresh_resident_table()  # 刷新表格
            else:
                messagebox.showerror(
                    "导入失败", 
                    f"居民信息导入失败！\n成功: {success_count} 条\n失败: {error_count} 条")
            
        except Exception as e:
            messagebox.showerror("导入错误", f"导入过程中发生错误: {str(e)}")

    # --- 数据访问函数 ---
    def get_all_residents(self):
        """获取所有居民信息 - 使用统一格式"""
        try:
            # 使用专门为统计模块设计的简化版本，确保格式统一
            residents = get_all_residents_simple()
            return residents
        except Exception as e:
            print(f"获取居民列表失败：{str(e)}")
            return []
    
    def _import_from_csv(self, csv_file_path):
        """从CSV文件导入居民信息"""
        import csv
        import os
        import re  # 添加正则表达式支持

        if not os.path.exists(csv_file_path):
            raise FileNotFoundError(f"CSV文件不存在: {csv_file_path}")

        imported_count = 0
        error_count = 0

        try:
            # 尝试不同的编码和分隔符
            encodings = ['utf-8-sig', 'utf-8', 'gbk', 'gb2312']  # 将utf-8-sig放在第一位
            file_processed = False

            for encoding in encodings:
                if file_processed:
                    break
                    
                try:
                    with open(csv_file_path, 'r', encoding=encoding) as file:
                        # 尝试检测分隔符
                        first_line = file.readline()
                        file.seek(0)  # 重置文件指针

                        # 检测分隔符：制表符或逗号
                        if '\t' in first_line:
                            delimiter = '\t'
                            print(f"检测到制表符分隔文件，使用编码: {encoding}")
                        else:
                            delimiter = ','
                            print(f"检测到逗号分隔文件，使用编码: {encoding}")

                        csv_reader = csv.DictReader(file, delimiter=delimiter)

                        # 打印列名用于调试
                        print(f"CSV文件列名: {csv_reader.fieldnames}")
                        
                        # 处理BOM情况：清理列名中的BOM字符
                        if csv_reader.fieldnames:
                            cleaned_fieldnames = []
                            for field in csv_reader.fieldnames:
                                # 移除BOM字符和其他不可见字符
                                cleaned_field = field.replace('\ufeff', '').strip()
                                cleaned_fieldnames.append(cleaned_field)
                            csv_reader.fieldnames = cleaned_fieldnames
                            print(f"清理后的列名: {csv_reader.fieldnames}")
                        
                        for row_num, row in enumerate(csv_reader, start=2):  # 从第2行开始（跳过标题）
                            try:
                                # 调试：打印整行数据
                                print(f"第{row_num}行数据: {dict(row)}")
                                
                                # 根据清理后的列名映射字段
                                name = row.get('姓名', '').strip()
                                id_card = row.get('身份证号', '').strip()
                                room = row.get('房号', '').strip()

                                # 如果上述列名不存在，尝试其他可能的列名（包括带BOM的）
                                if not name:
                                    name = row.get('姓名'.replace('\ufeff', ''), '').strip()  # 处理可能的BOM
                                if not name:
                                    name = row.get('name', '').strip()
                                    
                                if not id_card:
                                    id_card = row.get('身份证号'.replace('\ufeff', ''), '').strip()
                                if not id_card:
                                    id_card = row.get('id_card', '').strip()
                                    id_card = row.get('身份证', '').strip()
                                    
                                
                                # 获取房号信息
                                room = row.get('房号', '').strip()
                                if not room:
                                    room = row.get('room', '').strip()
                                
                                # 新的地址处理逻辑：统一格式为 "x号楼-xxx"
                                address = "地址未知"  # 默认值
                                
                                if room:
                                    # 使用正则表达式匹配各种可能的房号格式
                                    # 匹配格式如: "1-101", "2-202", "12-1201" 等
                                    match = re.match(r'(\d+)[\-\—](\d+)', room)
                                    if match:
                                        building_num = match.group(1)  # 楼号
                                        room_num = match.group(2)      # 房间号
                                        address = f"{building_num}号楼-{room_num}"
                                        print(f"✅ 地址格式化成功: {room} -> {address}")
                                    else:
                                        # 如果无法解析，使用原始房号
                                        address = f"社区{room}"
                                        print(f"⚠️ 房号格式无法解析，使用原始格式: {address}")
                                else:
                                    address = "社区地址未知"
                                    print("⚠️ 房号为空，使用默认地址")

                                print(f"解析结果 - 姓名: '{name}', 身份证: '{id_card}', 地址: '{address}'")

                                # 简单验证
                                if not name:
                                    error_count += 1
                                    print(f"❌ 第{row_num}行数据不完整: 姓名为空")
                                    continue
                                    
                                if not id_card:
                                    error_count += 1
                                    print(f"❌ 第{row_num}行数据不完整: 身份证号为空")
                                    continue

                                # 验证身份证号长度（基本验证）
                                if len(id_card) not in [15, 18]:
                                    error_count += 1
                                    print(f"❌ 第{row_num}行身份证号格式错误: {id_card} (长度应为15或18位)")
                                    continue
                                    
                                # 创建居民模型实例
                                resident = Resident(name=name, id_card=id_card, address=address)

                                # 添加到数据库
                                if add_resident(resident):
                                    imported_count += 1
                                    print(f"✅ 导入成功: {resident.name} ({resident.id_card}) - 地址: {address}")
                                else:
                                    error_count += 1
                                    print(f"❌ 导入失败: {resident.name} - 可能已存在或数据无效")

                            except ValueError as e:
                                error_count += 1
                                print(f"❌ 第{row_num}行数据校验失败: {e}")
                            except Exception as e:
                                error_count += 1
                                print(f"❌ 第{row_num}行导入异常: {e}")

                    # 如果成功读取，标记为已处理
                    file_processed = True
                    print(f"文件处理完成，使用编码: {encoding}")
                    break
                    
                except UnicodeDecodeError:
                    print(f"编码 {encoding} 失败，尝试下一个编码...")
                    continue
                except Exception as e:
                    print(f"使用编码 {encoding} 读取失败: {e}")
                    continue
            
            # 如果所有编码都失败
            if not file_processed:
                raise Exception("无法使用任何编码读取文件")
                
            print(f"\n导入总结: 成功 {imported_count} 条, 失败 {error_count} 条")
            return imported_count, error_count

        except Exception as e:
            raise Exception(f"文件读取失败: {e}")
    
    def set_resident_permissions(self):
        """设置居民权限 - 居民只能查看自己的信息，不能管理其他居民"""
        if hasattr(self.view, 'add_btn'):
            self.view.add_btn.config(state='disabled')
            self.view.add_btn.config(tooltip="居民无权限新增其他居民")
        
        # 居民只能查看，不能修改删除
        if hasattr(self.view, 'tree'):
            # 绑定查看事件
            self.view.tree.bind('<<TreeviewSelect>>', self._on_resident_select)

    def _on_resident_select(self, event):
        """居民选择居民记录时的处理"""
        selection = self.view.tree.selection()
        if selection:
            # 获取选中的居民信息
            item = self.view.tree.item(selection[0])
            values = item['values']
            
            # 居民只能查看自己的信息
            current_user_id_card = self.get_current_resident_id_card()
            if values and len(values) > 1 and values[1] != current_user_id_card:
                messagebox.showinfo("提示", "您只能查看自己的信息")
                self.view.tree.selection_remove(selection)

    def get_current_resident_id_card(self):
        """获取当前登录居民对应的身份证号"""
        # 这里需要从主控制器获取当前用户信息
        # 暂时返回测试居民的身份证号
        return "371003198109179818"