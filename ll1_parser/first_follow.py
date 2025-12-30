"""
FIRST/FOLLOW/SELECT集计算模块
实现LL(1)文法分析的核心算法
"""
from typing import Dict, Set, List, Tuple
from .grammar import Grammar, Production


class FirstFollowCalculator:
    """
    FIRST/FOLLOW/SELECT集计算器
    """

    def __init__(self, grammar: Grammar):
        """
        初始化计算器

        Args:
            grammar: 文法对象
        """
        self.grammar = grammar
        self.first_sets: Dict[str, Set[str]] = {}   # FIRST集
        self.follow_sets: Dict[str, Set[str]] = {}  # FOLLOW集
        self.select_sets: Dict[int, Set[str]] = {}  # SELECT集

    def compute_first(self) -> Dict[str, Set[str]]:
        """
        计算所有符号的FIRST集

        Returns:
            FIRST集字典：符号 -> 终结符集合
        """
        # 初始化所有符号的FIRST集为空集
        for nt in self.grammar.non_terminals:
            self.first_sets[nt] = set()
        for t in self.grammar.terminals:
            self.first_sets[t] = {t}

        # 处理空串
        self.first_sets[self.grammar.epsilon] = {self.grammar.epsilon}

        # 迭代计算直到不动点
        changed = True
        while changed:
            changed = False

            for prod in self.grammar.productions:
                left = prod.left
                right = prod.right

                # 计算右部的FIRST集
                first_of_right = self._compute_first_of_string(right)

                # 将其加入左部的FIRST集
                old_size = len(self.first_sets[left])
                self.first_sets[left] |= first_of_right
                if len(self.first_sets[left]) > old_size:
                    changed = True

        return self.first_sets

    def _compute_first_of_string(self, symbols: List[str]) -> Set[str]:
        """
        计算符号串的FIRST集

        Args:
            symbols: 符号列表

        Returns:
            FIRST集
        """
        result = set()

        if not symbols:
            return {self.grammar.epsilon}

        # 处理空产生式
        if len(symbols) == 1 and symbols[0] == self.grammar.epsilon:
            return {self.grammar.epsilon}

        all_have_epsilon = True
        for symbol in symbols:
            if symbol == self.grammar.epsilon:
                continue

            # 获取当前符号的FIRST集
            if symbol in self.first_sets:
                symbol_first = self.first_sets[symbol]
            elif symbol in self.grammar.terminals:
                symbol_first = {symbol}
            else:
                symbol_first = set()

            # 将 FIRST(symbol) - {ε} 加入结果
            result |= (symbol_first - {self.grammar.epsilon})

            # 如果 ε ∉ FIRST(symbol)，停止
            if self.grammar.epsilon not in symbol_first:
                all_have_epsilon = False
                break

        # 如果所有符号的FIRST集都包含ε，则加入ε
        if all_have_epsilon:
            result.add(self.grammar.epsilon)

        return result

    def compute_first_of_string(self, symbols: List[str]) -> Set[str]:
        """
        计算符号串的FIRST集（公开接口）

        Args:
            symbols: 符号列表

        Returns:
            FIRST集
        """
        return self._compute_first_of_string(symbols)

    def compute_follow(self) -> Dict[str, Set[str]]:
        """
        计算所有非终结符的FOLLOW集

        Returns:
            FOLLOW集字典：非终结符 -> 终结符集合
        """
        # 确保已计算FIRST集
        if not self.first_sets:
            self.compute_first()

        # 初始化所有非终结符的FOLLOW集为空集
        for nt in self.grammar.non_terminals:
            self.follow_sets[nt] = set()

        # 将结束标记加入开始符号的FOLLOW集
        self.follow_sets[self.grammar.start_symbol].add(self.grammar.end_marker)

        # 迭代计算直到不动点
        changed = True
        while changed:
            changed = False

            for prod in self.grammar.productions:
                left = prod.left
                right = prod.right

                # 扫描右部
                for i, symbol in enumerate(right):
                    if symbol not in self.grammar.non_terminals:
                        continue

                    # symbol 是非终结符 B
                    # 获取 B 后面的符号串 β
                    beta = right[i + 1:]

                    # 计算 FIRST(β)
                    first_of_beta = self._compute_first_of_string(beta)

                    # 将 FIRST(β) - {ε} 加入 FOLLOW(B)
                    old_size = len(self.follow_sets[symbol])
                    self.follow_sets[symbol] |= (first_of_beta - {self.grammar.epsilon})
                    if len(self.follow_sets[symbol]) > old_size:
                        changed = True

                    # 如果 β 为空 或 ε ∈ FIRST(β)，将 FOLLOW(A) 加入 FOLLOW(B)
                    if not beta or self.grammar.epsilon in first_of_beta:
                        old_size = len(self.follow_sets[symbol])
                        self.follow_sets[symbol] |= self.follow_sets[left]
                        if len(self.follow_sets[symbol]) > old_size:
                            changed = True

        return self.follow_sets

    def compute_select(self) -> Dict[int, Set[str]]:
        """
        计算每个产生式的SELECT集

        Returns:
            SELECT集字典：产生式编号 -> 终结符集合
        """
        # 确保已计算FIRST集和FOLLOW集
        if not self.first_sets:
            self.compute_first()
        if not self.follow_sets:
            self.compute_follow()

        for i, prod in enumerate(self.grammar.productions):
            # 计算右部的FIRST集
            first_of_right = self._compute_first_of_string(prod.right)

            if self.grammar.epsilon not in first_of_right:
                # 若 ε ∉ FIRST(α)，则 SELECT(A -> α) = FIRST(α)
                self.select_sets[i] = first_of_right.copy()
            else:
                # 若 ε ∈ FIRST(α)，则 SELECT(A -> α) = (FIRST(α) - {ε}) ∪ FOLLOW(A)
                self.select_sets[i] = (first_of_right - {self.grammar.epsilon}) | self.follow_sets[prod.left]

        return self.select_sets

    def is_ll1_grammar(self) -> bool:
        """
        判断是否为LL(1)文法

        Returns:
            是否为LL(1)文法
        """
        # 确保已计算SELECT集
        if not self.select_sets:
            self.compute_select()

        # 检查同一非终结符的不同产生式的SELECT集是否相交
        for nt in self.grammar.non_terminals:
            prods = self.grammar.get_productions_for(nt)

            # 检查任意两个产生式的SELECT集是否相交
            for i in range(len(prods)):
                for j in range(i + 1, len(prods)):
                    idx_i, _ = prods[i]
                    idx_j, _ = prods[j]

                    # 如果SELECT集相交，则不是LL(1)文法
                    if self.select_sets[idx_i] & self.select_sets[idx_j]:
                        return False

        return True

    def display_first(self) -> str:
        """
        显示FIRST集

        Returns:
            格式化的FIRST集字符串
        """
        lines = []
        lines.append("=" * 40)
        lines.append("  FIRST 集")
        lines.append("=" * 40)

        # 按非终结符顺序显示
        for nt in sorted(self.grammar.non_terminals):
            items = sorted(self.first_sets.get(nt, set()),
                           key=lambda x: (x == 'ε', x))
            lines.append(f"FIRST({nt:3}) = {{ {', '.join(items)} }}")

        lines.append("=" * 40)
        return '\n'.join(lines)

    def display_follow(self) -> str:
        """
        显示FOLLOW集

        Returns:
            格式化的FOLLOW集字符串
        """
        lines = []
        lines.append("=" * 40)
        lines.append("  FOLLOW 集")
        lines.append("=" * 40)

        # 按非终结符顺序显示
        for nt in sorted(self.grammar.non_terminals):
            items = sorted(self.follow_sets.get(nt, set()),
                           key=lambda x: (x == '#', x))
            lines.append(f"FOLLOW({nt:3}) = {{ {', '.join(items)} }}")

        lines.append("=" * 40)
        return '\n'.join(lines)

    def display_select(self) -> str:
        """
        显示SELECT集

        Returns:
            格式化的SELECT集字符串
        """
        lines = []
        lines.append("=" * 40)
        lines.append("  SELECT 集")
        lines.append("=" * 40)

        for i, prod in enumerate(self.grammar.productions):
            items = sorted(self.select_sets.get(i, set()),
                           key=lambda x: (x == '#', x == 'ε', x))
            prod_str = f"{prod.left} -> {''.join(prod.right) if prod.right else 'ε'}"
            lines.append(f"SELECT({prod_str:12}) = {{ {', '.join(items)} }}")

        lines.append("=" * 40)
        return '\n'.join(lines)
