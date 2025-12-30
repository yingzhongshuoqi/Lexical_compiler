"""
LR分析器模块
实现LR分析算法
"""
from typing import List, Dict, Tuple
from .lr_grammar import LRGrammar
from .lr_table import LRTable


class LRAnalyzer:
    """
    LR分析器类
    """

    def __init__(self, grammar: LRGrammar, lr_table: LRTable):
        """
        初始化LR分析器

        Args:
            grammar: LR文法对象
            lr_table: LR分析表
        """
        self.grammar = grammar
        self.lr_table = lr_table
        self.state_stack: List[int] = []    # 状态栈
        self.symbol_stack: List[str] = []   # 符号栈
        self.analysis_steps: List[Dict] = []

    def parse(self, input_string: str) -> Tuple[bool, List[Dict]]:
        """
        LR分析算法

        Args:
            input_string: 输入串（应以#结尾）

        Returns:
            (分析是否成功, 分析步骤列表)
        """
        # 确保输入串以#结尾
        if not input_string.endswith('#'):
            input_string += '#'

        # 初始化
        self.state_stack = [0]
        self.symbol_stack = ['#']
        self.analysis_steps = []
        pointer = 0
        step_num = 1

        while True:
            # 获取栈顶状态和当前输入符号
            state = self.state_stack[-1]
            a = input_string[pointer]

            # 记录当前步骤
            state_str = ' '.join(map(str, self.state_stack))
            symbol_str = ''.join(self.symbol_stack)
            remaining = input_string[pointer:]

            # 查询ACTION表
            action = self.lr_table.get_action(state, a)

            if action == '':
                # 错误
                self.analysis_steps.append({
                    'step': step_num,
                    'states': state_str,
                    'symbols': symbol_str,
                    'input': remaining,
                    'action': f'错误：ACTION[{state}, {a}] 未定义'
                })
                return False, self.analysis_steps

            elif action.startswith('s'):
                # 移进
                next_state = int(action[1:])
                self.analysis_steps.append({
                    'step': step_num,
                    'states': state_str,
                    'symbols': symbol_str,
                    'input': remaining,
                    'action': f'移进 {action}'
                })

                self.state_stack.append(next_state)
                self.symbol_stack.append(a)
                pointer += 1
                step_num += 1

            elif action.startswith('r'):
                # 归约
                prod_num = int(action[1:])
                prod = self.grammar.get_production(prod_num)

                if prod is None:
                    self.analysis_steps.append({
                        'step': step_num,
                        'states': state_str,
                        'symbols': symbol_str,
                        'input': remaining,
                        'action': f'错误：产生式 {prod_num} 不存在'
                    })
                    return False, self.analysis_steps

                left, right = prod
                prod_len = len(right)

                self.analysis_steps.append({
                    'step': step_num,
                    'states': state_str,
                    'symbols': symbol_str,
                    'input': remaining,
                    'action': f'归约 {left}->{right}'
                })

                # 弹出 |right| 个状态和符号
                for _ in range(prod_len):
                    self.state_stack.pop()
                    self.symbol_stack.pop()

                # 获取当前栈顶状态
                top_state = self.state_stack[-1]

                # 查询GOTO表
                goto_state = self.lr_table.get_goto(top_state, left)

                if goto_state < 0:
                    # 特殊处理：如果归约到S且输入已结束，视为成功
                    if left == 'S' and a == '#':
                        self.symbol_stack.append(left)
                        step_num += 1

                        # 记录最终状态
                        state_str = ' '.join(map(str, self.state_stack))
                        symbol_str = ''.join(self.symbol_stack)
                        self.analysis_steps.append({
                            'step': step_num,
                            'states': state_str,
                            'symbols': symbol_str,
                            'input': remaining,
                            'action': '接受'
                        })
                        return True, self.analysis_steps

                    self.analysis_steps.append({
                        'step': step_num + 1,
                        'states': ' '.join(map(str, self.state_stack)),
                        'symbols': ''.join(self.symbol_stack),
                        'input': remaining,
                        'action': f'错误：GOTO[{top_state}, {left}] 未定义'
                    })
                    return False, self.analysis_steps

                # 压入新状态和非终结符
                self.state_stack.append(goto_state)
                self.symbol_stack.append(left)
                step_num += 1

            elif action == 'acc':
                # 接受
                self.analysis_steps.append({
                    'step': step_num,
                    'states': state_str,
                    'symbols': symbol_str,
                    'input': remaining,
                    'action': '接受'
                })
                return True, self.analysis_steps

            else:
                # 未知动作
                self.analysis_steps.append({
                    'step': step_num,
                    'states': state_str,
                    'symbols': symbol_str,
                    'input': remaining,
                    'action': f'错误：未知动作 {action}'
                })
                return False, self.analysis_steps

    def display_steps(self) -> str:
        """
        格式化显示分析步骤

        Returns:
            格式化的分析步骤字符串
        """
        lines = []
        lines.append("=" * 80)
        lines.append("  LR 分析过程")
        lines.append("=" * 80)

        # 显示文法
        lines.append("文法:")
        for i, (left, right) in enumerate(self.grammar.productions, 1):
            lines.append(f"  ({i}) {left} -> {right}")
        lines.append("")

        # 表头
        header = f"{'步骤':^6}|{'状态栈':^14}|{'符号栈':^12}|{'输入串':^14}|{'动作':^20}"
        lines.append("-" * 80)
        lines.append(header)
        lines.append("-" * 80)

        # 数据行
        for step in self.analysis_steps:
            row = f"{step['step']:^6}|{step['states']:^14}|{step['symbols']:^12}|{step['input']:<14}|{step['action']:<20}"
            lines.append(row)

        lines.append("-" * 80)

        # 结果
        if self.analysis_steps and '接受' in self.analysis_steps[-1]['action']:
            lines.append("分析成功！")
        else:
            lines.append("分析失败！")

        lines.append("=" * 80)

        return '\n'.join(lines)
