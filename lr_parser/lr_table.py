"""
LR分析表模块
实现LR分析表的存储和查询
"""
from typing import Dict, Optional
from .lr_grammar import LRGrammar


class LRTable:
    """
    LR分析表类
    包含ACTION表和GOTO表
    """

    def __init__(self, grammar: LRGrammar):
        """
        初始化LR分析表

        Args:
            grammar: LR文法对象
        """
        self.grammar = grammar
        self.action: Dict[int, Dict[str, str]] = {}  # ACTION[状态][终结符] = 动作
        self.goto: Dict[int, Dict[str, int]] = {}    # GOTO[状态][非终结符] = 状态

    def initialize_table(self) -> None:
        """
        初始化LR分析表
        根据题目给定的文法 G[S]: S->aAcBe, A->b, A->Ab, B->d
        构造对应的LR分析表

        产生式编号:
        (1) S -> aAcBe
        (2) A -> b
        (3) A -> Ab
        (4) B -> d
        """
        # 初始化ACTION表和GOTO表
        # 状态 0-9
        for i in range(10):
            self.action[i] = {}
            self.goto[i] = {}

        # 填充ACTION表
        # 状态0: 看到a，移进到状态1
        self.action[0]['a'] = 's1'

        # 状态1: 看到b，移进到状态3
        self.action[1]['b'] = 's3'

        # 状态2: 看到b，移进到状态6；看到c，移进到状态4
        self.action[2]['b'] = 's6'
        self.action[2]['c'] = 's4'

        # 状态3: 看到b或c，按产生式2归约 (A->b)
        self.action[3]['b'] = 'r2'
        self.action[3]['c'] = 'r2'

        # 状态4: 看到d，移进到状态7
        self.action[4]['d'] = 's7'

        # 状态5: 看到e，移进到状态8
        self.action[5]['e'] = 's8'

        # 状态6: 看到b或c，按产生式3归约 (A->Ab)
        self.action[6]['b'] = 'r3'
        self.action[6]['c'] = 'r3'

        # 状态7: 看到e，按产生式4归约 (B->d)
        self.action[7]['e'] = 'r4'

        # 状态8: 看到#，按产生式1归约 (S->aAcBe)
        self.action[8]['#'] = 'r1'

        # 状态9: 看到#，接受
        self.action[9]['#'] = 'acc'

        # 填充GOTO表
        # 状态0: 看到S，转到状态9（接受状态）
        self.goto[0]['S'] = 9

        # 状态1: 看到A，转到状态2
        self.goto[1]['A'] = 2

        # 状态4: 看到B，转到状态5
        self.goto[4]['B'] = 5

    def get_action(self, state: int, terminal: str) -> str:
        """
        查询ACTION表

        Args:
            state: 当前状态
            terminal: 终结符

        Returns:
            动作字符串（s#, r#, acc, 或空串表示错误）
        """
        if state in self.action:
            return self.action[state].get(terminal, '')
        return ''

    def get_goto(self, state: int, non_terminal: str) -> int:
        """
        查询GOTO表

        Args:
            state: 当前状态
            non_terminal: 非终结符

        Returns:
            目标状态（-1表示错误）
        """
        if state in self.goto:
            return self.goto[state].get(non_terminal, -1)
        return -1

    def display(self) -> str:
        """
        格式化显示LR分析表

        Returns:
            格式化的分析表字符串
        """
        lines = []
        lines.append("=" * 70)
        lines.append("  LR 分析表")
        lines.append("=" * 70)

        # ACTION表
        lines.append("\nACTION表:")
        terminals = ['a', 'b', 'c', 'd', 'e', '#']
        col_width = 6

        # 表头
        header = f"{'状态':^6}|"
        for t in terminals:
            header += f"{t:^{col_width}}|"
        lines.append("-" * len(header))
        lines.append(header)
        lines.append("-" * len(header))

        # 数据行
        for state in range(10):
            row = f"{state:^6}|"
            for t in terminals:
                action = self.get_action(state, t)
                row += f"{action:^{col_width}}|"
            lines.append(row)
        lines.append("-" * len(header))

        # GOTO表
        lines.append("\nGOTO表:")
        non_terminals = ['S', 'A', 'B']

        # 表头
        header = f"{'状态':^6}|"
        for nt in non_terminals:
            header += f"{nt:^{col_width}}|"
        lines.append("-" * len(header))
        lines.append(header)
        lines.append("-" * len(header))

        # 数据行
        for state in range(10):
            row = f"{state:^6}|"
            for nt in non_terminals:
                goto = self.get_goto(state, nt)
                cell = str(goto) if goto >= 0 else ""
                row += f"{cell:^{col_width}}|"
            lines.append(row)
        lines.append("-" * len(header))

        lines.append("=" * 70)

        return '\n'.join(lines)
