"""
配置文件
"""
import os

# 项目根目录
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 数据目录
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')

# 输出目录
OUTPUT_DIR = os.path.join(PROJECT_ROOT, 'output')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 可视化输出目录
VIS_DIR = os.path.join(OUTPUT_DIR, 'visualizations')
os.makedirs(VIS_DIR, exist_ok=True)

# 字典输出目录
DICT_DIR = os.path.join(OUTPUT_DIR, 'dictionaries')
os.makedirs(DICT_DIR, exist_ok=True)

# 数据文件路径
YAHOO_FILE = os.path.join(DATA_DIR, 'plaintxt_yahoo.txt')
CSDN_FILE = os.path.join(DATA_DIR, 'www.csdn.net.sql')

# 英文字典文件(用于识别英文单词)
# 可以从网上下载常用英文单词列表
ENGLISH_WORDS_URL = "https://raw.githubusercontent.com/dwyl/english-words/master/words_alpha.txt"

# 分析参数
TOP_N = 10  # Top N 统计
MIN_PASSWORD_LENGTH = 1  # 最小密码长度
MAX_PASSWORD_LENGTH = 50  # 最大密码长度

# 键盘布局(用于检测键盘密码)
KEYBOARD_LAYOUTS = {
    'qwerty': [
        'qwertyuiop',
        'asdfghjkl',
        'zxcvbnm',
        '1234567890'
    ],
    'numeric_keypad': [
        '789',
        '456',
        '123',
        '0'
    ]
}

# 日期格式正则表达式
DATE_PATTERNS = [
    r'\d{8}',           # 19900101
    r'\d{4}[-/]\d{2}[-/]\d{2}',  # 1990-01-01, 1990/01/02
    r'\d{2}[-/]\d{2}[-/]\d{4}',  # 01-01-1990, 01/01/1990
    r'\d{2}[-/]\d{2}[-/]\d{2}',  # 90-01-01, 90/01/01
    r'\d{6}',           # 900101
]

