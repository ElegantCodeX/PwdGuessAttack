"""
英文单词分析模块
识别和统计密码中的英文单词使用情况
"""
import re
from collections import Counter
from tqdm import tqdm
import os


class EnglishWordAnalyzer:
    """英文单词分析器"""
    
    def __init__(self, passwords):
        """
        初始化英文单词分析器
        
        Args:
            passwords: 密码列表
        """
        self.passwords = passwords
        self.total_count = len(passwords)
        
        # 加载英文单词词典
        self.word_dict = self._load_word_dictionary()
    
    def _load_word_dictionary(self):
        """加载英文单词词典"""
        # 内置常用英文单词列表
        common_words = set([
            # 常见密码单词
            'password', 'admin', 'root', 'user', 'guest', 'test', 'demo',
            'welcome', 'login', 'master', 'super', 'access', 'secret', 'private',
            
            # 常见名词
            'love', 'life', 'world', 'friend', 'family', 'home', 'work', 'time',
            'people', 'year', 'day', 'night', 'morning', 'evening', 'summer',
            'winter', 'spring', 'autumn', 'fall', 'baby', 'angel', 'dream',
            'heart', 'soul', 'smile', 'happy', 'lucky', 'star', 'moon', 'sun',
            'sky', 'ocean', 'river', 'mountain', 'flower', 'rose', 'tree',
            
            # 常见动词
            'make', 'take', 'come', 'give', 'find', 'tell', 'work', 'call',
            'try', 'ask', 'need', 'feel', 'become', 'leave', 'put', 'mean',
            'keep', 'let', 'begin', 'seem', 'help', 'talk', 'turn', 'start',
            'show', 'hear', 'play', 'run', 'move', 'live', 'believe', 'bring',
            'happen', 'write', 'provide', 'sit', 'stand', 'lose', 'pay', 'meet',
            
            # 常见形容词
            'good', 'new', 'first', 'last', 'long', 'great', 'little', 'own',
            'other', 'old', 'right', 'big', 'high', 'different', 'small', 'large',
            'next', 'early', 'young', 'important', 'few', 'public', 'bad', 'same',
            'able', 'beautiful', 'nice', 'cool', 'hot', 'cold', 'warm', 'dark',
            'light', 'easy', 'hard', 'fast', 'slow', 'strong', 'weak', 'free',
            
            # 数字单词
            'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten',
            'zero', 'hundred', 'thousand', 'million',
            
            # 颜色
            'red', 'blue', 'green', 'yellow', 'black', 'white', 'orange', 'purple',
            'pink', 'brown', 'gray', 'grey', 'silver', 'gold',
            
            # 动物
            'dog', 'cat', 'bird', 'fish', 'horse', 'lion', 'tiger', 'bear',
            'wolf', 'fox', 'rabbit', 'mouse', 'dragon', 'snake', 'monkey',
            
            # 常见名字
            'john', 'michael', 'david', 'james', 'robert', 'william', 'richard',
            'thomas', 'charles', 'daniel', 'matthew', 'anthony', 'donald', 'mark',
            'mary', 'jennifer', 'linda', 'susan', 'jessica', 'sarah', 'karen',
            'nancy', 'betty', 'lisa', 'margaret', 'sandra', 'ashley', 'kimberly',
            
            # 其他常见词
            'fuck', 'shit', 'damn', 'hell', 'sexy', 'killer', 'death', 'blood',
            'fire', 'ice', 'thunder', 'lightning', 'shadow', 'ghost', 'magic',
            'power', 'energy', 'force', 'king', 'queen', 'prince', 'princess',
            'god', 'lord', 'devil', 'heaven', 'paradise', 'hero', 'warrior',
            'knight', 'samurai', 'ninja', 'pirate', 'treasure', 'gold', 'silver',
            'diamond', 'crystal', 'jewel', 'money', 'cash', 'dollar',
            
            # 科技相关
            'computer', 'internet', 'email', 'phone', 'mobile', 'game', 'play',
            'music', 'video', 'photo', 'picture', 'movie', 'film', 'camera',
            'facebook', 'twitter', 'google', 'apple', 'microsoft', 'windows',
            'linux', 'android', 'iphone', 'ipad', 'macbook',
        ])
        
        print(f"加载了 {len(common_words)} 个常用英文单词")
        return common_words
    
    def analyze(self, top_n=10):
        """
        分析英文单词使用情况
        
        Args:
            top_n: 返回前N个最常用的单词
        
        Returns:
            dict: 英文单词分析结果
        """
        results = {
            'word_passwords': [],
            'words': Counter(),
            'word_count': 0,
            'case_stats': {
                'lowercase': 0,
                'uppercase': 0,
                'titlecase': 0,
                'mixedcase': 0
            },
            'word_lengths': Counter(),
            'word_positions': {'start': 0, 'middle': 0, 'end': 0, 'only': 0},
            'multi_word_count': 0,
        }
        
        print("分析英文单词使用情况...")
        for pwd in tqdm(self.passwords):
            # 只分析包含字母的密码
            if not any(c.isalpha() for c in pwd):
                continue
            
            # 提取英文单词
            word_info = self._extract_words(pwd)
            
            if word_info['words']:
                results['word_passwords'].append({
                    'password': pwd,
                    'word_info': word_info
                })
                results['word_count'] += 1
                
                if len(word_info['words']) > 1:
                    results['multi_word_count'] += 1
                
                for word_item in word_info['words']:
                    word = word_item['word']
                    original = word_item['original']
                    
                    # 统计单词 (转为小写)
                    results['words'][word.lower()] += 1
                    
                    # 统计长度
                    results['word_lengths'][len(word)] += 1
                    
                    # 统计大小写
                    if original.islower():
                        results['case_stats']['lowercase'] += 1
                    elif original.isupper():
                        results['case_stats']['uppercase'] += 1
                    elif len(original) > 1 and original[0].isupper() and original[1:].islower():
                        results['case_stats']['titlecase'] += 1
                    else:
                        results['case_stats']['mixedcase'] += 1
                    
                    # 统计位置
                    if word_item['start'] == 0 and word_item['end'] == len(pwd):
                        results['word_positions']['only'] += 1
                    elif word_item['start'] == 0:
                        results['word_positions']['start'] += 1
                    elif word_item['end'] == len(pwd):
                        results['word_positions']['end'] += 1
                    else:
                        results['word_positions']['middle'] += 1
        
        # 获取Top N
        results['top_words'] = results['words'].most_common(top_n)
        results['word_password_ratio'] = (results['word_count'] / self.total_count) * 100
        results['multi_word_ratio'] = (results['multi_word_count'] / results['word_count'] * 100) if results['word_count'] > 0 else 0
        
        return results
    
    def _extract_words(self, password):
        """
        从密码中提取英文单词
        
        Args:
            password: 密码字符串
        
        Returns:
            dict: 包含单词信息的字典
        """
        words = []
        
        # 提取所有字母序列
        letter_sequences = list(re.finditer(r'[a-zA-Z]+', password))
        
        for match in letter_sequences:
            seq = match.group()
            seq_lower = seq.lower()
            
            # 直接匹配整个序列
            if seq_lower in self.word_dict:
                words.append({
                    'word': seq_lower,
                    'original': seq,
                    'start': match.start(),
                    'end': match.end()
                })
            else:
                # 尝试分割成多个单词
                split_words = self._split_into_words(seq_lower, match.start())
                words.extend(split_words)
        
        return {
            'words': words,
            'count': len(words)
        }
    
    def _split_into_words(self, sequence, offset):
        """
        将字母序列分割成单词
        使用动态规划方法
        """
        n = len(sequence)
        
        # dp[i] 表示 sequence[:i] 是否可以分割成单词
        dp = [False] * (n + 1)
        dp[0] = True
        
        # parent[i] 记录分割点
        parent = [-1] * (n + 1)
        
        for i in range(1, n + 1):
            for j in range(i):
                if dp[j] and sequence[j:i] in self.word_dict:
                    dp[i] = True
                    parent[i] = j
                    break
        
        # 如果可以完全分割，回溯找出所有单词
        if dp[n]:
            words = []
            pos = n
            while pos > 0:
                start = parent[pos]
                word = sequence[start:pos]
                words.insert(0, {
                    'word': word,
                    'original': word,  # 这里简化处理
                    'start': offset + start,
                    'end': offset + pos
                })
                pos = start
            return words
        
        # 如果不能完全分割，尝试找最长的单词
        longest_word = None
        longest_len = 0
        
        for i in range(n):
            for j in range(i + 1, n + 1):
                word = sequence[i:j]
                if word in self.word_dict and len(word) > longest_len:
                    longest_word = {
                        'word': word,
                        'original': word,
                        'start': offset + i,
                        'end': offset + j
                    }
                    longest_len = len(word)
        
        if longest_word and longest_len >= 3:  # 至少3个字母
            return [longest_word]
        
        return []


if __name__ == '__main__':
    # 测试英文单词分析器
    test_passwords = [
        'password123',
        'iloveyou',
        'welcome',
        'admin888',
        'dragonfire',
        'SUPERMAN',
        'abc123',
        'HelloWorld',
        'password',
        'letmein',
        'monkey123',
        'sunshine'
    ]
    
    print("测试英文单词分析器...")
    analyzer = EnglishWordAnalyzer(test_passwords)
    results = analyzer.analyze(top_n=5)
    
    print(f"\n英文单词密码比例: {results['word_password_ratio']:.2f}%")
    print(f"Top 5 单词: {results['top_words']}")
    print(f"大小写统计: {results['case_stats']}")
    print(f"多单词组合比例: {results['multi_word_ratio']:.2f}%")

