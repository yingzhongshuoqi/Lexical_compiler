"""
预测分析器模块
实现表驱动的LL(1)预测分析算法
"""
from typing import List, Dict, Tuple, Optional
from .grammar import Grammar
from .ll1_table import LL1Table


class PredictiveParser:
    """
    预测分析器类
    """

    def __init__(self, grammar: Grammar, ll1_table: LL1Table):
        """
        初始化预测分析器

        Args:
            grammar: 文法对象
            ll1_table: LL(1)分析表
        """
        self.grammar = grammar
        self.ll1_table = ll1_table
        self.stack: List[str] = []
        self.analysis_steps: List[Dict] = []

    def parse(self, input_string: str) -> Tuple[bool, List[Dict]]:
        """
        表驱动的预测分析算法

        Args:
            input_string: 输入串（应以#结尾）

        Returns:
            (分析是否成功, 分析步骤列表)
        """
        # 确保输入串以#结尾
        if not input_string.endswith('#'):
            input_string += '#'

        # 初始化
        self.stack = ['#', self.grammar.start_symbol]
        self.analysis_steps = []
        pointer = 0  # 输入指针
        step_num = 1

        while self.stack:
            X = self.stack[-1]  # 栈顶符号
            a = input_string[pointer]  # 当前输入符号

            # 记录当前步骤
            stack_str = ''.join(reversed(self.stack))
            remaining = input_string[pointer:]

            if X == '#' and a == '#':
                # 分析成功
                self.analysis_steps.append({
                    'step': step_num,
                    'stack': stack_str,
                    'input': remaining,
                    'action': '接受'
                })
                return True, self.analysis_steps

            elif X == a:
                # 匹配
                self.analysis_steps.append({
                    'step': step_num,
                    'stack': stack_str,
                    'input': remaining,
                    'action': f'匹配 {a}'
                })
                self.stack.pop()
                pointer += 1
                step_num += 1

            elif X in self.grammar.non_terminals:
                # X 是非终结符，查表
                prod_idx = self.ll1_table.get_production(X, a)

                if prod_idx is None:
                    # 错误
                    self.analysis_steps.append({
                        'step': step_num,
                        'stack': stack_str,
                        'input': remaining,
                        'action': f'错误：M[{X}, {a}] 为空'
                    })
                    return False, self.analysis_steps

                prod = self.grammar.get_production(prod_idx)
                right_str = ''.join(prod.right) if prod.right else 'ε'

                self.analysis_steps.append({
                    'step': step_num,
                    'stack': stack_str,
                    'input': remaining,
                    'action': f'{prod.left} -> {right_str}'
                })

                # 弹出 X
                self.stack.pop()

                # 将产生式右部逆序压栈（跳过ε）
                if prod.right and prod.right != [self.grammar.epsilon]:
                    for symbol in reversed(prod.right):
                        if symbol != self.grammar.epsilon:
                            self.stack.append(symbol)

                step_num += 1

            else:
                # X 是终结符但不匹配
                self.analysis_steps.append({
                    'step': step_num,
                    'stack': stack_str,
                    'input': remaining,
                    'action': f'错误：期望 {X}，但得到 {a}'
                })
                return False, self.analysis_steps

        # 栈空但输入未完
        return False, self.analysis_steps

    def display_steps(self) -> str:
        """
        格式化显示分析步骤

        Returns:
            格式化的分析步骤字符串
        """
        lines = []
        lines.append("=" * 70)
        lines.append("  预测分析过程")
        lines.append("=" * 70)

        # 表头
        header = f"{'步骤':^6}|{'栈':^18}|{'输入串':^18}|{'动作':^22}"
        lines.append("-" * 70)
        lines.append(header)
        lines.append("-" * 70)

        # 数据行
        for step in self.analysis_steps:
            row = f"{step['step']:^6}|{step['stack']:>18}|{step['input']:<18}|{step['action']:<22}"
            lines.append(row)

        lines.append("-" * 70)

        # 结果
        if self.analysis_steps and self.analysis_steps[-1]['action'] == '接受':
            lines.append("分析成功！")
        else:
            lines.append("分析失败！")

        lines.append("=" * 70)

        return '\n'.join(lines)
