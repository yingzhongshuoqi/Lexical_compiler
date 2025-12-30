"""
格式化输出工具模块
提供表格、集合、产生式的格式化输出功能
"""
from typing import List, Set, Dict, Any


def format_table(headers: List[str], rows: List[List[str]], title: str = '') -> str:
    """
    格式化输出表格

    Args:
        headers: 表头列表
        rows: 数据行列表
        title: 表格标题

    Returns:
        格式化后的表格字符串
    """
    # 计算每列的最大宽度
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            if i < len(col_widths):
                col_widths[i] = max(col_widths[i], len(str(cell)))

    # 构建分隔线
    separator = '+' + '+'.join('-' * (w + 2) for w in col_widths) + '+'

    lines = []

    # 添加标题
    if title:
        lines.append(f"{'=' * 40}")
        lines.append(f"  {title}")
        lines.append(f"{'=' * 40}")

    # 添加表头
    lines.append(separator)
    header_line = '|' + '|'.join(f' {h:^{col_widths[i]}} ' for i, h in enumerate(headers)) + '|'
    lines.append(header_line)
    lines.append(separator)

    # 添加数据行
    for row in rows:
        row_cells = []
        for i, cell in enumerate(row):
            if i < len(col_widths):
                row_cells.append(f' {str(cell):^{col_widths[i]}} ')
        lines.append('|' + '|'.join(row_cells) + '|')
        lines.append(separator)

    return '\n'.join(lines)


def format_set(name: str, items: Set[str]) -> str:
    """
    格式化输出集合

    Args:
        name: 集合名称
        items: 集合元素

    Returns:
        格式化后的集合字符串
    """
    sorted_items = sorted(items, key=lambda x: (x == 'ε', x))
    return f"{name:12} = {{ {', '.join(sorted_items)} }}"


def format_production(index: int, left: str, right: List[str]) -> str:
    """
    格式化输出产生式

    Args:
        index: 产生式编号
        left: 产生式左部
        right: 产生式右部符号列表

    Returns:
        格式化后的产生式字符串
    """
    right_str = ''.join(right) if right else 'ε'
    return f"({index}) {left} -> {right_str}"


def format_analysis_table(headers: List[str], rows: List[List[str]],
                          title: str = '', left_align_first: bool = True) -> str:
    """
    格式化输出分析表格（用于分析步骤展示）

    Args:
        headers: 表头列表
        rows: 数据行列表
        title: 表格标题
        left_align_first: 第一列是否左对齐

    Returns:
        格式化后的表格字符串
    """
    # 计算每列的最大宽度
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            if i < len(col_widths):
                col_widths[i] = max(col_widths[i], len(str(cell)))

    # 确保最小宽度
    col_widths = [max(w, 6) for w in col_widths]

    # 构建分隔线
    separator = '+' + '+'.join('-' * (w + 2) for w in col_widths) + '+'

    lines = []

    # 添加标题
    if title:
        lines.append(title)

    # 添加表头
    lines.append(separator)
    header_line = '|' + '|'.join(f' {h:^{col_widths[i]}} ' for i, h in enumerate(headers)) + '|'
    lines.append(header_line)
    lines.append(separator)

    # 添加数据行
    for row in rows:
        row_cells = []
        for i, cell in enumerate(row):
            if i < len(col_widths):
                cell_str = str(cell)
                if left_align_first and i == 0:
                    row_cells.append(f' {cell_str:>{col_widths[i]}} ')
                else:
                    row_cells.append(f' {cell_str:<{col_widths[i]}} ')
        lines.append('|' + '|'.join(row_cells) + '|')

    lines.append(separator)

    return '\n'.join(lines)
