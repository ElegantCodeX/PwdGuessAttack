"""
主程序
密码分析和口令猜测攻击系统
"""
import argparse
import json
import os
from datetime import datetime

from data_loader import load_passwords
from password_analyzer import CompositionAnalyzer, KeyboardPatternAnalyzer, DatePatternAnalyzer
from pinyin_analyzer import PinyinAnalyzer
from english_word_analyzer import EnglishWordAnalyzer
from visualizer import PasswordVisualizer
from password_guesser import PasswordGuesser
from config import OUTPUT_DIR


def save_analysis_results(results, filename='analysis_results.json'):
    """
    保存分析结果到JSON文件
    
    Args:
        results: 分析结果字典
        filename: 文件名
    """
    output_path = os.path.join(OUTPUT_DIR, filename)
    
    # 转换Counter对象为可序列化的格式
    def convert_counters(obj):
        if hasattr(obj, 'most_common'):
            return dict(obj)
        elif isinstance(obj, dict):
            return {k: convert_counters(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [convert_counters(item) for item in obj]
        else:
            return obj
    
    serializable_results = convert_counters(results)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(serializable_results, f, ensure_ascii=False, indent=2)
    
    print(f"\n分析结果已保存到: {output_path}")


def print_summary(results):
    """打印分析摘要"""
    print("\n" + "="*80)
    print("密码分析摘要")
    print("="*80)
    
    if 'total_passwords' in results:
        print(f"\n总密码数: {results['total_passwords']:,}")
    
    if 'composition' in results:
        print("\n【构成分析】")
        comp = results['composition']['char_types']
        print(f"  - 纯数字: {comp['digits_only']:.2f}%")
        print(f"  - 纯字母: {comp['letters_only']:.2f}%")
        print(f"  - 字母数字混合: {comp['alphanumeric']:.2f}%")
        print(f"  - 含特殊字符: {comp['with_special']:.2f}%")
        
        print(f"\n  Top 5 结构模式:")
        for pattern, count in results['composition']['structure_patterns'].most_common(5):
            pattern_desc = pattern.replace('L', '字母').replace('D', '数字').replace('S', '符号')
            print(f"    {pattern} ({pattern_desc}): {count:,} 次")
    
    if 'keyboard' in results:
        print("\n【键盘模式分析】")
        print(f"  - 键盘模式密码占比: {results['keyboard']['keyboard_pattern_ratio']:.2f}%")
        print(f"  Top 5 键盘序列:")
        for seq, count in results['keyboard']['common_sequences'].most_common(5):
            print(f"    {seq}: {count:,} 次")
    
    if 'date' in results:
        print("\n【日期密码分析】")
        print(f"  - 日期密码占比: {results['date']['date_password_ratio']:.2f}%")
        print(f"  Top 5 日期格式:")
        for fmt, count in results['date']['date_formats'].most_common(5):
            print(f"    {fmt}: {count:,} 次")
    
    if 'pinyin' in results:
        print("\n【拼音分析】")
        print(f"  - 拼音密码占比: {results['pinyin']['pinyin_password_ratio']:.2f}%")
        print(f"  Top 10 拼音:")
        for pinyin, count in results['pinyin']['top_pinyins']:
            print(f"    {pinyin}: {count:,} 次")
    
    if 'words' in results:
        print("\n【英文单词分析】")
        print(f"  - 英文单词密码占比: {results['words']['word_password_ratio']:.2f}%")
        print(f"  Top 10 英文单词:")
        for word, count in results['words']['top_words']:
            print(f"    {word}: {count:,} 次")
    
    print("\n" + "="*80)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='密码分析和口令猜测攻击系统')
    parser.add_argument('--source', type=str, default='yahoo', 
                       choices=['yahoo', 'csdn', 'both'],
                       help='数据源 (默认: yahoo)')
    parser.add_argument('--limit', type=int, default=10000,
                       help='加载的密码数量限制 (默认: 10000, 0表示全部)')
    parser.add_argument('--dict-size', type=int, default=50000,
                       help='生成的字典大小 (默认: 50000)')
    parser.add_argument('--skip-analysis', action='store_true',
                       help='跳过分析阶段')
    parser.add_argument('--skip-visualization', action='store_true',
                       help='跳过可视化')
    parser.add_argument('--skip-dict-generation', action='store_true',
                       help='跳过字典生成')
    
    args = parser.parse_args()
    
    print("="*80)
    print("密码分析和口令猜测攻击系统")
    print("="*80)
    print(f"\n启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"数据源: {args.source}")
    print(f"密码数量限制: {args.limit if args.limit > 0 else '全部'}")
    
    # 1. 加载数据
    print("\n" + "-"*80)
    print("步骤 1: 加载密码数据")
    print("-"*80)
    
    limit = None if args.limit <= 0 else args.limit
    passwords = load_passwords(source=args.source, limit=limit)
    
    if not passwords:
        print("错误: 未能加载任何密码数据!")
        return
    
    print(f"\n成功加载 {len(passwords)} 个密码")
    
    # 存储所有分析结果
    all_results = {
        'total_passwords': len(passwords),
        'source': args.source,
        'timestamp': datetime.now().isoformat()
    }
    
    if not args.skip_analysis:
        # 2. 密码构成分析
        print("\n" + "-"*80)
        print("步骤 2: 密码构成元素分析")
        print("-"*80)
        
        comp_analyzer = CompositionAnalyzer(passwords)
        comp_results = comp_analyzer.analyze()
        all_results['composition'] = comp_results
        print("[OK] 构成分析完成")
        
        # 3. 键盘模式分析
        print("\n" + "-"*80)
        print("步骤 3: 键盘密码模式分析")
        print("-"*80)
        
        kbd_analyzer = KeyboardPatternAnalyzer(passwords)
        kbd_results = kbd_analyzer.analyze()
        all_results['keyboard'] = kbd_results
        print(f"[OK] 键盘模式分析完成 (检测到 {kbd_results['pattern_count']} 个键盘模式密码)")
        
        # 4. 日期模式分析
        print("\n" + "-"*80)
        print("步骤 4: 日期密码分析")
        print("-"*80)
        
        date_analyzer = DatePatternAnalyzer(passwords)
        date_results = date_analyzer.analyze()
        all_results['date'] = date_results
        print(f"[OK] 日期模式分析完成 (检测到 {date_results['date_count']} 个日期密码)")
        
        # 5. 拼音分析
        print("\n" + "-"*80)
        print("步骤 5: 拼音使用统计分析")
        print("-"*80)
        
        pinyin_analyzer = PinyinAnalyzer(passwords)
        pinyin_results = pinyin_analyzer.analyze(top_n=10)
        all_results['pinyin'] = pinyin_results
        print(f"[OK] 拼音分析完成 (检测到 {pinyin_results['pinyin_count']} 个拼音密码)")
        
        # 6. 英文单词分析
        print("\n" + "-"*80)
        print("步骤 6: 英文单词使用统计分析")
        print("-"*80)
        
        word_analyzer = EnglishWordAnalyzer(passwords)
        word_results = word_analyzer.analyze(top_n=10)
        all_results['words'] = word_results
        print(f"[OK] 英文单词分析完成 (检测到 {word_results['word_count']} 个含单词密码)")
        
        # 保存分析结果
        save_analysis_results(all_results)
        
        # 打印摘要
        print_summary(all_results)
    
    if not args.skip_visualization:
        # 7. 可视化
        print("\n" + "-"*80)
        print("步骤 7: 生成可视化图表")
        print("-"*80)
        
        visualizer = PasswordVisualizer()
        
        if 'composition' in all_results:
            visualizer.visualize_composition(all_results['composition'])
        
        if 'keyboard' in all_results:
            visualizer.visualize_keyboard_patterns(all_results['keyboard'])
        
        if 'date' in all_results:
            visualizer.visualize_date_patterns(all_results['date'])
        
        if 'pinyin' in all_results:
            visualizer.visualize_pinyin(all_results['pinyin'])
        
        if 'words' in all_results:
            visualizer.visualize_english_words(all_results['words'])
        
        # 生成总结报告
        visualizer.create_summary_report(all_results)
        
        print("\n[OK] 所有可视化图表已生成")
    
    if not args.skip_dict_generation:
        # 8. 生成口令字典
        print("\n" + "-"*80)
        print("步骤 8: 生成口令字典")
        print("-"*80)
        
        guesser = PasswordGuesser(all_results)
        
        # 生成常规字典
        dictionary = guesser.generate_dictionary(dict_size=args.dict_size)
        guesser.save_dictionary(dictionary, filename='password_dictionary.txt')
        
        # 生成基于分析的高质量字典
        guesser.save_analysis_based_dictionary(top_n=10000)
        
        print("\n[OK] 口令字典生成完成")
    
    # 完成
    print("\n" + "="*80)
    print("所有任务完成!")
    print(f"完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"输出目录: {OUTPUT_DIR}")
    print("="*80)


if __name__ == '__main__':
    main()

