"""
可视化模块
将分析结果进行可视化展示
"""
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from matplotlib import rcParams
import os
from config import VIS_DIR

# 设置字体为英文
plt.rcParams['font.family'] = 'Arial'
plt.rcParams['axes.unicode_minus'] = False

# 设置seaborn样式
sns.set_style("whitegrid")
sns.set_palette("husl")


class PasswordVisualizer:
    """密码分析可视化器"""
    
    def __init__(self, output_dir=VIS_DIR):
        """
        初始化可视化器
        
        Args:
            output_dir: 输出目录
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def visualize_composition(self, composition_results):
        """
        可视化密码构成分析结果
        
        Args:
            composition_results: 构成分析结果
        """
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Password Composition Analysis', fontsize=20, fontweight='bold')
        
        # 1. 长度分布
        ax1 = axes[0, 0]
        lengths = sorted(composition_results['length_distribution'].items())
        if lengths:
            x_vals = [l[0] for l in lengths[:30]]  # 只显示前30个长度
            y_vals = [l[1] for l in lengths[:30]]
            ax1.bar(x_vals, y_vals, color='skyblue', edgecolor='navy', alpha=0.7)
            ax1.set_xlabel('Password Length', fontsize=12)
            ax1.set_ylabel('Count', fontsize=12)
            ax1.set_title('Password Length Distribution', fontsize=14, fontweight='bold')
            ax1.grid(axis='y', alpha=0.3)
        
        # 2. 字符类型分布
        ax2 = axes[0, 1]
        char_types = composition_results['char_types']
        type_names = ['Digits Only', 'Letters Only', 'Lowercase Only', 'Uppercase Only', 
                     'Mixed Case', 'Alphanumeric', 'With Special']
        type_keys = ['digits_only', 'letters_only', 'lowercase_only', 'uppercase_only', 
                     'mixed_case', 'alphanumeric', 'with_special']
        values = [char_types[k] for k in type_keys]
        
        colors = sns.color_palette("husl", len(type_names))
        bars = ax2.barh(type_names, values, color=colors, edgecolor='black', alpha=0.8)
        ax2.set_xlabel('Percentage (%)', fontsize=12)
        ax2.set_title('Character Type Distribution', fontsize=14, fontweight='bold')
        ax2.grid(axis='x', alpha=0.3)
        
        # 添加数值标签
        for i, bar in enumerate(bars):
            width = bar.get_width()
            ax2.text(width, bar.get_y() + bar.get_height()/2, 
                    f'{width:.1f}%', ha='left', va='center', fontsize=10)
        
        # 3. Top 20 字符频率
        ax3 = axes[1, 0]
        top_chars = composition_results['char_frequency'].most_common(20)
        if top_chars:
            chars = [c[0] for c in top_chars]
            freqs = [c[1] for c in top_chars]
            ax3.bar(range(len(chars)), freqs, color='lightcoral', edgecolor='darkred', alpha=0.7)
            ax3.set_xticks(range(len(chars)))
            ax3.set_xticklabels(chars, fontsize=10)
            ax3.set_xlabel('Character', fontsize=12)
            ax3.set_ylabel('Frequency', fontsize=12)
            ax3.set_title('Top 20 Most Common Characters', fontsize=14, fontweight='bold')
            ax3.grid(axis='y', alpha=0.3)
        
        # 4. Top 15 结构模式
        ax4 = axes[1, 1]
        top_patterns = composition_results['structure_patterns'].most_common(15)
        if top_patterns:
            patterns = [p[0] for p in top_patterns]
            counts = [p[1] for p in top_patterns]
            
            # 为模式添加说明
            pattern_labels = []
            for p in patterns:
                label = p.replace('L', 'Letter').replace('D', 'Digit').replace('S', 'Symbol')
                pattern_labels.append(f"{p}\n({label})")
            
            colors = sns.color_palette("Set2", len(patterns))
            bars = ax4.barh(range(len(patterns)), counts, color=colors, edgecolor='black', alpha=0.8)
            ax4.set_yticks(range(len(patterns)))
            ax4.set_yticklabels(pattern_labels, fontsize=9)
            ax4.set_xlabel('Count', fontsize=12)
            ax4.set_title('Top 15 Password Structure Patterns', fontsize=14, fontweight='bold')
            ax4.grid(axis='x', alpha=0.3)
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, 'composition_analysis.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Saved composition analysis chart: {output_path}")
        plt.close()
    
    def visualize_keyboard_patterns(self, keyboard_results):
        """
        可视化键盘密码模式分析结果
        
        Args:
            keyboard_results: 键盘模式分析结果
        """
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))
        fig.suptitle('Keyboard Pattern Analysis', fontsize=20, fontweight='bold')
        
        # 1. 键盘模式占比
        ax1 = axes[0]
        ratio = keyboard_results['keyboard_pattern_ratio']
        sizes = [ratio, 100 - ratio]
        labels = [f'Keyboard Pattern\n{ratio:.2f}%', f'Non-Keyboard\n{100-ratio:.2f}%']
        colors = ['#ff9999', '#66b3ff']
        explode = (0.1, 0)
        
        ax1.pie(sizes, explode=explode, labels=labels, colors=colors,
                autopct='%1.1f%%', shadow=True, startangle=90, textprops={'fontsize': 12})
        ax1.set_title('Keyboard Pattern Ratio', fontsize=14, fontweight='bold')
        
        # 2. Top 15 常见键盘序列
        ax2 = axes[1]
        top_sequences = keyboard_results['common_sequences'].most_common(15)
        if top_sequences:
            seqs = [s[0] for s in top_sequences]
            counts = [s[1] for s in top_sequences]
            
            colors = sns.color_palette("coolwarm", len(seqs))
            bars = ax2.barh(range(len(seqs)), counts, color=colors, edgecolor='black', alpha=0.8)
            ax2.set_yticks(range(len(seqs)))
            ax2.set_yticklabels(seqs, fontsize=11, family='monospace')
            ax2.set_xlabel('Frequency', fontsize=12)
            ax2.set_title('Top 15 Common Keyboard Sequences', fontsize=14, fontweight='bold')
            ax2.grid(axis='x', alpha=0.3)
            
            # 添加数值标签
            for i, bar in enumerate(bars):
                width = bar.get_width()
                ax2.text(width, bar.get_y() + bar.get_height()/2,
                        f' {int(width)}', ha='left', va='center', fontsize=10)
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, 'keyboard_patterns.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Saved keyboard pattern chart: {output_path}")
        plt.close()
    
    def visualize_date_patterns(self, date_results):
        """
        可视化日期密码分析结果
        
        Args:
            date_results: 日期模式分析结果
        """
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Date Pattern Analysis', fontsize=20, fontweight='bold')
        
        # 1. 日期密码占比
        ax1 = axes[0, 0]
        ratio = date_results['date_password_ratio']
        sizes = [ratio, 100 - ratio]
        labels = [f'Date Pattern\n{ratio:.2f}%', f'Non-Date\n{100-ratio:.2f}%']
        colors = ['#ffcc99', '#99ccff']
        explode = (0.1, 0)
        
        ax1.pie(sizes, explode=explode, labels=labels, colors=colors,
                autopct='%1.1f%%', shadow=True, startangle=90, textprops={'fontsize': 12})
        ax1.set_title('Date Password Ratio', fontsize=14, fontweight='bold')
        
        # 2. 日期格式分布
        ax2 = axes[0, 1]
        format_counts = date_results['date_formats'].most_common(10)
        if format_counts:
            formats = [f[0] for f in format_counts]
            counts = [f[1] for f in format_counts]
            
            colors = sns.color_palette("Spectral", len(formats))
            bars = ax2.bar(range(len(formats)), counts, color=colors, edgecolor='black', alpha=0.8)
            ax2.set_xticks(range(len(formats)))
            ax2.set_xticklabels(formats, rotation=45, ha='right', fontsize=10)
            ax2.set_ylabel('Count', fontsize=12)
            ax2.set_title('Date Format Distribution', fontsize=14, fontweight='bold')
            ax2.grid(axis='y', alpha=0.3)
            
            # 添加数值标签
            for bar in bars:
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height,
                        f'{int(height)}', ha='center', va='bottom', fontsize=9)
        
        # 3. 日期位置分布
        ax3 = axes[1, 0]
        positions = date_results['date_positions']
        pos_names = ['Date Only', 'Start', 'End', 'Middle']
        pos_keys = ['only', 'start', 'end', 'middle']
        pos_values = [positions[k] for k in pos_keys]
        
        colors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4']
        bars = ax3.bar(pos_names, pos_values, color=colors, edgecolor='black', alpha=0.8)
        ax3.set_ylabel('Count', fontsize=12)
        ax3.set_title('Date Position in Password', fontsize=14, fontweight='bold')
        ax3.grid(axis='y', alpha=0.3)
        
        # 添加数值标签
        for bar in bars:
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}', ha='center', va='bottom', fontsize=10)
        
        # 4. 年份分布 (Top 15)
        ax4 = axes[1, 1]
        top_years = date_results['years'].most_common(15)
        if top_years:
            years = [str(y[0]) for y in top_years]
            counts = [y[1] for y in top_years]
            
            colors = sns.color_palette("viridis", len(years))
            bars = ax4.bar(range(len(years)), counts, color=colors, edgecolor='black', alpha=0.8)
            ax4.set_xticks(range(len(years)))
            ax4.set_xticklabels(years, rotation=45, ha='right', fontsize=10)
            ax4.set_ylabel('Count', fontsize=12)
            ax4.set_title('Top 15 Common Years', fontsize=14, fontweight='bold')
            ax4.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, 'date_patterns.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Saved date pattern chart: {output_path}")
        plt.close()
    
    def visualize_pinyin(self, pinyin_results):
        """
        可视化拼音分析结果
        
        Args:
            pinyin_results: 拼音分析结果
        """
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Pinyin Usage Analysis', fontsize=20, fontweight='bold')
        
        # 1. 拼音密码占比
        ax1 = axes[0, 0]
        ratio = pinyin_results['pinyin_password_ratio']
        sizes = [ratio, 100 - ratio]
        labels = [f'With Pinyin\n{ratio:.2f}%', f'Without Pinyin\n{100-ratio:.2f}%']
        colors = ['#ffd700', '#87ceeb']
        explode = (0.1, 0)
        
        ax1.pie(sizes, explode=explode, labels=labels, colors=colors,
                autopct='%1.1f%%', shadow=True, startangle=90, textprops={'fontsize': 12})
        ax1.set_title('Pinyin Password Ratio', fontsize=14, fontweight='bold')
        
        # 2. Top 10 拼音
        ax2 = axes[0, 1]
        top_pinyins = pinyin_results['top_pinyins']
        if top_pinyins:
            pinyins = [p[0] for p in top_pinyins]
            counts = [p[1] for p in top_pinyins]
            
            colors = sns.color_palette("rocket", len(pinyins))
            bars = ax2.barh(range(len(pinyins)), counts, color=colors, edgecolor='black', alpha=0.8)
            ax2.set_yticks(range(len(pinyins)))
            ax2.set_yticklabels(pinyins, fontsize=11, family='monospace')
            ax2.set_xlabel('Frequency', fontsize=12)
            ax2.set_title('Top 10 Common Pinyin', fontsize=14, fontweight='bold')
            ax2.grid(axis='x', alpha=0.3)
            
            # 添加数值标签
            for i, bar in enumerate(bars):
                width = bar.get_width()
                ax2.text(width, bar.get_y() + bar.get_height()/2,
                        f' {int(width)}', ha='left', va='center', fontsize=10)
        
        # 3. 拼音大小写分布
        ax3 = axes[1, 0]
        case_stats = pinyin_results['case_stats']
        case_names = ['Lowercase', 'Uppercase', 'Titlecase', 'Mixedcase']
        case_keys = ['lowercase', 'uppercase', 'titlecase', 'mixedcase']
        case_values = [case_stats[k] for k in case_keys]
        
        colors = ['#98d8c8', '#f7b2bd', '#b4a7d6', '#ffe156']
        bars = ax3.bar(case_names, case_values, color=colors, edgecolor='black', alpha=0.8)
        ax3.set_ylabel('Count', fontsize=12)
        ax3.set_title('Pinyin Case Distribution', fontsize=14, fontweight='bold')
        ax3.grid(axis='y', alpha=0.3)
        
        # 添加数值标签
        for bar in bars:
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}', ha='center', va='bottom', fontsize=10)
        
        # 4. 拼音位置分布
        ax4 = axes[1, 1]
        positions = pinyin_results['pinyin_positions']
        pos_names = ['Pinyin Only', 'Start', 'End', 'Middle']
        pos_keys = ['only', 'start', 'end', 'middle']
        pos_values = [positions[k] for k in pos_keys]
        
        colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12']
        explode = (0.05, 0, 0, 0)
        
        ax4.pie(pos_values, explode=explode, labels=pos_names, colors=colors,
                autopct=lambda pct: f'{pct:.1f}%\n({int(pct/100*sum(pos_values))})',
                shadow=True, startangle=90, textprops={'fontsize': 10})
        ax4.set_title('Pinyin Position in Password', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, 'pinyin_analysis.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Saved pinyin analysis chart: {output_path}")
        plt.close()
    
    def visualize_english_words(self, word_results):
        """
        可视化英文单词分析结果
        
        Args:
            word_results: 英文单词分析结果
        """
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('English Word Usage Analysis', fontsize=20, fontweight='bold')
        
        # 1. 英文单词密码占比
        ax1 = axes[0, 0]
        ratio = word_results['word_password_ratio']
        sizes = [ratio, 100 - ratio]
        labels = [f'With Words\n{ratio:.2f}%', f'Without Words\n{100-ratio:.2f}%']
        colors = ['#90ee90', '#ffa07a']
        explode = (0.1, 0)
        
        ax1.pie(sizes, explode=explode, labels=labels, colors=colors,
                autopct='%1.1f%%', shadow=True, startangle=90, textprops={'fontsize': 12})
        ax1.set_title('English Word Password Ratio', fontsize=14, fontweight='bold')
        
        # 2. Top 10 英文单词
        ax2 = axes[0, 1]
        top_words = word_results['top_words']
        if top_words:
            words = [w[0] for w in top_words]
            counts = [w[1] for w in top_words]
            
            colors = sns.color_palette("mako", len(words))
            bars = ax2.barh(range(len(words)), counts, color=colors, edgecolor='black', alpha=0.8)
            ax2.set_yticks(range(len(words)))
            ax2.set_yticklabels(words, fontsize=11, family='monospace')
            ax2.set_xlabel('Frequency', fontsize=12)
            ax2.set_title('Top 10 Common English Words', fontsize=14, fontweight='bold')
            ax2.grid(axis='x', alpha=0.3)
            
            # 添加数值标签
            for i, bar in enumerate(bars):
                width = bar.get_width()
                ax2.text(width, bar.get_y() + bar.get_height()/2,
                        f' {int(width)}', ha='left', va='center', fontsize=10)
        
        # 3. 单词大小写分布
        ax3 = axes[1, 0]
        case_stats = word_results['case_stats']
        case_names = ['Lowercase', 'Uppercase', 'Titlecase', 'Mixedcase']
        case_keys = ['lowercase', 'uppercase', 'titlecase', 'mixedcase']
        case_values = [case_stats[k] for k in case_keys]
        
        colors = ['#a8e6cf', '#ff8b94', '#ffd3b6', '#ffaaa5']
        bars = ax3.bar(case_names, case_values, color=colors, edgecolor='black', alpha=0.8)
        ax3.set_ylabel('Count', fontsize=12)
        ax3.set_title('Word Case Distribution', fontsize=14, fontweight='bold')
        ax3.grid(axis='y', alpha=0.3)
        
        # 添加数值标签
        for bar in bars:
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}', ha='center', va='bottom', fontsize=10)
        
        # 4. 单词位置分布
        ax4 = axes[1, 1]
        positions = word_results['word_positions']
        pos_names = ['Word Only', 'Start', 'End', 'Middle']
        pos_keys = ['only', 'start', 'end', 'middle']
        pos_values = [positions[k] for k in pos_keys]
        
        colors = ['#667eea', '#764ba2', '#f093fb', '#4facfe']
        explode = (0.05, 0, 0, 0)
        
        ax4.pie(pos_values, explode=explode, labels=pos_names, colors=colors,
                autopct=lambda pct: f'{pct:.1f}%\n({int(pct/100*sum(pos_values))})',
                shadow=True, startangle=90, textprops={'fontsize': 10})
        ax4.set_title('Word Position in Password', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, 'english_words_analysis.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Saved English word analysis chart: {output_path}")
        plt.close()
    
    def create_summary_report(self, all_results):
        """
        创建总结性报告图表
        
        Args:
            all_results: 所有分析结果的字典
        """
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Password Analysis Summary Report', fontsize=20, fontweight='bold')
        
        # 1. 各类型密码占比总览
        ax1 = axes[0, 0]
        categories = []
        ratios = []
        
        if 'composition' in all_results:
            comp = all_results['composition']['char_types']
            categories.extend(['Digits Only', 'Letters Only', 'Alphanumeric', 'With Special'])
            ratios.extend([comp['digits_only'], comp['letters_only'], 
                          comp['alphanumeric'], comp['with_special']])
        
        if categories:
            colors = sns.color_palette("Set3", len(categories))
            bars = ax1.barh(categories, ratios, color=colors, edgecolor='black', alpha=0.8)
            ax1.set_xlabel('Percentage (%)', fontsize=12)
            ax1.set_title('Password Type Distribution Overview', fontsize=14, fontweight='bold')
            ax1.grid(axis='x', alpha=0.3)
            
            for i, bar in enumerate(bars):
                width = bar.get_width()
                ax1.text(width, bar.get_y() + bar.get_height()/2,
                        f' {width:.1f}%', ha='left', va='center', fontsize=10)
        
        # 2. 特殊模式密码占比
        ax2 = axes[0, 1]
        pattern_names = []
        pattern_ratios = []
        
        if 'keyboard' in all_results:
            pattern_names.append('Keyboard')
            pattern_ratios.append(all_results['keyboard']['keyboard_pattern_ratio'])
        
        if 'date' in all_results:
            pattern_names.append('Date')
            pattern_ratios.append(all_results['date']['date_password_ratio'])
        
        if 'pinyin' in all_results:
            pattern_names.append('Pinyin')
            pattern_ratios.append(all_results['pinyin']['pinyin_password_ratio'])
        
        if 'words' in all_results:
            pattern_names.append('Words')
            pattern_ratios.append(all_results['words']['word_password_ratio'])
        
        if pattern_names:
            colors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4']
            bars = ax2.bar(pattern_names, pattern_ratios, color=colors, edgecolor='black', alpha=0.8)
            ax2.set_ylabel('Percentage (%)', fontsize=12)
            ax2.set_title('Special Pattern Password Ratio', fontsize=14, fontweight='bold')
            ax2.grid(axis='y', alpha=0.3)
            
            for bar in bars:
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height,
                        f'{height:.1f}%', ha='center', va='bottom', fontsize=10)
        
        # 3. 密码长度分布 (如果有数据)
        ax3 = axes[1, 0]
        if 'composition' in all_results:
            length_dist = all_results['composition']['length_distribution']
            lengths = sorted(length_dist.items())[:25]  # 前25个长度
            if lengths:
                x_vals = [l[0] for l in lengths]
                y_vals = [l[1] for l in lengths]
                ax3.plot(x_vals, y_vals, marker='o', linewidth=2, markersize=6, color='#e74c3c')
                ax3.fill_between(x_vals, y_vals, alpha=0.3, color='#e74c3c')
                ax3.set_xlabel('Password Length', fontsize=12)
                ax3.set_ylabel('Count', fontsize=12)
                ax3.set_title('Password Length Distribution Curve', fontsize=14, fontweight='bold')
                ax3.grid(True, alpha=0.3)
        
        # 4. 统计摘要
        ax4 = axes[1, 1]
        ax4.axis('off')
        
        summary_text = "Password Analysis Summary\n" + "="*40 + "\n\n"
        
        if 'total_passwords' in all_results:
            summary_text += f"Total Passwords: {all_results['total_passwords']:,}\n\n"
        
        if 'composition' in all_results:
            comp = all_results['composition']['char_types']
            summary_text += "Composition Analysis:\n"
            summary_text += f"  * Digits Only: {comp['digits_only']:.1f}%\n"
            summary_text += f"  * Letters Only: {comp['letters_only']:.1f}%\n"
            summary_text += f"  * Alphanumeric: {comp['alphanumeric']:.1f}%\n"
            summary_text += f"  * With Special: {comp['with_special']:.1f}%\n\n"
        
        if 'keyboard' in all_results:
            summary_text += f"Keyboard Pattern: {all_results['keyboard']['keyboard_pattern_ratio']:.2f}%\n"
        
        if 'date' in all_results:
            summary_text += f"Date Password: {all_results['date']['date_password_ratio']:.2f}%\n"
        
        if 'pinyin' in all_results:
            summary_text += f"Pinyin Password: {all_results['pinyin']['pinyin_password_ratio']:.2f}%\n"
        
        if 'words' in all_results:
            summary_text += f"English Words: {all_results['words']['word_password_ratio']:.2f}%\n"
        
        ax4.text(0.1, 0.9, summary_text, transform=ax4.transAxes,
                fontsize=11, verticalalignment='top', family='monospace',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, 'summary_report.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Saved summary report: {output_path}")
        plt.close()


if __name__ == '__main__':
    print("可视化模块已加载")

