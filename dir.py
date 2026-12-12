import os

def generate_directory_tree(startpath, output_file, exclude_dirs=None):
    if exclude_dirs is None:
        exclude_dirs = ['.git', '__pycache__', '.vscode', '.idea', 'node_modules']
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# 智慧社区信息管理系统 - 项目目录结构\n\n")
        
        # 项目根目录名称
        root_name = os.path.basename(os.path.normpath(startpath))
        
        f.write("```\n")
        f.write(f"{root_name}/\n")
        
        # 使用递归函数生成树状结构
        def _generate_tree(current_path, prefix="", is_last=True):
            try:
                items = os.listdir(current_path)
            except PermissionError:
                return
                
            # 过滤目录和文件
            dirs = []
            files = []
            for item in items:
                if item in exclude_dirs or item.startswith('.'):
                    continue
                full_path = os.path.join(current_path, item)
                if os.path.isdir(full_path):
                    dirs.append(item)
                else:
                    files.append(item)
            
            # 排序
            dirs.sort()
            files.sort()
            all_items = dirs + files
            
            for i, item in enumerate(all_items):
                is_last_item = (i == len(all_items) - 1)
                full_path = os.path.join(current_path, item)
                
                if i < len(dirs):
                    # 这是目录
                    connector = "└── " if is_last_item else "├── "
                    f.write(f"{prefix}{connector}{item}/\n")
                    
                    # 递归处理子目录
                    new_prefix = prefix + ("    " if is_last_item else "│   ")
                    _generate_tree(full_path, new_prefix, is_last_item)
                else:
                    # 这是文件
                    connector = "└── " if is_last_item else "├── "
                    f.write(f"{prefix}{connector}{item}\n")
        
        # 从项目根目录开始生成
        _generate_tree(startpath, "", True)
        
        f.write("```\n")

# 使用示例
if __name__ == "__main__":
    project_path = r"D:\homework\smart_sysytem"
    output_path = os.path.join(project_path, "docs", "Project_structure.md")
    
    # 检查输出目录是否存在，如果不存在则创建
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    try:
        generate_directory_tree(project_path, output_path)
        print(f"✅ 目录树已成功更新到: {output_path}")
    except Exception as e:
        print(f"❌ 生成目录树时出错: {e}")