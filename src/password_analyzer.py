"""
密码分析模块
包含各种密码特征的分析功能
"""
import re
import string
from collections import Counter, defaultdict
from tqdm import tqdm
import numpy as np


class PasswordAnalyzer:
    """密码分析器基类"""
    
    def __init__(self, passwords):
        """
        初始化分析器
        
        Args:
            passwords: 密码列表
        """
        self.passwords = passwords
        self.total_count = len(passwords)
    
    def analyze(self):
        """执行分析，返回分析结果"""
        raise NotImplementedError


class CompositionAnalyzer(PasswordAnalyzer):
    """密码构成元素分析器"""
    
    def analyze(self):
        """
        分析密码的构成元素
        
        Returns:
            dict: 包含各种统计信息的字典
        """
        results = {
            'length_distribution': Counter(),
            'char_types': {
                'digits_only': 0,
                'letters_only': 0,
                'lowercase_only': 0,
                'uppercase_only': 0,
                'mixed_case': 0,
                'alphanumeric': 0,
                'with_special': 0,
            },
            'char_frequency': Counter(),
            'structure_patterns': Counter(),
        }
        
        print("分析密码构成元素...")
        for pwd in tqdm(self.passwords):
            # 长度分布
            results['length_distribution'][len(pwd)] += 1
            
            # 字符频率
            for char in pwd:
                results['char_frequency'][char] += 1
            
            # 字符类型统计
            has_digit = any(c.isdigit() for c in pwd)
            has_lower = any(c.islower() for c in pwd)
            has_upper = any(c.isupper() for c in pwd)
            has_letter = has_lower or has_upper
            has_special = any(c in string.punctuation for c in pwd)
            
            if pwd.isdigit():
                results['char_types']['digits_only'] += 1
            elif pwd.isalpha():
                results['char_types']['letters_only'] += 1
                if pwd.islower():
                    results['char_types']['lowercase_only'] += 1
                elif pwd.isupper():
                    results['char_types']['uppercase_only'] += 1
                else:
                    results['char_types']['mixed_case'] += 1
            elif pwd.isalnum():
                results['char_types']['alphanumeric'] += 1
            
            if has_special:
                results['char_types']['with_special'] += 1
            
            # 结构模式 (L=字母, D=数字, S=特殊字符)
            pattern = self._get_structure_pattern(pwd)
            results['structure_patterns'][pattern] += 1
        
        # 转换为百分比
        for key in results['char_types']:
            results['char_types'][key] = (results['char_types'][key] / self.total_count) * 100
        
        return results
    
    def _get_structure_pattern(self, password):
        """获取密码结构模式"""
        pattern = ""
        prev_type = None
        
        for char in password:
            if char.isdigit():
                char_type = 'D'
            elif char.isalpha():
                char_type = 'L'
            else:
                char_type = 'S'
            
            if char_type != prev_type:
                pattern += char_type
                prev_type = char_type
        
        return pattern


class KeyboardPatternAnalyzer(PasswordAnalyzer):
    """键盘密码模式分析器"""
    
    def __init__(self, passwords):
        super().__init__(passwords)
        
        # 定义键盘布局
        self.keyboard_rows = [
            '1234567890-=',
            'qwertyuiop[]',
            'asdfghjkl;\'',
            'zxcvbnm,./',
            '!@#$%^&*()_+',
            'QWERTYUIOP{}',
            'ASDFGHJKL:"|',
            'ZXCVBNM<>?'
        ]
        
        # 构建相邻键位映射
        self.adjacent_keys = self._build_adjacency_map()
    
    def _build_adjacency_map(self):
        """构建键盘相邻键位映射"""
        adjacency = defaultdict(set)
        
        for row in self.keyboard_rows:
            for i, key in enumerate(row):
                # 同一行的相邻键
                if i > 0:
                    adjacency[key].add(row[i-1])
                if i < len(row) - 1:
                    adjacency[key].add(row[i+1])
        
        # 垂直相邻(简化版)
        for i in range(min(len(self.keyboard_rows) - 1, 4)):
            for j in range(min(len(self.keyboard_rows[i]), len(self.keyboard_rows[i+1]))):
                if j < len(self.keyboard_rows[i]) and j < len(self.keyboard_rows[i+1]):
                    adjacency[self.keyboard_rows[i][j]].add(self.keyboard_rows[i+1][j])
                    adjacency[self.keyboard_rows[i+1][j]].add(self.keyboard_rows[i][j])
        
        return adjacency
    
    def analyze(self):
        """
        分析键盘模式密码
        
        Returns:
            dict: 键盘模式统计结果
        """
        results = {
            'keyboard_patterns': [],
            'pattern_count': 0,
            'common_sequences': Counter(),
            'adjacency_scores': [],
        }
        
        print("分析键盘密码模式...")
        for pwd in tqdm(self.passwords):
            # 检测键盘序列
            sequences = self._find_keyboard_sequences(pwd)
            if sequences:
                results['keyboard_patterns'].append({
                    'password': pwd,
                    'sequences': sequences
                })
                results['pattern_count'] += 1
                for seq in sequences:
                    results['common_sequences'][seq] += 1
            
            # 计算相邻键比例
            adjacency_score = self._calculate_adjacency_score(pwd)
            results['adjacency_scores'].append(adjacency_score)
        
        results['keyboard_pattern_ratio'] = (results['pattern_count'] / self.total_count) * 100
        results['avg_adjacency_score'] = np.mean(results['adjacency_scores']) if results['adjacency_scores'] else 0
        
        return results
    
    def _find_keyboard_sequences(self, password, min_length=3):
        """查找密码中的键盘序列"""
        sequences = []
        
        for row in self.keyboard_rows:
            # 正向搜索
            for i in range(len(row) - min_length + 1):
                seq = row[i:i+min_length]
                for length in range(min_length, len(row) - i + 1):
                    seq = row[i:i+length]
                    if seq in password:
                        sequences.append(seq)
                        break
            
            # 反向搜索
            reversed_row = row[::-1]
            for i in range(len(reversed_row) - min_length + 1):
                for length in range(min_length, len(reversed_row) - i + 1):
                    seq = reversed_row[i:i+length]
                    if seq in password:
                        sequences.append(seq)
                        break
        
        return sequences
    
    def _calculate_adjacency_score(self, password):
        """计算密码中相邻键位的比例"""
        if len(password) < 2:
            return 0
        
        adjacent_count = 0
        for i in range(len(password) - 1):
            if password[i+1] in self.adjacent_keys.get(password[i], set()):
                adjacent_count += 1
        
        return adjacent_count / (len(password) - 1)


class DatePatternAnalyzer(PasswordAnalyzer):
    """日期密码分析器"""
    
    def __init__(self, passwords):
        super().__init__(passwords)
        
        # 定义日期正则模式
        self.date_patterns = {
            'YYYYMMDD': re.compile(r'(19|20)\d{6}'),  # 19900101, 20231231
            'YYMMDD': re.compile(r'\b\d{6}\b'),        # 900101
            'YYYY-MM-DD': re.compile(r'(19|20)\d{2}[-/\.](0[1-9]|1[0-2])[-/\.](0[1-9]|[12]\d|3[01])'),
            'DD-MM-YYYY': re.compile(r'(0[1-9]|[12]\d|3[01])[-/\.](0[1-9]|1[0-2])[-/\.]((19|20)\d{2})'),
            'MM-DD-YYYY': re.compile(r'(0[1-9]|1[0-2])[-/\.](0[1-9]|[12]\d|3[01])[-/\.]((19|20)\d{2})'),
            'MMDDYYYY': re.compile(r'(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])(19|20)\d{2}'),
            'DDMMYYYY': re.compile(r'(0[1-9]|[12]\d|3[01])(0[1-9]|1[0-2])(19|20)\d{2}'),
        }
    
    def analyze(self):
        """
        分析日期模式密码
        
        Returns:
            dict: 日期模式统计结果
        """
        results = {
            'date_passwords': [],
            'date_formats': Counter(),
            'date_positions': {'start': 0, 'middle': 0, 'end': 0, 'only': 0},
            'date_count': 0,
            'years': Counter(),
            'months': Counter(),
            'days': Counter(),
        }
        
        print("分析日期密码模式...")
        for pwd in tqdm(self.passwords):
            date_info = self._extract_date_info(pwd)
            
            if date_info:
                results['date_passwords'].append({
                    'password': pwd,
                    'date_info': date_info
                })
                results['date_count'] += 1
                
                for info in date_info:
                    results['date_formats'][info['format']] += 1
                    
                    # 提取年月日
                    if 'year' in info:
                        results['years'][info['year']] += 1
                    if 'month' in info:
                        results['months'][info['month']] += 1
                    if 'day' in info:
                        results['days'][info['day']] += 1
                    
                    # 判断位置
                    if info['start'] == 0 and info['end'] == len(pwd):
                        results['date_positions']['only'] += 1
                    elif info['start'] == 0:
                        results['date_positions']['start'] += 1
                    elif info['end'] == len(pwd):
                        results['date_positions']['end'] += 1
                    else:
                        results['date_positions']['middle'] += 1
        
        results['date_password_ratio'] = (results['date_count'] / self.total_count) * 100
        
        return results
    
    def _extract_date_info(self, password):
        """从密码中提取日期信息"""
        date_info = []
        
        for format_name, pattern in self.date_patterns.items():
            matches = pattern.finditer(password)
            for match in matches:
                info = {
                    'format': format_name,
                    'value': match.group(),
                    'start': match.start(),
                    'end': match.end()
                }
                
                # 尝试解析年月日
                date_str = match.group()
                parsed = self._parse_date(date_str, format_name)
                if parsed:
                    info.update(parsed)
                
                date_info.append(info)
        
        return date_info
    
    def _parse_date(self, date_str, format_name):
        """解析日期字符串"""
        try:
            # 移除分隔符
            date_str_clean = re.sub(r'[-/\.]', '', date_str)
            
            if format_name == 'YYYYMMDD' and len(date_str_clean) == 8:
                return {
                    'year': int(date_str_clean[:4]),
                    'month': int(date_str_clean[4:6]),
                    'day': int(date_str_clean[6:8])
                }
            elif format_name == 'YYMMDD' and len(date_str_clean) == 6:
                year = int(date_str_clean[:2])
                year = 1900 + year if year > 50 else 2000 + year
                return {
                    'year': year,
                    'month': int(date_str_clean[2:4]),
                    'day': int(date_str_clean[4:6])
                }
            elif 'MMDDYYYY' in format_name and len(date_str_clean) == 8:
                return {
                    'month': int(date_str_clean[:2]),
                    'day': int(date_str_clean[2:4]),
                    'year': int(date_str_clean[4:8])
                }
            elif 'DDMMYYYY' in format_name and len(date_str_clean) == 8:
                return {
                    'day': int(date_str_clean[:2]),
                    'month': int(date_str_clean[2:4]),
                    'year': int(date_str_clean[4:8])
                }
        except:
            pass
        
        return None


if __name__ == '__main__':
    # 测试分析器
    test_passwords = [
        'password123',
        'qwerty',
        'asdfgh',
        '19900101',
        '2023-12-31',
        'abc123def',
        'PASSWORD',
        '123456',
        'P@ssw0rd!',
        '900101'
    ]
    
    print("测试构成元素分析器...")
    comp_analyzer = CompositionAnalyzer(test_passwords)
    comp_results = comp_analyzer.analyze()
    print(f"字符类型统计: {comp_results['char_types']}")
    
    print("\n测试键盘模式分析器...")
    kbd_analyzer = KeyboardPatternAnalyzer(test_passwords)
    kbd_results = kbd_analyzer.analyze()
    print(f"键盘模式比例: {kbd_results['keyboard_pattern_ratio']:.2f}%")
    
    print("\n测试日期模式分析器...")
    date_analyzer = DatePatternAnalyzer(test_passwords)
    date_results = date_analyzer.analyze()
    print(f"日期密码比例: {date_results['date_password_ratio']:.2f}%")

