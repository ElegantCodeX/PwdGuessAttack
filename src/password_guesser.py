"""
口令猜测攻击模块
基于分析结果生成口令字典
"""
import itertools
from collections import Counter
import random
from tqdm import tqdm
import os
from config import DICT_DIR


class PasswordGuesser:
    """口令猜测器"""
    
    def __init__(self, analysis_results):
        """
        初始化口令猜测器
        
        Args:
            analysis_results: 分析结果字典
        """
        self.results = analysis_results
        self.dictionary = set()
    
    def generate_dictionary(self, dict_size=100000):
        """
        生成口令字典
        
        Args:
            dict_size: 字典大小
        
        Returns:
            list: 生成的口令列表
        """
        print(f"\n开始生成口令字典 (目标大小: {dict_size})...")
        
        strategies = [
            (self._generate_from_common_patterns, 0.20),    # 20% 常见模式
            (self._generate_from_top_words, 0.15),          # 15% 常用单词
            (self._generate_from_top_pinyin, 0.15),         # 15% 常用拼音
            (self._generate_from_dates, 0.15),              # 15% 日期
            (self._generate_from_keyboard, 0.10),           # 10% 键盘模式
            (self._generate_number_combinations, 0.10),     # 10% 数字组合
            (self._generate_mixed_patterns, 0.15),          # 15% 混合模式
        ]
        
        for strategy_func, ratio in strategies:
            target_count = int(dict_size * ratio)
            print(f"\n执行策略: {strategy_func.__name__} (目标: {target_count})")
            passwords = strategy_func(target_count)
            self.dictionary.update(passwords)
            print(f"当前字典大小: {len(self.dictionary)}")
        
        # 转换为列表并按长度和复杂度排序
        dictionary_list = list(self.dictionary)
        dictionary_list.sort(key=lambda x: (len(x), x))
        
        # 如果超过目标大小，截断
        if len(dictionary_list) > dict_size:
            dictionary_list = dictionary_list[:dict_size]
        
        print(f"\n最终字典大小: {len(dictionary_list)}")
        return dictionary_list
    
    def _generate_from_common_patterns(self, count):
        """基于常见结构模式生成密码"""
        passwords = set()
        
        if 'composition' not in self.results:
            return passwords
        
        patterns = self.results['composition']['structure_patterns'].most_common(20)
        
        for pattern, freq in patterns:
            # 根据模式生成密码
            for _ in range(count // len(patterns)):
                pwd = self._generate_from_pattern(pattern)
                if pwd:
                    passwords.add(pwd)
                    if len(passwords) >= count:
                        break
            
            if len(passwords) >= count:
                break
        
        return passwords
    
    def _generate_from_pattern(self, pattern):
        """根据结构模式生成单个密码"""
        result = ""
        
        for char_type in pattern:
            if char_type == 'D':
                # 数字
                length = random.randint(2, 4)
                result += ''.join([str(random.randint(0, 9)) for _ in range(length)])
            elif char_type == 'L':
                # 字母
                length = random.randint(3, 6)
                # 使用常见单词或拼音
                if random.random() < 0.5 and 'words' in self.results:
                    top_words = self.results['words']['top_words']
                    if top_words:
                        word = random.choice(top_words)[0]
                        result += word
                    else:
                        result += ''.join([chr(random.randint(97, 122)) for _ in range(length)])
                else:
                    result += ''.join([chr(random.randint(97, 122)) for _ in range(length)])
            elif char_type == 'S':
                # 特殊字符
                special_chars = '!@#$%^&*()_+-=[]{}|;:,.<>?'
                result += random.choice(special_chars)
        
        return result if 6 <= len(result) <= 20 else None
    
    def _generate_from_top_words(self, count):
        """基于常用英文单词生成密码"""
        passwords = set()
        
        if 'words' not in self.results:
            return passwords
        
        top_words = self.results['words']['top_words'][:20]
        
        for word, _ in top_words:
            # 原始单词
            passwords.add(word)
            passwords.add(word.capitalize())
            passwords.add(word.upper())
            
            # 单词 + 数字
            for num in ['123', '1', '2020', '2021', '2022', '2023', '888', '666', '520', '1314']:
                passwords.add(word + num)
                passwords.add(word.capitalize() + num)
                passwords.add(num + word)
            
            # 单词 + 特殊字符
            for char in ['!', '@', '#', '$', '!!', '123!', '@123']:
                passwords.add(word + char)
                passwords.add(word.capitalize() + char)
            
            # 两个单词组合
            for word2, _ in top_words[:5]:
                if word != word2:
                    passwords.add(word + word2)
                    passwords.add(word.capitalize() + word2)
            
            if len(passwords) >= count:
                break
        
        return set(list(passwords)[:count])
    
    def _generate_from_top_pinyin(self, count):
        """基于常用拼音生成密码"""
        passwords = set()
        
        if 'pinyin' not in self.results:
            return passwords
        
        top_pinyins = self.results['pinyin']['top_pinyins'][:20]
        
        for pinyin, _ in top_pinyins:
            # 原始拼音
            passwords.add(pinyin)
            passwords.add(pinyin.capitalize())
            passwords.add(pinyin.upper())
            
            # 拼音 + 数字
            for num in ['123', '520', '1314', '888', '666', '2023', '2024', '123456']:
                passwords.add(pinyin + num)
                passwords.add(pinyin.capitalize() + num)
                passwords.add(num + pinyin)
            
            # 拼音 + 特殊字符
            for char in ['!', '@', '#', '123!', '@123']:
                passwords.add(pinyin + char)
                passwords.add(pinyin.capitalize() + char)
            
            # 两个拼音组合
            for pinyin2, _ in top_pinyins[:5]:
                if pinyin != pinyin2:
                    passwords.add(pinyin + pinyin2)
                    passwords.add(pinyin.capitalize() + pinyin2)
            
            if len(passwords) >= count:
                break
        
        return set(list(passwords)[:count])
    
    def _generate_from_dates(self, count):
        """基于日期模式生成密码"""
        passwords = set()
        
        # 常见年份
        years = list(range(1980, 2025))
        months = [f"{m:02d}" for m in range(1, 13)]
        days = [f"{d:02d}" for d in range(1, 32)]
        
        # 生成各种日期格式
        for _ in range(count):
            year = random.choice(years)
            month = random.choice(months)
            day = random.choice(days)
            
            # 不同格式
            passwords.add(f"{year}{month}{day}")  # YYYYMMDD
            passwords.add(f"{year%100:02d}{month}{day}")  # YYMMDD
            passwords.add(f"{month}{day}{year}")  # MMDDYYYY
            passwords.add(f"{day}{month}{year}")  # DDMMYYYY
            passwords.add(f"{year}-{month}-{day}")  # YYYY-MM-DD
            passwords.add(f"{month}/{day}/{year}")  # MM/DD/YYYY
            
            if len(passwords) >= count:
                break
        
        # 特殊日期 + 后缀
        special_dates = ['19900101', '20000101', '19950520', '19980815']
        for date in special_dates:
            passwords.add(date)
            for suffix in ['a', '@', '!', '123', 'abc']:
                passwords.add(date + suffix)
        
        return set(list(passwords)[:count])
    
    def _generate_from_keyboard(self, count):
        """基于键盘模式生成密码"""
        passwords = set()
        
        # 键盘行
        keyboard_sequences = [
            'qwerty', 'asdfgh', 'zxcvbn', '12345', '123456', '1234567', '12345678',
            'qwertyui', 'asdfghjk', 'zxcvbnm', 'qwertyuiop', 'asdfghjkl',
            '!@#$%', '!@#$%^', '!@#$%^&*'
        ]
        
        for seq in keyboard_sequences:
            passwords.add(seq)
            passwords.add(seq.upper())
            passwords.add(seq.capitalize())
            
            # 键盘序列 + 数字
            for num in ['123', '1', '2023', '888', '!']:
                passwords.add(seq + num)
                passwords.add(num + seq)
            
            # 反向键盘序列
            passwords.add(seq[::-1])
        
        # 重复字符
        for char in 'abcdefghijklmnopqrstuvwxyz123456789':
            for length in range(6, 10):
                passwords.add(char * length)
        
        return set(list(passwords)[:count])
    
    def _generate_number_combinations(self, count):
        """生成数字组合密码"""
        passwords = set()
        
        # 常见数字序列
        common_numbers = [
            '123456', '12345678', '123456789', '1234567890',
            '111111', '000000', '666666', '888888', '999999',
            '123123', '112233', '121212', '654321',
            '520520', '131415', '88888888', '66666666'
        ]
        
        passwords.update(common_numbers)
        
        # 生成随机数字组合
        for length in [6, 7, 8, 9, 10]:
            for _ in range(count // 10):
                num = ''.join([str(random.randint(0, 9)) for _ in range(length)])
                passwords.add(num)
        
        # 重复数字
        for digit in '0123456789':
            for length in range(6, 11):
                passwords.add(digit * length)
        
        # 生日格式
        for year in range(1970, 2010):
            for month in ['01', '05', '08', '12']:
                for day in ['01', '10', '15', '20']:
                    passwords.add(f"{year}{month}{day}")
        
        return set(list(passwords)[:count])
    
    def _generate_mixed_patterns(self, count):
        """生成混合模式密码"""
        passwords = set()
        
        # 获取常用元素
        common_words = []
        common_pinyins = []
        
        if 'words' in self.results:
            common_words = [w[0] for w in self.results['words']['top_words'][:10]]
        
        if 'pinyin' in self.results:
            common_pinyins = [p[0] for p in self.results['pinyin']['top_pinyins'][:10]]
        
        elements = common_words + common_pinyins
        
        if not elements:
            elements = ['admin', 'user', 'test', 'love', 'happy', 'zhang', 'wang', 'li']
        
        # 混合组合
        numbers = ['1', '12', '123', '520', '888', '2023', '2024']
        special_chars = ['!', '@', '#', '$', '!!', '@!']
        
        for elem in elements:
            # 元素 + 数字 + 特殊字符
            for num in numbers:
                for char in special_chars:
                    passwords.add(elem + num + char)
                    passwords.add(elem.capitalize() + num + char)
                    passwords.add(char + elem + num)
            
            # 元素变换
            passwords.add(elem + elem)
            passwords.add(elem.capitalize() + elem)
            passwords.add(elem + elem.capitalize())
            
            if len(passwords) >= count:
                break
        
        # 添加一些通用弱密码
        weak_passwords = [
            'P@ssw0rd', 'P@ssword', 'Password1', 'Password123', 'Admin123',
            'Welcome1', 'Welcome123', 'Abc123456', 'Aa123456', 'Aa123456!',
            'Qwer1234', 'Qwerty123', 'Pass1234', 'Test1234', 'User1234',
            '1qaz2wsx', '1q2w3e4r', 'q1w2e3r4', 'Zxcvbnm123'
        ]
        passwords.update(weak_passwords)
        
        return set(list(passwords)[:count])
    
    def save_dictionary(self, dictionary, filename='password_dictionary.txt'):
        """
        保存字典到文件
        
        Args:
            dictionary: 密码字典列表
            filename: 文件名
        """
        output_path = os.path.join(DICT_DIR, filename)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for pwd in dictionary:
                f.write(pwd + '\n')
        
        print(f"\n密码字典已保存到: {output_path}")
        print(f"字典大小: {len(dictionary)} 个密码")
        
        # 统计信息
        print(f"\n字典统计:")
        print(f"  平均长度: {sum(len(p) for p in dictionary) / len(dictionary):.2f}")
        print(f"  最短密码: {min(len(p) for p in dictionary)}")
        print(f"  最长密码: {max(len(p) for p in dictionary)}")
        
        return output_path
    
    def save_analysis_based_dictionary(self, top_n=10000):
        """
        保存基于分析的高质量字典
        
        Args:
            top_n: 保存top N个最可能的密码
        """
        print("\n生成基于分析的高质量字典...")
        
        high_quality_passwords = []
        
        # 1. 添加实际出现过的top元素的组合
        if 'words' in self.results:
            for word, count in self.results['words']['top_words'][:50]:
                high_quality_passwords.append((word, count))
                high_quality_passwords.append((word + '123', count * 0.8))
                high_quality_passwords.append((word + '2023', count * 0.6))
        
        if 'pinyin' in self.results:
            for pinyin, count in self.results['pinyin']['top_pinyins'][:50]:
                high_quality_passwords.append((pinyin, count))
                high_quality_passwords.append((pinyin + '123', count * 0.8))
                high_quality_passwords.append((pinyin + '520', count * 0.6))
        
        # 2. 添加常见数字序列
        common_nums = ['123456', '12345678', '111111', '123456789', '000000']
        for num in common_nums:
            high_quality_passwords.append((num, 1000))
        
        # 按权重排序
        high_quality_passwords.sort(key=lambda x: x[1], reverse=True)
        
        # 去重并提取密码
        seen = set()
        final_dict = []
        for pwd, _ in high_quality_passwords:
            if pwd not in seen and 4 <= len(pwd) <= 30:
                seen.add(pwd)
                final_dict.append(pwd)
                if len(final_dict) >= top_n:
                    break
        
        # 保存
        output_path = os.path.join(DICT_DIR, 'high_quality_dictionary.txt')
        with open(output_path, 'w', encoding='utf-8') as f:
            for pwd in final_dict:
                f.write(pwd + '\n')
        
        print(f"高质量字典已保存到: {output_path}")
        print(f"字典大小: {len(final_dict)} 个密码")
        
        return output_path


if __name__ == '__main__':
    print("口令猜测模块已加载")

