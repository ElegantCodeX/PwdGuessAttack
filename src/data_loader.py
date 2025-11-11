"""
数据加载模块
用于从不同来源加载密码数据
"""
import re
import chardet
from tqdm import tqdm
from config import YAHOO_FILE, CSDN_FILE, MIN_PASSWORD_LENGTH, MAX_PASSWORD_LENGTH


def detect_encoding(file_path, sample_size=10000):
    """检测文件编码"""
    with open(file_path, 'rb') as f:
        raw_data = f.read(sample_size)
        result = chardet.detect(raw_data)
        return result['encoding']


def load_yahoo_passwords(limit=None):
    """
    从Yahoo数据集加载密码
    
    Args:
        limit: 限制加载的密码数量，None表示加载全部
    
    Returns:
        list: 密码列表
    """
    passwords = []
    encoding = detect_encoding(YAHOO_FILE)
    
    print(f"正在从Yahoo数据集加载密码... (编码: {encoding})")
    
    try:
        with open(YAHOO_FILE, 'r', encoding=encoding, errors='ignore') as f:
            lines = f.readlines()
            
        # 找到密码数据开始的行
        start_idx = 0
        for i, line in enumerate(lines):
            if 'email:pass dump' in line.lower():
                # 跳过几行头部信息
                start_idx = i + 1
                while start_idx < len(lines) and not ':' in lines[start_idx]:
                    start_idx += 1
                break
        
        # 解析密码数据
        # 格式: user_id:email:password
        for line in tqdm(lines[start_idx:], desc="加载Yahoo密码"):
            line = line.strip()
            if not line:
                continue
            
            parts = line.split(':')
            if len(parts) >= 3:
                password = ':'.join(parts[2:])  # 密码可能包含冒号
                if MIN_PASSWORD_LENGTH <= len(password) <= MAX_PASSWORD_LENGTH:
                    passwords.append(password)
            
            if limit and len(passwords) >= limit:
                break
    
    except Exception as e:
        print(f"加载Yahoo数据集时出错: {e}")
    
    print(f"成功加载 {len(passwords)} 个密码")
    return passwords


def load_csdn_passwords(limit=None):
    """
    从CSDN数据集加载密码
    
    Args:
        limit: 限制加载的密码数量，None表示加载全部
    
    Returns:
        list: 密码列表
    """
    passwords = []
    
    print("正在从CSDN数据集加载密码...")
    
    try:
        # CSDN数据集是SQL格式，需要解析INSERT语句
        # 使用latin1编码，然后尝试解码
        chunk_size = 1024 * 1024  # 1MB chunks
        
        with open(CSDN_FILE, 'rb') as f:
            buffer = ""
            chunk_count = 0
            
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
                
                chunk_count += 1
                if chunk_count % 10 == 0:
                    print(f"已处理 {chunk_count} MB, 已提取 {len(passwords)} 个密码")
                
                # 尝试解码
                try:
                    chunk_text = chunk.decode('gbk', errors='ignore')
                except:
                    chunk_text = chunk.decode('latin1', errors='ignore')
                
                buffer += chunk_text
                
                # 处理完整的行
                lines = buffer.split('\n')
                buffer = lines[-1]  # 保留最后一个不完整的行
                
                for line in lines[:-1]:
                    # 寻找INSERT语句中的值
                    # 格式类似: INSERT INTO `users` VALUES ('username','email','password','...')
                    if 'INSERT INTO' in line.upper() or 'VALUES' in line.upper():
                        # 使用正则提取括号内的值
                        matches = re.findall(r"\('([^']*?)','([^']*?)','([^']*?)'", line)
                        for match in matches:
                            # 通常密码在第三个位置
                            if len(match) >= 3:
                                password = match[2]
                                if MIN_PASSWORD_LENGTH <= len(password) <= MAX_PASSWORD_LENGTH:
                                    passwords.append(password)
                    
                    if limit and len(passwords) >= limit:
                        break
                
                if limit and len(passwords) >= limit:
                    break
    
    except Exception as e:
        print(f"加载CSDN数据集时出错: {e}")
    
    print(f"成功加载 {len(passwords)} 个密码")
    return passwords


def load_passwords(source='yahoo', limit=None):
    """
    加载密码数据的统一接口
    
    Args:
        source: 数据源 ('yahoo', 'csdn', 'both')
        limit: 限制加载数量
    
    Returns:
        list: 密码列表
    """
    passwords = []
    
    if source == 'yahoo':
        passwords = load_yahoo_passwords(limit)
    elif source == 'csdn':
        passwords = load_csdn_passwords(limit)
    elif source == 'both':
        yahoo_limit = limit // 2 if limit else None
        csdn_limit = limit // 2 if limit else None
        passwords = load_yahoo_passwords(yahoo_limit) + load_csdn_passwords(csdn_limit)
    else:
        raise ValueError(f"未知的数据源: {source}")
    
    return passwords


if __name__ == '__main__':
    # 测试数据加载
    print("测试加载Yahoo数据集 (前100条)...")
    passwords = load_passwords('yahoo', limit=100)
    print(f"\n前10个密码示例: {passwords[:10]}")

