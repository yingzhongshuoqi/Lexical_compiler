"""
LR文法处理模块
提供LR文法的表示与解析功能
"""
from typing import List, Tuple, Set, Optional
import re


class LRGrammar:
    """
    LR文法类
    """

    def __init__(self):
        self.productions: List[Tuple[str, str]] = []  # [(左部, 右部字符串), ...]
        self.start_symbol: str = ''
        self.non_terminals: Set[str] = set()
        self.terminals: Set[str] = set()

    def parse_grammar(self, grammar_str: str) -> None:
        """
        解析LR文法

        Args:
            grammar_str: 文法字符串，格式如 "(1)S->aAcBe (2)A->b (3)A->Ab (4)B->d"
        """
        # 使用正则表达式提取产生式
        pattern = r'\((\d+)\)\s*([A-Z])\s*->\s*(\S+)'
        matches = re.findall(pattern, grammar_str)

        for num, left, right in matches:
            self.productions.append((left, right))
            self.non_terminals.add(left)

        # 设置开始符号
        if self.productions:
            self.start_symbol = self.productions[0][0]

        # 识别终结符
        for left, right in self.productions:
            for char in right:
                if char.islower():
                    self.terminals.add(char)

    def get_production(self, index: int) -> Optional[Tuple[str, str]]:
        """
        获取指定编号的产生式（1-indexed）

        Args:
            index: 产生式编号（从1开始）

        Returns:
            (左部, 右部) 元组
        """
        if 1 <= index <= len(self.productions):
            return self.productions[index - 1]
        return None

    def get_production_length(self, index: int) -> int:
        """
        获取产生式右部的长度（1-indexed）

        Args:
            index: 产生式编号（从1开始）

        Returns:
            右部长度
        """
        if 1 <= index <= len(self.productions):
            return len(self.productions[index - 1][1])
        return 0

    def display(self) -> str:
        """
        显示文法信息

        Returns:
            格式化的文法信息字符串
        """
        lines = []
        lines.append("=" * 40)
        lines.append("  LR文法 G[S]")
        lines.append("=" * 40)
        lines.append("产生式:")
        for i, (left, right) in enumerate(self.productions, 1):
            lines.append(f"  ({i}) {left} -> {right}")
        lines.append(f"非终结符: {{{', '.join(sorted(self.non_terminals))}}}")
        lines.append(f"终结符:   {{{', '.join(sorted(self.terminals))}}}")
        lines.append("=" * 40)
        return '\n'.join(lines)
