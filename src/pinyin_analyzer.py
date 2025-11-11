"""
拼音分析模块
识别和统计密码中的拼音使用情况
"""
import re
from collections import Counter
from tqdm import tqdm
from pypinyin import pinyin, Style


class PinyinAnalyzer:
    """拼音分析器"""
    
    def __init__(self, passwords):
        """
        初始化拼音分析器
        
        Args:
            passwords: 密码列表
        """
        self.passwords = passwords
        self.total_count = len(passwords)
        
        # 常用拼音列表 (简化版，包含最常用的拼音)
        self.common_pinyins = self._load_common_pinyins()
    
    def _load_common_pinyins(self):
        """加载常用拼音列表"""
        # 这是一个简化的常用拼音列表
        # 包含所有可能的汉语拼音组合
        initials = ['b', 'p', 'm', 'f', 'd', 't', 'n', 'l', 'g', 'k', 'h', 
                   'j', 'q', 'x', 'zh', 'ch', 'sh', 'r', 'z', 'c', 's', 'y', 'w']
        finals = ['a', 'o', 'e', 'i', 'u', 'v', 'ai', 'ei', 'ui', 'ao', 'ou', 
                 'iu', 'ie', 'ue', 've', 'er', 'an', 'en', 'in', 'un', 'vn',
                 'ang', 'eng', 'ing', 'ong', 'ia', 'ua', 'uo', 'iao', 'ian',
                 'uan', 'van', 'iang', 'uang', 'iong', 'uai']
        
        pinyins = set()
        
        # 单独的韵母
        pinyins.update(finals)
        
        # 声母+韵母组合
        for initial in initials:
            for final in finals:
                # 检查组合是否合法 (简化版)
                combination = initial + final
                if len(combination) <= 6:  # 拼音通常不超过6个字母
                    pinyins.add(combination)
        
        # 添加一些常见的姓名拼音
        common_names = [
            'zhang', 'wang', 'li', 'zhao', 'chen', 'liu', 'yang', 'huang', 
            'zhou', 'wu', 'xu', 'sun', 'ma', 'zhu', 'hu', 'guo', 'he', 'gao',
            'lin', 'luo', 'zheng', 'liang', 'xie', 'song', 'tang', 'han', 'deng',
            'feng', 'cao', 'peng', 'zeng', 'xiao', 'tian', 'dong', 'pan', 'yuan',
            'cai', 'jiang', 'yu', 'du', 'ye', 'cheng', 'wei', 'ren', 'qian',
            'xiaoming', 'xiaohua', 'xiaogang', 'xiaoli', 'xiaofang',
            'ming', 'hua', 'fang', 'gang', 'lei', 'jun', 'jie', 'qiang',
            'yong', 'tao', 'hong', 'kai', 'ying', 'xia', 'mei', 'yan'
        ]
        pinyins.update(common_names)
        
        return pinyins
    
    def analyze(self, top_n=10):
        """
        分析拼音使用情况
        
        Args:
            top_n: 返回前N个最常用的拼音
        
        Returns:
            dict: 拼音分析结果
        """
        results = {
            'pinyin_passwords': [],
            'pinyin_segments': Counter(),
            'pinyin_count': 0,
            'case_stats': {
                'lowercase': 0,
                'uppercase': 0,
                'titlecase': 0,
                'mixedcase': 0
            },
            'pinyin_lengths': Counter(),
            'pinyin_positions': {'start': 0, 'middle': 0, 'end': 0, 'only': 0},
        }
        
        print("分析拼音使用情况...")
        for pwd in tqdm(self.passwords):
            # 只分析包含字母的密码
            if not any(c.isalpha() for c in pwd):
                continue
            
            # 提取拼音片段
            pinyin_info = self._extract_pinyin(pwd)
            
            if pinyin_info['segments']:
                results['pinyin_passwords'].append({
                    'password': pwd,
                    'pinyin_info': pinyin_info
                })
                results['pinyin_count'] += 1
                
                for segment in pinyin_info['segments']:
                    # 统计拼音片段 (转为小写)
                    results['pinyin_segments'][segment['text'].lower()] += 1
                    
                    # 统计长度
                    results['pinyin_lengths'][len(segment['text'])] += 1
                    
                    # 统计大小写
                    text = segment['text']
                    if text.islower():
                        results['case_stats']['lowercase'] += 1
                    elif text.isupper():
                        results['case_stats']['uppercase'] += 1
                    elif text[0].isupper() and text[1:].islower():
                        results['case_stats']['titlecase'] += 1
                    else:
                        results['case_stats']['mixedcase'] += 1
                    
                    # 统计位置
                    if segment['start'] == 0 and segment['end'] == len(pwd):
                        results['pinyin_positions']['only'] += 1
                    elif segment['start'] == 0:
                        results['pinyin_positions']['start'] += 1
                    elif segment['end'] == len(pwd):
                        results['pinyin_positions']['end'] += 1
                    else:
                        results['pinyin_positions']['middle'] += 1
        
        # 获取Top N
        results['top_pinyins'] = results['pinyin_segments'].most_common(top_n)
        results['pinyin_password_ratio'] = (results['pinyin_count'] / self.total_count) * 100
        
        return results
    
    def _extract_pinyin(self, password):
        """
        从密码中提取拼音片段
        
        Args:
            password: 密码字符串
        
        Returns:
            dict: 包含拼音片段信息的字典
        """
        segments = []
        
        # 提取所有字母序列
        letter_sequences = re.finditer(r'[a-zA-Z]+', password)
        
        for match in letter_sequences:
            seq = match.group()
            seq_lower = seq.lower()
            
            # 尝试匹配拼音
            pinyin_matches = self._find_pinyin_in_sequence(seq_lower)
            
            if pinyin_matches:
                for py_match in pinyin_matches:
                    segments.append({
                        'text': seq[py_match['start']:py_match['end']],
                        'pinyin': py_match['pinyin'],
                        'start': match.start() + py_match['start'],
                        'end': match.start() + py_match['end']
                    })
        
        return {
            'segments': segments,
            'count': len(segments)
        }
    
    def _find_pinyin_in_sequence(self, sequence):
        """
        在字母序列中查找拼音
        使用贪婪匹配和回溯策略
        """
        matches = []
        i = 0
        
        while i < len(sequence):
            # 尝试从当前位置匹配最长的拼音
            matched = False
            
            # 从长到短尝试匹配
            for length in range(min(6, len(sequence) - i), 1, -1):
                substr = sequence[i:i+length]
                
                if substr in self.common_pinyins:
                    matches.append({
                        'pinyin': substr,
                        'start': i,
                        'end': i + length
                    })
                    i += length
                    matched = True
                    break
            
            if not matched:
                i += 1
        
        # 只有当匹配的拼音覆盖了序列的大部分时才认为是拼音密码
        if matches:
            total_matched = sum(m['end'] - m['start'] for m in matches)
            if total_matched >= len(sequence) * 0.6:  # 至少60%是拼音
                return matches
        
        return []
    
    def is_chinese_name_pinyin(self, text):
        """
        判断是否为中文姓名的拼音
        
        Args:
            text: 文本字符串
        
        Returns:
            bool: 是否为姓名拼音
        """
        text_lower = text.lower()
        
        # 常见姓氏拼音
        common_surnames = [
            'zhang', 'wang', 'li', 'zhao', 'chen', 'liu', 'yang', 'huang',
            'zhou', 'wu', 'xu', 'sun', 'ma', 'zhu', 'hu', 'guo', 'he', 'gao'
        ]
        
        # 检查是否以常见姓氏开头
        for surname in common_surnames:
            if text_lower.startswith(surname):
                return True
        
        # 检查是否包含"xiao"(小)这样的前缀
        if text_lower.startswith('xiao') and len(text_lower) > 5:
            return True
        
        return False


if __name__ == '__main__':
    # 测试拼音分析器
    test_passwords = [
        'zhangsan123',
        'xiaoming',
        'wanglei888',
        'lihua2023',
        'password',
        'abc123',
        'woaini520',
        'ZHANGWEI',
        'XiaoHua',
        'zhangsanfeng'
    ]
    
    print("测试拼音分析器...")
    analyzer = PinyinAnalyzer(test_passwords)
    results = analyzer.analyze(top_n=5)
    
    print(f"\n拼音密码比例: {results['pinyin_password_ratio']:.2f}%")
    print(f"Top 5 拼音: {results['top_pinyins']}")
    print(f"大小写统计: {results['case_stats']}")

