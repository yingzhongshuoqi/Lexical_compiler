"""
LL(1)分析表模块
实现LL(1)分析表的构造和查询
"""
from typing import Dict, Set, Optional, List
from .grammar import Grammar, Production


class LL1Table:
    """
    LL(1)分析表类
    """

    def __init__(self, grammar: Grammar, select_sets: Dict[int, Set[str]]):
        """
        初始化LL(1)分析表

        Args:
            grammar: 文法对象
            select_sets: SELECT集字典
        """
        self.grammar = grammar
        self.select_sets = select_sets
        self.table: Dict[str, Dict[str, int]] = {}  # M[非终结符][终结符] = 产生式编号

    def build_table(self) -> bool:
        """
        构造LL(1)分析表

        Returns:
            是否成功构造（无冲突）
        """
        # 初始化分析表
        for nt in self.grammar.non_terminals:
            self.table[nt] = {}

        # 填充分析表
        has_conflict = False

        for i, prod in enumerate(self.grammar.productions):
            for terminal in self.select_sets[i]:
                # 跳过空串（ε不应出现在分析表中）
                if terminal == self.grammar.epsilon:
                    continue

                nt = prod.left

                # 检查是否有冲突
                if terminal in self.table[nt]:
                    has_conflict = True
                    print(f"警告：分析表冲突！M[{nt}, {terminal}] 已有值")

                self.table[nt][terminal] = i

        return not has_conflict

    def get_production(self, non_terminal: str, terminal: str) -> Optional[int]:
        """
        查询分析表

        Args:
            non_terminal: 非终结符
            terminal: 终结符

        Returns:
            产生式编号，若不存在则返回 None
        """
        if non_terminal in self.table:
            return self.table[non_terminal].get(terminal)
        return None

    def display(self) -> str:
        """
        格式化显示分析表

        Returns:
            格式化的分析表字符串
        """
        lines = []
        lines.append("=" * 60)
        lines.append("  LL(1) 分析表")
        lines.append("=" * 60)

        # 收集所有终结符（包括结束标记）
        terminals = sorted(self.grammar.terminals)
        if self.grammar.end_marker not in terminals:
            terminals.append(self.grammar.end_marker)

        # 计算列宽
        col_width = 12
        nt_width = 4

        # 构建表头
        header = f"{'':^{nt_width}}|"
        for t in terminals:
            header += f"{t:^{col_width}}|"
        lines.append("-" * len(header))
        lines.append(header)
        lines.append("-" * len(header))

        # 构建每行
        for nt in sorted(self.grammar.non_terminals):
            row = f"{nt:^{nt_width}}|"
            for t in terminals:
                prod_idx = self.get_production(nt, t)
                if prod_idx is not None:
                    prod = self.grammar.get_production(prod_idx)
                    right_str = ''.join(prod.right) if prod.right else 'ε'
                    cell = f"{prod.left}->{right_str}"
                else:
                    cell = ""
                row += f"{cell:^{col_width}}|"
            lines.append(row)

        lines.append("-" * len(header))
        lines.append("=" * 60)

        return '\n'.join(lines)
