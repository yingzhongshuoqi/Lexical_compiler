"""
文法处理模块
提供产生式和文法的表示与解析功能
"""
from typing import List, Set, Tuple, Optional
import re


class Production:
    """
    产生式类
    表示一个产生式 A -> α
    """

    def __init__(self, left: str, right: List[str]):
        """
        初始化产生式

        Args:
            left: 产生式左部（非终结符）
            right: 产生式右部（符号列表）
        """
        self.left = left
        self.right = right

    def __str__(self) -> str:
        """返回产生式的字符串表示"""
        right_str = ''.join(self.right) if self.right else 'ε'
        return f"{self.left} -> {right_str}"

    def __repr__(self) -> str:
        return self.__str__()


class Grammar:
    """
    文法类
    表示上下文无关文法 G = (VN, VT, P, S)
    """

    def __init__(self):
        self.non_terminals: Set[str] = set()  # 非终结符集合 VN
        self.terminals: Set[str] = set()      # 终结符集合 VT
        self.productions: List[Production] = []  # 产生式集合 P
        self.start_symbol: str = ''           # 开始符号 S
        self.epsilon = 'ε'                    # 空串符号
        self.end_marker = '#'                 # 结束标记

    def parse_grammar(self, grammar_str: str) -> None:
        """
        解析文法字符串

        Args:
            grammar_str: 文法字符串，格式如 "E->TE', E'->+TE'|ε, T->FT', ..."
        """
        # 按逗号分割各产生式组
        prod_groups = [p.strip() for p in grammar_str.split(',')]

        for prod_group in prod_groups:
            if not prod_group:
                continue
            # 解析单个产生式组（可能包含 | 分隔的多个候选式）
            prods = self._parse_production_group(prod_group)
            self.productions.extend(prods)

        # 设置开始符号为第一个产生式的左部
        if self.productions:
            self.start_symbol = self.productions[0].left

        # 识别终结符和非终结符
        self._identify_symbols()

    def _parse_production_group(self, prod_str: str) -> List[Production]:
        """
        解析单个产生式组

        Args:
            prod_str: 产生式字符串，格式如 "E'->+TE'|ε"

        Returns:
            产生式列表
        """
        productions = []

        # 分离左部和右部
        if '->' not in prod_str:
            return productions

        left, right = prod_str.split('->', 1)
        left = left.strip()

        # 按 | 分割多个候选式
        alternatives = right.split('|')

        for alt in alternatives:
            alt = alt.strip()
            if not alt:
                continue

            # 解析右部的符号序列
            symbols = self._parse_symbols(alt)
            productions.append(Production(left, symbols))

        return productions

    def _parse_symbols(self, symbol_str: str) -> List[str]:
        """
        解析符号串为符号列表

        Args:
            symbol_str: 符号串，如 "+TE'" 或 "(E)"

        Returns:
            符号列表
        """
        symbols = []
        i = 0

        while i < len(symbol_str):
            char = symbol_str[i]

            # 处理空串
            if char == 'ε':
                symbols.append('ε')
                i += 1
            # 处理大写字母（可能是非终结符，可能带撇号）
            elif char.isupper():
                symbol = char
                # 检查后面是否有撇号
                if i + 1 < len(symbol_str) and symbol_str[i + 1] == "'":
                    symbol += "'"
                    i += 1
                symbols.append(symbol)
                i += 1
            # 其他字符（终结符：小写字母、运算符、括号等）
            else:
                symbols.append(char)
                i += 1

        return symbols

    def _identify_symbols(self) -> None:
        """
        识别终结符和非终结符
        """
        # 所有产生式左部都是非终结符
        for prod in self.productions:
            self.non_terminals.add(prod.left)

        # 遍历右部，非终结符以外的都是终结符
        for prod in self.productions:
            for symbol in prod.right:
                if symbol not in self.non_terminals and symbol != self.epsilon:
                    self.terminals.add(symbol)

    def get_productions_for(self, non_terminal: str) -> List[Tuple[int, Production]]:
        """
        获取某非终结符的所有产生式及其编号

        Args:
            non_terminal: 非终结符

        Returns:
            (产生式编号, 产生式) 的列表
        """
        result = []
        for i, prod in enumerate(self.productions):
            if prod.left == non_terminal:
                result.append((i, prod))
        return result

    def get_production(self, index: int) -> Optional[Production]:
        """
        获取指定编号的产生式

        Args:
            index: 产生式编号

        Returns:
            产生式，若不存在则返回 None
        """
        if 0 <= index < len(self.productions):
            return self.productions[index]
        return None

    def display(self) -> str:
        """
        显示文法信息

        Returns:
            格式化的文法信息字符串
        """
        lines = []
        lines.append("=" * 40)
        lines.append("  文法 G")
        lines.append("=" * 40)
        lines.append(f"非终结符 VN: {{{', '.join(sorted(self.non_terminals))}}}")
        lines.append(f"终结符 VT:  {{{', '.join(sorted(self.terminals))}}}")
        lines.append(f"开始符号 S: {self.start_symbol}")
        lines.append("产生式 P:")
        for i, prod in enumerate(self.productions):
            lines.append(f"  ({i + 1}) {prod}")
        lines.append("=" * 40)
        return '\n'.join(lines)
