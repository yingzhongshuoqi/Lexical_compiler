"""
语法树模块
实现语法树的构建和可视化
"""
from typing import List, Optional, Tuple
from .grammar import Grammar
from .ll1_table import LL1Table


class SyntaxTreeNode:
    """
    语法树节点类
    """

    def __init__(self, symbol: str, is_terminal: bool = False):
        """
        初始化节点

        Args:
            symbol: 节点符号
            is_terminal: 是否为终结符
        """
        self.symbol = symbol
        self.is_terminal = is_terminal
        self.children: List['SyntaxTreeNode'] = []

    def add_child(self, child: 'SyntaxTreeNode') -> None:
        """添加子节点"""
        self.children.append(child)

    def __str__(self) -> str:
        return self.symbol


class SyntaxTreeBuilder:
    """
    语法树构建器
    在预测分析过程中同步构建语法树
    """

    def __init__(self, grammar: Grammar, ll1_table: LL1Table):
        """
        初始化语法树构建器

        Args:
            grammar: 文法对象
            ll1_table: LL(1)分析表
        """
        self.grammar = grammar
        self.ll1_table = ll1_table
        self.root: Optional[SyntaxTreeNode] = None
        self.build_steps: List[str] = []

    def build(self, input_string: str) -> Optional[SyntaxTreeNode]:
        """
        构建语法树

        Args:
            input_string: 输入串

        Returns:
            语法树根节点
        """
        # 确保输入串以#结尾
        if not input_string.endswith('#'):
            input_string += '#'

        # 创建根节点
        self.root = SyntaxTreeNode(self.grammar.start_symbol, is_terminal=False)
        self.build_steps = []
        self.build_steps.append(f"创建根节点: {self.grammar.start_symbol}")

        # 分析栈和节点栈
        stack: List[str] = ['#', self.grammar.start_symbol]
        node_stack: List[Optional[SyntaxTreeNode]] = [None, self.root]

        pointer = 0

        while stack:
            X = stack[-1]
            current_node = node_stack[-1]
            a = input_string[pointer]

            if X == '#' and a == '#':
                # 分析成功
                self.build_steps.append("语法树构建完成！")
                return self.root

            elif X == a:
                # 匹配终结符
                self.build_steps.append(f"匹配终结符: {a}")
                stack.pop()
                node_stack.pop()
                pointer += 1

            elif X in self.grammar.non_terminals:
                # 展开非终结符
                prod_idx = self.ll1_table.get_production(X, a)

                if prod_idx is None:
                    self.build_steps.append(f"错误：无法展开 {X}")
                    return None

                prod = self.grammar.get_production(prod_idx)
                right_str = ''.join(prod.right) if prod.right else 'ε'
                self.build_steps.append(f"展开: {prod.left} -> {right_str}")

                # 弹出栈顶
                stack.pop()
                node_stack.pop()

                # 为当前节点创建子节点
                if prod.right and prod.right != [self.grammar.epsilon]:
                    # 正常产生式
                    child_nodes = []
                    for symbol in prod.right:
                        is_term = symbol in self.grammar.terminals or symbol == self.grammar.epsilon
                        child = SyntaxTreeNode(symbol, is_terminal=is_term)
                        current_node.add_child(child)
                        child_nodes.append(child)
                        self.build_steps.append(f"  创建子节点: {symbol}")

                    # 逆序压栈
                    for symbol, child in zip(reversed(prod.right), reversed(child_nodes)):
                        if symbol != self.grammar.epsilon:
                            stack.append(symbol)
                            node_stack.append(child)
                else:
                    # 空产生式
                    epsilon_node = SyntaxTreeNode('ε', is_terminal=True)
                    current_node.add_child(epsilon_node)
                    self.build_steps.append(f"  创建子节点: ε")

            else:
                # 错误
                self.build_steps.append(f"错误：期望 {X}，得到 {a}")
                return None

        return self.root

    def display_tree(self, node: SyntaxTreeNode = None,
                     prefix: str = '', is_last: bool = True) -> str:
        """
        以树形结构显示语法树

        Args:
            node: 当前节点
            prefix: 前缀字符串
            is_last: 是否为最后一个兄弟节点

        Returns:
            格式化的语法树字符串
        """
        if node is None:
            if self.root is None:
                return "语法树为空"
            node = self.root
            result = ["=" * 40]
            result.append("  语法树")
            result.append("=" * 40)
            result.append(self._display_node(node, '', True))
            result.append("=" * 40)
            return '\n'.join(result)

        return self._display_node(node, prefix, is_last)

    def _display_node(self, node: SyntaxTreeNode,
                      prefix: str = '', is_last: bool = True) -> str:
        """
        递归显示节点

        Args:
            node: 当前节点
            prefix: 前缀字符串
            is_last: 是否为最后一个兄弟节点

        Returns:
            格式化的节点字符串
        """
        lines = []

        # 当前节点的连接符
        connector = '└── ' if is_last else '├── '

        # 如果是根节点，直接显示
        if prefix == '':
            lines.append(node.symbol)
        else:
            lines.append(prefix + connector + node.symbol)

        # 子节点的前缀
        child_prefix = prefix + ('    ' if is_last else '│   ')

        # 递归显示子节点
        for i, child in enumerate(node.children):
            child_is_last = (i == len(node.children) - 1)
            lines.append(self._display_node(child, child_prefix, child_is_last))

        return '\n'.join(lines)

    def display_build_process(self) -> str:
        """
        显示语法树构建过程

        Returns:
            格式化的构建过程字符串
        """
        lines = []
        lines.append("=" * 40)
        lines.append("  语法树构建过程")
        lines.append("=" * 40)

        for i, step in enumerate(self.build_steps, 1):
            lines.append(f"{i:3}. {step}")

        lines.append("=" * 40)

        return '\n'.join(lines)
