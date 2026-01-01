"""
过滤2025年群聊消息并按时间排序
支持 @ 解析（只匹配白名单，并从消息中去除@部分）
"""
import json
import re
from datetime import datetime
from collections import Counter

# 2025年时间范围（北京时间 GMT+8）
YEAR_2025_START = 1735660800
YEAR_2025_END = 1767196800


def load_valid_at_names(filepath):
    """加载合法的@名字白名单"""
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return {item['name'] for item in data}


def parse_at_from_elements(elements, valid_names):
    """
    从 elements 数组中解析 @ 提及（只匹配白名单）
    并从消息中去掉@部分

    Args:
        elements: 消息元素列表
        valid_names: 合法名字集合

    Returns:
        (at_list, cleaned_text): 被@的名字列表, 清理后的文本
    """
    if not elements or not isinstance(elements, list):
        return [], ''.join(str(e) for e in elements) if elements else ''

    at_list = []
    text_parts = []
    i = 0

    while i < len(elements):
        elem = str(elements[i])

        # 情况1: 单独的 "@" 元素，后面拼接名字
        if elem == '@':
            # 收集后续元素直到遇到空格开头或下一个@
            name_parts = []
            j = i + 1
            while j < len(elements):
                next_elem = str(elements[j])
                if next_elem.startswith(' ') or next_elem == '@':
                    break
                name_parts.append(next_elem)
                j += 1

            if name_parts:
                at_name = ''.join(name_parts).strip()
                if at_name in valid_names:
                    # 匹配成功，记录并跳过（不加入text_parts）
                    at_list.append(at_name)
                    i = j
                    continue
                else:
                    # 不在白名单，保留原样
                    text_parts.append(elem)
                    for part in name_parts:
                        text_parts.append(part)
                    i = j
                    continue
            else:
                text_parts.append(elem)
                i += 1
                continue

        # 情况2: "@xxx" 整体作为一个元素
        if elem.startswith('@') and len(elem) > 1:
            at_name = elem[1:].strip()
            if at_name in valid_names:
                # 匹配成功，记录但不加入text_parts
                at_list.append(at_name)
                i += 1
                continue
            else:
                # 不在白名单，保留原样
                text_parts.append(elem)
                i += 1
                continue

        # 情况3: 普通文本，检查是否包含 @xxx
        modified_elem = elem
        for name in valid_names:
            pattern = f'@{re.escape(name)}'
            if re.search(pattern, modified_elem):
                at_list.append(name)
                # 去掉@name部分
                modified_elem = re.sub(pattern + r'\s*', '', modified_elem)

        text_parts.append(modified_elem)
        i += 1

    # 清理多余空格
    cleaned = ''.join(text_parts).strip()
    cleaned = re.sub(r'\s+', ' ', cleaned)

    return at_list, cleaned


def filter_messages_2025(input_file, output_file, valid_names_file):
    """
    过滤2025年消息并按时间排序，解析@提及
    """
    # 加载白名单
    valid_names = load_valid_at_names(valid_names_file)
    print(f"加载了 {len(valid_names)} 个合法@名字")

    # 读取原始数据
    with open(input_file, 'r', encoding='utf-8') as f:
        messages = json.load(f)

    print(f"总消息数: {len(messages)}")

    # 过滤2025年消息
    filtered = [
        msg for msg in messages
        if YEAR_2025_START <= msg.get('msgTime', 0) < YEAR_2025_END
    ]

    print(f"2025年消息数: {len(filtered)}")

    # 收集所有被@的名字
    all_at_names = []

    # 解析每条消息的@并拼接elements
    for msg in filtered:
        if 'elements' in msg:
            at_list, cleaned_text = parse_at_from_elements(msg['elements'], valid_names)
            msg['elements'] = cleaned_text
            if at_list:
                # 去重：一条消息中同一名字只计一次
                at_list_unique = list(dict.fromkeys(at_list))
                msg['atList'] = at_list_unique
                all_at_names.extend(at_list_unique)

    # 按时间排序（升序）
    filtered.sort(key=lambda x: x.get('msgTime', 0))

    # 输出统计信息
    if filtered:
        first_time = datetime.fromtimestamp(filtered[0]['msgTime'])
        last_time = datetime.fromtimestamp(filtered[-1]['msgTime'])
        print(f"时间范围: {first_time} ~ {last_time}")

    # 写入输出文件
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(filtered, f, ensure_ascii=False, indent=4)

    print(f"已保存到: {output_file}")

    # 统计
    at_counter = Counter(all_at_names)
    print(f"\n共有 {len(at_counter)} 个被@的名字，总计 {len(all_at_names)} 次")

    for name, count in at_counter.most_common():
        print(f"  {count:4d} 次  {name}")

    return filtered, at_counter
