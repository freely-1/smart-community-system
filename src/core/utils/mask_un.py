# src\utils\mask_utils.py
"""
脱敏工具类 - 统一处理所有敏感信息脱敏
"""

def mask_sensitive_info(info: str, keep_first: int = 4, keep_last: int = 2) -> str:
    """
    基础脱敏函数
    
    Args:
        info: 需要脱敏的信息
        keep_first: 保留前几位
        keep_last: 保留后几位
    
    Returns:
        脱敏后的字符串
    """
    if not info or len(info) < (keep_first + keep_last):
        return info or ""
    
    first_part = info[:keep_first]
    last_part = info[-keep_last:] if keep_last > 0 else ""
    star_count = len(info) - (keep_first + keep_last)
    
    return f"{first_part}{'*' * star_count}{last_part}"


class DataMasker:
    """数据脱敏器"""
    
    @staticmethod
    def mask_resident_info(resident_info: dict) -> dict:
        """脱敏居民信息"""
        if not resident_info:
            return {}
        
        masked_info = resident_info.copy()
        
        # 身份证号脱敏
        if 'id_card' in masked_info and masked_info['id_card']:
            masked_info['id_card'] = mask_sensitive_info(
                str(masked_info['id_card']), 4, 4
            )
        
        # 姓名脱敏（保留姓氏）
        if 'name' in masked_info and masked_info['name']:
            name = str(masked_info['name'])
            if len(name) == 2:
                masked_info['name'] = f"{name[0]}*"
            elif len(name) >= 3:
                masked_info['name'] = f"{name[0]}{'*' * (len(name) - 2)}{name[-1]}"
            else:
                masked_info['name'] = name
        
        # 手机号脱敏
        if 'phone' in masked_info and masked_info['phone']:
            phone = str(masked_info['phone'])
            if len(phone) >= 7:
                masked_info['phone'] = f"{phone[:3]}****{phone[-4:]}"
        
        return masked_info
    
    @staticmethod
    def mask_repair_for_display(repair_data: dict, is_self_view: bool = False) -> dict:
        """
        脱敏报修信息用于显示
        
        Args:
            repair_data: 报修数据字典
            is_self_view: 是否是本人查看（居民查看自己的记录）
        """
        if not repair_data:
            return {}
        
        masked_data = repair_data.copy()
        
        # 身份证号始终脱敏
        if 'id_card' in masked_data and masked_data['id_card']:
            masked_data['id_card'] = mask_sensitive_info(
                str(masked_data['id_card']), 4, 4
            )
        
        # 姓名脱敏（根据是否本人查看决定脱敏程度）
        if 'name' in masked_data and masked_data['name']:
            name = str(masked_data['name'])
            if is_self_view:
                # 本人查看：显示完整姓名
                masked_data['name'] = name
            else:
                # 他人查看：脱敏姓名
                if len(name) == 2:
                    masked_data['name'] = f"{name[0]}*"
                elif len(name) >= 3:
                    masked_data['name'] = f"{name[0]}{'*' * (len(name) - 2)}{name[-1]}"
                else:
                    masked_data['name'] = name
        
        return masked_data
    
    @staticmethod
    def should_mask_for_role(role: str) -> bool:
        """判断角色是否需要脱敏"""
        # 管理员不需要脱敏，其他角色都需要
        return role != "admin"