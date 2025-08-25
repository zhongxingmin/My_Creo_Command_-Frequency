import os
import glob
from datetime import datetime
import matplotlib
import matplotlib.pyplot as plt
from collections import Counter
import numpy as np

matplotlib.rc("font", family='Microsoft YaHei')


def extract_command_lines(trail_folder='trail', output_file='command_lines.txt'):
    """
    从trail文件夹的所有.txt和.txt.x文件中提取包含"~ Command"的行

    参数:
    trail_folder: 要搜索的文件夹路径
    output_file: 输出文件名
    """
    # 确保report文件夹存在
    report_dir = 'report'
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)
        print(f"已创建文件夹: {report_dir}")

    # 修改输出文件路径
    output_file = os.path.join(report_dir, output_file)

    # 确保文件夹存在
    if not os.path.exists(trail_folder):
        print(f"错误：文件夹 '{trail_folder}' 不存在")
        return False

    # 使用glob查找所有.txt和.txt.x文件（包括子文件夹）
    patterns = [
        os.path.join(trail_folder, '**', '*.txt.*')
    ]

    file_paths = []
    for pattern in patterns:
        file_paths.extend(glob.glob(pattern, recursive=True))

    if not file_paths:
        print(f"在 '{trail_folder}' 及其子文件夹中未找到任何.txt或.txt.x文件")
        return False

    print(f"找到 {len(file_paths)} 个文本文件")

    # 存储所有匹配的行
    command_lines = []
    total_matched_lines = 0

    # 处理每个文件
    for file_path in file_paths:
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                lines = file.readlines()

            file_matched_count = 0
            for line_num, line in enumerate(lines, 1):
                if line.strip().startswith('~ Command'):
                    # 去掉行首尾空白字符
                    stripped_line = line.strip()
                    # 移除开头的"~ Command "字符串
                    content = stripped_line.replace('~ Command ', '', 1)
                    # 移除字符串前后的反引号（`）
                    content = content.strip('`')
                    # 格式化输出处理后的行内容，并添加换行符
                    formatted_line = f"{content}\n"
                    command_lines.append(formatted_line)
                    file_matched_count += 1
                    total_matched_lines += 1

            if file_matched_count > 0:
                print(f"从 {os.path.basename(file_path)} 提取了 {file_matched_count} 行")

        except UnicodeDecodeError:
            print(f"跳过文件（编码问题）: {file_path}")
        except Exception as e:
            print(f"处理文件 {file_path} 时出错: {e}")

    # 写入输出文件
    if command_lines:
        try:
            with open(output_file, 'w', encoding='utf-8') as out_file:
                out_file.writelines(command_lines)
            print(f"\n成功！已提取 {total_matched_lines} 行到文件: {output_file}")
            return True

        except Exception as e:
            print(f"写入输出文件时出错: {e}")
            return False
    else:
        print("未找到任何包含 '~ Command' 的行")
        return False


def extract_file_times(trail_folder='trail', output_file='usage_records.txt'):
    """
    从trail文件夹的所有tail文件中提取"Start date&time"和文件最后修改时间

    参数:
    trail_folder: 要搜索的文件夹路径
    output_file: 输出文件名
    """
    # 确保report文件夹存在
    report_dir = 'report'
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)
        print(f"已创建文件夹: {report_dir}")

    # 修改输出文件路径
    output_file = os.path.join(report_dir, output_file)

    # 确保文件夹存在
    if not os.path.exists(trail_folder):
        print(f"错误：文件夹 '{trail_folder}' 不存在")
        return False

    # 使用glob查找所有.txt和.txt.x文件（包括子文件夹）
    patterns = [
        os.path.join(trail_folder, '**', '*.txt.*')
    ]

    file_paths = []
    for pattern in patterns:
        file_paths.extend(glob.glob(pattern, recursive=True))

    if not file_paths:
        print(f"在 '{trail_folder}' 及其子文件夹中未找到任何.txt或.txt.x文件")
        return False

    print(f"找到 {len(file_paths)} 个文本文件")

    # 存储所有时间信息
    time_records = []
    total_processed_files = 0

    # 处理每个文件
    for file_path in file_paths:
        try:
            # 获取文件最后修改时间
            mod_time = datetime.fromtimestamp(os.path.getmtime(file_path))

            # 读取文件内容查找Start date&time
            start_time = None
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                for line in file:
                    # 修改匹配条件，考虑以!开头的情况
                    if line.strip().startswith('!	Start date&time'):
                        try:
                            # 提取时间字符串并转换为datetime对象
                            time_str = line.split(':', 1)[1].strip()
                            start_time = datetime.strptime(time_str, '%Y/%m/%d %H:%M:%S')
                        except (ValueError, IndexError):
                            continue
                        break

            if start_time:
                duration = mod_time - start_time
                time_records.append({
                    'file_path': file_path,
                    'start_time': start_time,
                    'mod_time': mod_time,
                    'duration': duration
                })
                total_processed_files += 1

        except UnicodeDecodeError:
            print(f"跳过文件（编码问题）: {file_path}")
        except Exception as e:
            print(f"处理文件 {file_path} 时出错: {e}")

    # 写入输出文件
    if time_records:
        try:
            with open(output_file, 'w', encoding='utf-8') as out_file:
                # 写入文件头信息
                out_file.write(f"# 文件时间记录报告\n")
                out_file.write(f"# 源文件夹: {os.path.abspath(trail_folder)}\n")
                out_file.write(f"# 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                out_file.write(f"# 处理文件数: {total_processed_files}\n")
                out_file.write("# 格式说明：文件名 | 开始时间 | 最后修改时间 | 使用时长\n")
                out_file.write("#" + "=" * 60 + "\n\n")

                # 写入每个文件的时间记录（单行格式）
                for record in time_records:
                    # 只使用文件名，不包含路径
                    filename = os.path.basename(record['file_path'])
                    out_file.write(f"{filename} | "
                                   f"{record['start_time'].strftime('%Y/%m/%d %H:%M:%S')} | "
                                   f"{record['mod_time'].strftime('%Y/%m/%d %H:%M:%S')} | "
                                   f"{record['duration']}\n")

            print(f"\n成功！已记录 {total_processed_files} 个文件的时间信息到: {output_file}")
            return True

        except Exception as e:
            print(f"写入输出文件时出错: {e}")
            return False
    else:
        print("未找到任何包含有效时间信息的文件")
        return False


def analyze_daily_usage(input_file='usage_records.txt', output_file='time_report.txt'):
    """
    分析usage_records.txt文件，统计每天的使用次数和时间，并生成报告和图表

    参数:
    input_file: 输入文件名
    output_file: 输出报告文件名
    """
    # 确保report文件夹存在
    report_dir = 'report'
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)
        print(f"已创建文件夹: {report_dir}")

    # 修改输入和输出文件路径
    input_file = os.path.join(report_dir, input_file)
    output_file = os.path.join(report_dir, output_file)

    if not os.path.exists(input_file):
        print(f"错误：文件 '{input_file}' 不存在")
        return False

    # 读取并解析usage_records.txt
    daily_usage = {}
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            # 跳过文件头
            lines = [line.strip() for line in f.readlines() if not line.startswith('#') and '|' in line]

            for line in lines:
                parts = [p.strip() for p in line.split('|')]
                if len(parts) >= 4:
                    start_time = datetime.strptime(parts[1], '%Y/%m/%d %H:%M:%S')
                    duration = parts[3]

                    # 提取日期部分作为键
                    date_key = start_time.strftime('%Y/%m/%d')

                    # 计算使用时长（小时）
                    duration_parts = duration.split(':')
                    duration_hours = float(duration_parts[0]) + float(duration_parts[1]) / 60 + float(
                        duration_parts[2]) / 3600

                    if date_key not in daily_usage:
                        daily_usage[date_key] = {
                            'count': 0,
                            'total_hours': 0.0,
                            'sessions': []  # 存储每次使用时长
                        }

                    daily_usage[date_key]['count'] += 1
                    daily_usage[date_key]['total_hours'] += duration_hours
                    daily_usage[date_key]['sessions'].append(duration_hours)

    except Exception as e:
        print(f"读取文件时出错: {e}")
        return False

    # 按日期排序（降序）
    sorted_usage = sorted(daily_usage.items(), key=lambda x: x[0], reverse=True)

    # 计算总体统计信息
    total_days = len(sorted_usage)
    total_sessions = sum(data['count'] for _, data in sorted_usage)
    total_hours = sum(data['total_hours'] for _, data in sorted_usage)

    # 生成报告
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("# 每日使用统计报告\n")
            f.write(f"# 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("#" + "=" * 60 + "\n\n")

            # 写入总体统计信息
            f.write("总体统计:\n")
            f.write(f"总天数: {total_days}\n")
            f.write(f"总使用次数: {total_sessions}\n")
            f.write(f"总使用时长: {total_hours:.2f} 小时\n")
            f.write(f"平均每天使用次数: {total_sessions / total_days:.2f}\n")
            f.write(f"平均每天使用时长: {total_hours / total_days:.2f} 小时\n")
            f.write("\n" + "=" * 60 + "\n\n")

            # 写入每日详细统计
            f.write("每日详细统计:\n")
            f.write(f"{'日期':<12} {'使用次数':<8} {'平均使用时长(小时)':<20} {'总使用时长(小时)':<15}\n")
            f.write("-" * 70 + "\n")

            for date, data in sorted_usage:
                avg_session_hours = data['total_hours'] / data['count'] if data['count'] > 0 else 0
                f.write(f"{date:<12} {data['count']:<8} {avg_session_hours:<20.2f} {data['total_hours']:<15.2f}\n")

        print(f"\n成功！已生成每日使用统计报告到: {output_file}")

        # 生成图表
        plot_daily_usage(sorted_usage)

        return True

    except Exception as e:
        print(f"写入报告时出错: {e}")
        return False


def plot_daily_usage(daily_usage_data):
    """生成每日使用统计图表"""
    if not daily_usage_data:
        return

    # 确保report文件夹存在
    report_dir = 'report'
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)
        print(f"已创建文件夹: {report_dir}")

    dates = [item[0] for item in daily_usage_data]
    counts = [item[1]['count'] for item in daily_usage_data]
    hours = [item[1]['total_hours'] for item in daily_usage_data]
    avg_hours = [item[1]['total_hours'] / item[1]['count'] if item[1]['count'] > 0 else 0 for item in daily_usage_data]

    # 创建图表
    plt.figure(figsize=(15, 10))

    # 使用次数柱状图
    plt.subplot(2, 2, 1)
    plt.bar(dates, counts, color='skyblue')
    plt.title('每日使用次数')
    plt.xlabel('日期')
    plt.ylabel('次数')
    plt.xticks(rotation=45)

    # 使用时长柱状图
    plt.subplot(2, 2, 2)
    plt.bar(dates, hours, color='lightcoral')
    plt.title('每日总使用时长（小时）')
    plt.xlabel('日期')
    plt.ylabel('时长')
    plt.xticks(rotation=45)

    # 平均使用时长柱状图
    plt.subplot(2, 2, 3)
    plt.bar(dates, avg_hours, color='lightgreen')
    plt.title('每日平均使用时长（小时）')
    plt.xlabel('日期')
    plt.ylabel('时长')
    plt.xticks(rotation=45)

    # 综合趋势图
    plt.subplot(2, 2, 4)
    plt.plot(dates, counts, 'b-', label='使用次数')
    plt.plot(dates, hours, 'r-', label='使用时长')
    plt.plot(dates, avg_hours, 'g-', label='平均时长')
    plt.title('使用趋势')
    plt.xlabel('日期')
    plt.ylabel('数值')
    plt.xticks(rotation=45)
    plt.legend()

    plt.tight_layout()
    # 修改图表保存路径
    chart_path = os.path.join(report_dir, 'daily_usage_statistics.png')
    plt.savefig(chart_path, dpi=300, bbox_inches='tight')
    print(f"图表已保存为: {chart_path}")
    plt.close()


def analyze_commands(filename='command_lines.txt'):
    # 确保report文件夹存在
    report_dir = 'report'
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)
        print(f"已创建文件夹: {report_dir}")

    # 修改输入文件路径
    filename = os.path.join(report_dir, filename)

    # 读取文件内容
    with open(filename, 'r', encoding='utf-8') as file:
        commands = file.read().splitlines()

    # 统计每个命令的出现次数
    command_counter = Counter(commands)

    # 按出现次数降序排序
    sorted_commands = sorted(command_counter.items(), key=lambda x: x[1], reverse=True)

    # 生成分析报告并保存到txt文件
    generate_analysis_report(commands, sorted_commands)

    return commands, sorted_commands


def generate_analysis_report(commands, sorted_commands):
    total_commands = len(commands)
    unique_commands = len(sorted_commands)

    # 准备分析报告内容
    report_lines = []
    report_lines.append("=" * 60)
    report_lines.append("命令使用统计分析报告")
    report_lines.append("=" * 60)
    report_lines.append(f"# 提取时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    report_lines.append(f"总命令执行次数: {total_commands}")
    report_lines.append(f"唯一命令数量: {unique_commands}")
    report_lines.append(f"平均每个命令使用次数: {total_commands / unique_commands:.2f}")
    report_lines.append(f"最常用命令: '{sorted_commands[0][0]}' ({sorted_commands[0][1]} 次)")
    report_lines.append(f"最不常用命令: '{sorted_commands[-1][0]}' ({sorted_commands[-1][1]} 次)")
    report_lines.append("")
    report_lines.append("命令频次详细排名:")
    report_lines.append("-" * 60)
    report_lines.append(f"{'排名':<4} {'命令名称':<45} {'出现次数':<8} {'占比':<8}")
    report_lines.append("-" * 60)

    for i, (command, count) in enumerate(sorted_commands, 1):
        percentage = (count / total_commands) * 100
        report_lines.append(f"{i:<4} {command:<45} {count:<8} {percentage:>6.2f}%")

    # 添加统计摘要
    report_lines.append("")
    report_lines.append("统计摘要:")
    report_lines.append("-" * 60)

    # 前10名命令的累计占比
    top_10_percentage = sum(count for _, count in sorted_commands[:10]) / total_commands * 100
    report_lines.append(f"前10名命令累计占比: {top_10_percentage:.2f}%")

    # 命令使用集中度（前20%命令的占比）
    top_20_percent_count = int(unique_commands * 0.2)
    if top_20_percent_count > 0:
        top_20_commands = sorted_commands[:top_20_percent_count]
        top_20_percentage = sum(count for _, count in top_20_commands) / total_commands * 100
        report_lines.append(f"前20%命令({top_20_percent_count}个)累计占比: {top_20_percentage:.2f}%")

    # 保存报告到文件
    output_filename = os.path.join('report', "command_analysis_report.txt")
    with open(output_filename, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))

    print(f"分析报告已保存到: {output_filename}")


def plot_command_frequency(commands, sorted_commands, top_n=15):
    # 确保report文件夹存在
    report_dir = 'report'
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)
        print(f"已创建文件夹: {report_dir}")

    # 准备数据
    command_names = [cmd[0] for cmd in sorted_commands[:top_n]]
    frequencies = [cmd[1] for cmd in sorted_commands[:top_n]]

    # 创建图表
    plt.figure(figsize=(14, 10))

    # 水平条形图
    plt.subplot(2, 1, 1)
    y_pos = np.arange(len(command_names))
    bars = plt.barh(y_pos, frequencies, color='skyblue')
    plt.yticks(y_pos, command_names, fontsize=9)
    plt.xlabel('出现次数', fontsize=12)
    plt.title('命令出现频次排名 (前{}名)'.format(top_n), fontsize=14)
    plt.gca().invert_yaxis()  # 反转y轴使最高频次在顶部

    # 在条形图上添加数值标签
    for i, bar in enumerate(bars):
        width = bar.get_width()
        plt.text(width + 0.1, bar.get_y() + bar.get_height() / 2,
                 f'{width}', ha='left', va='center', fontsize=8)

    # 饼图 (显示前8名，其他归为"其他")
    plt.subplot(2, 1, 2)
    if len(sorted_commands) > 8:
        top_8 = sorted_commands[:8]
        other_count = sum(freq for _, freq in sorted_commands[8:])
        pie_labels = [cmd[0] for cmd in top_8] + ['其他']
        pie_values = [freq for _, freq in top_8] + [other_count]
    else:
        pie_labels = [cmd[0] for cmd in sorted_commands]
        pie_values = [freq for _, freq in sorted_commands]

    plt.pie(pie_values, labels=pie_labels, autopct='%1.1f%%', startangle=90)
    plt.axis('equal')
    plt.title('命令分布比例', fontsize=14)

    plt.tight_layout()
    # 修改图表保存路径
    chart_path = os.path.join(report_dir, 'command_frequency_analysis.png')
    plt.savefig(chart_path, dpi=300, bbox_inches='tight')
    print(f"图表已保存为: {chart_path}")
    plt.close()


def print_statistics(commands, sorted_commands):
    total_commands = len(commands)
    unique_commands = len(sorted_commands)

    print("=" * 50)
    print("命令使用统计摘要")
    print("=" * 50)
    print(f"总命令执行次数: {total_commands}")
    print(f"唯一命令数量: {unique_commands}")
    print(f"最常用命令: '{sorted_commands[0][0]}' ({sorted_commands[0][1]} 次)")
    print(f"最不常用命令: '{sorted_commands[-1][0]}' ({sorted_commands[-1][1]} 次)")
    print("\n前5名命令:")
    print("-" * 50)

    for i, (command, count) in enumerate(sorted_commands[:5], 1):
        percentage = (count / total_commands) * 100
        print(f"{i}. {command:<40} {count:>4} 次 ({percentage:>5.1f}%)")



if __name__ == "__main__":
    # 第一步：记录文件时间信息
    print("\n开始记录文件时间信息...")
    time_success = extract_file_times('trail')
    if time_success:
        print("\n时间信息记录完成！")
    else:
        print("\n时间信息记录失败或未找到匹配内容")

    # 第二步：分析每日使用情况
    print("\n开始分析每日使用情况...")
    usage_success = analyze_daily_usage('usage_records.txt', 'time_report.txt')  # 修改这里，传入正确的文件名
    if usage_success:
        print("\n每日使用分析完成！")
    else:
        print("\n每日使用分析失败")

    # 第三步：基本提取命令行
    print("\n基本提取开始...")
    success = extract_command_lines('trail', 'all_commands.txt')

    if success:
        print("\n基本提取完成！")
    else:
        print("\n基本提取失败或未找到匹配内容")

    # 显示结果统计
    if os.path.exists('report/all_commands.txt'):
        with open('report/all_commands.txt', 'r', encoding='utf-8') as f:
            lines = f.readlines()
            command_lines = [line for line in lines if line.strip()]
            print(f"\n最终结果: 提取了 {len(command_lines)} 个命令行")

    # 第四步：命令分析
    print("\n开始命令分析...")
    all_commands, sorted_commands = analyze_commands('all_commands.txt')
    # 输出简要统计信息到控制台
    print_statistics(all_commands, sorted_commands)
    # 生成图表
    plot_command_frequency(all_commands, sorted_commands)

    print("\n分析完成！请查看report文件夹中的文件：")
    print("- usage_records.txt (使用记录)")
    print("- time_report.txt (时间统计报告)")
    print("- daily_usage_statistics.png (每日使用统计图表)")
    print("- all_commands.txt (命令行记录)")
    print("- command_analysis_report.txt (命令分析报告)")
    print("- command_frequency_analysis.png (命令频次图表)")
