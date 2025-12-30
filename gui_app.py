"""
编译原理实验 - 现代GUI界面
LL(1)与LR语法分析器可视化工具
"""

import customtkinter as ctk
from typing import Optional

# 导入分析器模块
from ll1_parser import (
    Grammar, FirstFollowCalculator, LL1Table,
    PredictiveParser, SyntaxTreeBuilder
)
from lr_parser import LRGrammar, LRTable, LRAnalyzer


# ==================== 主题配置 ====================
class Theme:
    """Claude Code 风格深色主题"""
    # 背景色
    BG_PRIMARY = "#1a1a2e"
    BG_SECONDARY = "#16161d"
    BG_TERTIARY = "#232336"
    BG_INPUT = "#2a2a40"

    # 强调色
    ACCENT = "#da7756"
    ACCENT_HOVER = "#e8896a"
    ACCENT_DIM = "#c4634a"

    # 文字色
    TEXT_PRIMARY = "#e8e8ed"
    TEXT_SECONDARY = "#9090a0"
    TEXT_DIM = "#606070"

    # 边框色
    BORDER = "#3a3a50"

    # 状态色
    SUCCESS = "#4ade80"
    ERROR = "#f87171"

    # 字体
    FONT_FAMILY = "Consolas"
    FONT_FAMILY_CN = "Microsoft YaHei"
    FONT_SIZE_TITLE = 18
    FONT_SIZE_HEADING = 14
    FONT_SIZE_BODY = 12
    FONT_SIZE_SMALL = 11
    FONT_SIZE_CODE = 11


# ==================== 自定义组件 ====================
class ModernCard(ctk.CTkFrame):
    """现代风格卡片组件"""
    def __init__(self, master, title: str = "", **kwargs):
        super().__init__(
            master,
            fg_color=Theme.BG_TERTIARY,
            corner_radius=12,
            border_width=1,
            border_color=Theme.BORDER,
            **kwargs
        )

        if title:
            self.title_label = ctk.CTkLabel(
                self,
                text=title,
                font=(Theme.FONT_FAMILY_CN, Theme.FONT_SIZE_HEADING, "bold"),
                text_color=Theme.ACCENT,
                anchor="w"
            )
            self.title_label.pack(fill="x", padx=16, pady=(12, 8))

            separator = ctk.CTkFrame(self, height=1, fg_color=Theme.BORDER)
            separator.pack(fill="x", padx=16, pady=(0, 8))


class ModernTextArea(ctk.CTkTextbox):
    """现代风格文本区域"""
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=Theme.BG_INPUT,
            text_color=Theme.TEXT_PRIMARY,
            font=(Theme.FONT_FAMILY, Theme.FONT_SIZE_CODE),
            border_width=1,
            border_color=Theme.BORDER,
            corner_radius=8,
            **kwargs
        )

    def set_text(self, text: str):
        """设置文本内容"""
        self.configure(state="normal")
        self.delete("1.0", "end")
        self.insert("1.0", text)
        self.configure(state="disabled")

    def append_text(self, text: str):
        """追加文本内容"""
        self.configure(state="normal")
        self.insert("end", text)
        self.configure(state="disabled")


class ModernButton(ctk.CTkButton):
    """现代风格按钮"""
    def __init__(self, master, text: str, primary: bool = True, **kwargs):
        if primary:
            super().__init__(
                master,
                text=text,
                fg_color=Theme.ACCENT,
                hover_color=Theme.ACCENT_HOVER,
                text_color="#ffffff",
                font=(Theme.FONT_FAMILY_CN, Theme.FONT_SIZE_BODY, "bold"),
                corner_radius=8,
                height=36,
                **kwargs
            )
        else:
            super().__init__(
                master,
                text=text,
                fg_color="transparent",
                hover_color=Theme.BG_INPUT,
                text_color=Theme.TEXT_SECONDARY,
                border_width=1,
                border_color=Theme.BORDER,
                font=(Theme.FONT_FAMILY_CN, Theme.FONT_SIZE_BODY),
                corner_radius=8,
                height=36,
                **kwargs
            )


class ModernEntry(ctk.CTkEntry):
    """现代风格输入框"""
    def __init__(self, master, placeholder: str = "", **kwargs):
        super().__init__(
            master,
            fg_color=Theme.BG_INPUT,
            text_color=Theme.TEXT_PRIMARY,
            placeholder_text=placeholder,
            placeholder_text_color=Theme.TEXT_DIM,
            border_width=1,
            border_color=Theme.BORDER,
            font=(Theme.FONT_FAMILY, Theme.FONT_SIZE_CODE),
            corner_radius=8,
            height=36,
            **kwargs
        )


class TabButton(ctk.CTkButton):
    """标签页按钮"""
    def __init__(self, master, text: str, active: bool = False, **kwargs):
        self.is_active = active
        super().__init__(
            master,
            text=text,
            fg_color=Theme.ACCENT if active else "transparent",
            hover_color=Theme.ACCENT_HOVER if active else Theme.BG_INPUT,
            text_color="#ffffff" if active else Theme.TEXT_SECONDARY,
            font=(Theme.FONT_FAMILY_CN, Theme.FONT_SIZE_BODY, "bold" if active else "normal"),
            corner_radius=8,
            height=32,
            **kwargs
        )

    def set_active(self, active: bool):
        """设置激活状态"""
        self.is_active = active
        if active:
            self.configure(
                fg_color=Theme.ACCENT,
                hover_color=Theme.ACCENT_HOVER,
                text_color="#ffffff",
                font=(Theme.FONT_FAMILY_CN, Theme.FONT_SIZE_BODY, "bold")
            )
        else:
            self.configure(
                fg_color="transparent",
                hover_color=Theme.BG_INPUT,
                text_color=Theme.TEXT_SECONDARY,
                font=(Theme.FONT_FAMILY_CN, Theme.FONT_SIZE_BODY, "normal")
            )


# ==================== LL(1) 分析器页面 ====================
class LL1Page(ctk.CTkFrame):
    """LL(1) 分析器页面"""
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        self.grammar: Optional[Grammar] = None
        self.calculator: Optional[FirstFollowCalculator] = None
        self.ll1_table: Optional[LL1Table] = None

        self._create_ui()

    def _create_ui(self):
        """创建界面"""
        # 主布局：左右分栏
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)

        # ===== 左侧面板：输入区 =====
        left_panel = ctk.CTkFrame(self, fg_color="transparent")
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        left_panel.grid_rowconfigure(2, weight=1)

        # 文法输入卡片
        grammar_card = ModernCard(left_panel, title="文法输入")
        grammar_card.pack(fill="x", pady=(0, 12))

        # 说明文字
        hint_label = ctk.CTkLabel(
            grammar_card,
            text="格式: E->TE', E'->+TE'|ε, T->FT', ...",
            font=(Theme.FONT_FAMILY, Theme.FONT_SIZE_SMALL),
            text_color=Theme.TEXT_DIM,
            anchor="w"
        )
        hint_label.pack(fill="x", padx=16, pady=(0, 4))

        self.grammar_entry = ModernEntry(
            grammar_card,
            placeholder="输入文法..."
        )
        self.grammar_entry.pack(fill="x", padx=16, pady=(0, 8))
        self.grammar_entry.insert(0, "E->TE', E'->+TE'|ε, T->FT', T'->*FT'|ε, F->(E)|i")

        analyze_btn = ModernButton(grammar_card, text="分析文法", command=self._analyze_grammar)
        analyze_btn.pack(fill="x", padx=16, pady=(0, 12))

        # 句子输入卡片
        sentence_card = ModernCard(left_panel, title="输入句子")
        sentence_card.pack(fill="x", pady=(0, 12))

        hint2_label = ctk.CTkLabel(
            sentence_card,
            text="请输入待分析的句子（以#结尾）",
            font=(Theme.FONT_FAMILY_CN, Theme.FONT_SIZE_SMALL),
            text_color=Theme.TEXT_DIM,
            anchor="w"
        )
        hint2_label.pack(fill="x", padx=16, pady=(0, 4))

        self.sentence_entry = ModernEntry(sentence_card, placeholder="i*i+i#")
        self.sentence_entry.pack(fill="x", padx=16, pady=(0, 8))
        self.sentence_entry.insert(0, "i*i+i#")

        parse_btn = ModernButton(sentence_card, text="预测分析", command=self._parse_sentence)
        parse_btn.pack(fill="x", padx=16, pady=(0, 12))

        # 状态信息
        self.status_card = ModernCard(left_panel, title="分析状态")
        self.status_card.pack(fill="both", expand=True)

        self.status_text = ModernTextArea(self.status_card, height=200)
        self.status_text.pack(fill="both", expand=True, padx=16, pady=(0, 12))
        self._show_status("请输入文法并点击「分析文法」开始分析。")

        # ===== 右侧面板：结果展示区 =====
        right_panel = ctk.CTkFrame(self, fg_color="transparent")
        right_panel.grid(row=0, column=1, sticky="nsew")
        right_panel.grid_rowconfigure(1, weight=1)

        # 结果标签页
        tab_frame = ctk.CTkFrame(right_panel, fg_color="transparent")
        tab_frame.pack(fill="x", pady=(0, 8))

        self.result_tabs = {}
        tab_names = ["文法信息", "FIRST集", "FOLLOW集", "SELECT集", "LL(1)分析表", "分析过程", "语法树"]

        for i, name in enumerate(tab_names):
            btn = TabButton(tab_frame, text=name, active=(i == 0), width=90)
            btn.pack(side="left", padx=(0, 4))
            btn.configure(command=lambda n=name: self._switch_tab(n))
            self.result_tabs[name] = btn

        # 结果内容区
        self.result_container = ctk.CTkFrame(right_panel, fg_color=Theme.BG_TERTIARY, corner_radius=12)
        self.result_container.pack(fill="both", expand=True)

        self.result_frames = {}
        for name in tab_names:
            frame = ctk.CTkFrame(self.result_container, fg_color="transparent")
            text_area = ModernTextArea(frame)
            text_area.pack(fill="both", expand=True, padx=12, pady=12)
            self.result_frames[name] = {"frame": frame, "text": text_area}

        # 默认显示第一个标签
        self._switch_tab("文法信息")

    def _switch_tab(self, tab_name: str):
        """切换标签页"""
        for name, data in self.result_frames.items():
            data["frame"].pack_forget()
            self.result_tabs[name].set_active(False)

        self.result_frames[tab_name]["frame"].pack(fill="both", expand=True)
        self.result_tabs[tab_name].set_active(True)

    def _analyze_grammar(self):
        """分析文法"""
        grammar_str = self.grammar_entry.get().strip()
        if not grammar_str:
            self._show_status("请输入文法！", error=True)
            return

        try:
            # 解析文法
            self.grammar = Grammar()
            self.grammar.parse_grammar(grammar_str)

            # 显示文法信息
            self.result_frames["文法信息"]["text"].set_text(self.grammar.display())

            # 计算 FIRST/FOLLOW/SELECT
            self.calculator = FirstFollowCalculator(self.grammar)
            self.calculator.compute_first()
            self.calculator.compute_follow()
            self.calculator.compute_select()

            # 显示 FIRST 集
            self.result_frames["FIRST集"]["text"].set_text(self.calculator.display_first())

            # 显示 FOLLOW 集
            self.result_frames["FOLLOW集"]["text"].set_text(self.calculator.display_follow())

            # 显示 SELECT 集
            self.result_frames["SELECT集"]["text"].set_text(self.calculator.display_select())

            # 判断是否为 LL(1) 文法
            is_ll1 = self.calculator.is_ll1_grammar()

            if is_ll1:
                self.ll1_table = LL1Table(self.grammar, self.calculator.select_sets)
                self.ll1_table.build_table()
                self.result_frames["LL(1)分析表"]["text"].set_text(self.ll1_table.display())

                status_msg = "文法分析完成！\n\n"
                status_msg += f"非终结符: {{{', '.join(sorted(self.grammar.non_terminals))}}}\n"
                status_msg += f"终结符: {{{', '.join(sorted(self.grammar.terminals))}}}\n"
                status_msg += f"开始符号: {self.grammar.start_symbol}\n"
                status_msg += f"产生式数量: {len(self.grammar.productions)}\n\n"
                status_msg += "[成功] 该文法是 LL(1) 文法！\nLL(1)分析表已构建成功。"
                self._show_status(status_msg, success=True)
            else:
                self.ll1_table = None
                self.result_frames["LL(1)分析表"]["text"].set_text("该文法不是 LL(1) 文法，无法构建分析表。\n\n原因：存在相同非终结符的不同产生式的SELECT集相交。")
                self._show_status("该文法不是 LL(1) 文法！\n\n无法进行预测分析。", error=True)

            self._switch_tab("文法信息")

        except Exception as e:
            self._show_status(f"分析错误：{str(e)}", error=True)

    def _parse_sentence(self):
        """解析句子"""
        if not self.ll1_table:
            self._show_status("请先分析文法并确保是 LL(1) 文法！", error=True)
            return

        sentence = self.sentence_entry.get().strip()
        if not sentence:
            self._show_status("请输入待分析的句子！", error=True)
            return

        try:
            # 预测分析
            parser = PredictiveParser(self.grammar, self.ll1_table)
            success, steps = parser.parse(sentence)
            self.result_frames["分析过程"]["text"].set_text(parser.display_steps())

            # 构建语法树
            tree_builder = SyntaxTreeBuilder(self.grammar, self.ll1_table)
            tree = tree_builder.build(sentence)

            if tree:
                tree_text = tree_builder.display_tree()
                tree_text += "\n\n" + tree_builder.display_build_process()
                self.result_frames["语法树"]["text"].set_text(tree_text)
            else:
                self.result_frames["语法树"]["text"].set_text("语法树构建失败。")

            if success:
                self._show_status(f"句子 '{sentence}' 分析成功！\n\n分析步骤数: {len(steps)}\n结果: 接受", success=True)
                self._switch_tab("分析过程")
            else:
                self._show_status(f"句子 '{sentence}' 分析失败！\n\n请检查输入句子是否符合文法。", error=True)
                self._switch_tab("分析过程")

        except Exception as e:
            self._show_status(f"分析错误：{str(e)}", error=True)

    def _show_status(self, message: str, success: bool = False, error: bool = False):
        """显示状态信息"""
        self.status_text.configure(state="normal")
        self.status_text.delete("1.0", "end")
        self.status_text.insert("1.0", message)
        self.status_text.configure(state="disabled")


# ==================== LR 分析器页面 ====================
class LRPage(ctk.CTkFrame):
    """LR 分析器页面"""
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        self.lr_grammar: Optional[LRGrammar] = None
        self.lr_table: Optional[LRTable] = None

        self._create_ui()

    def _create_ui(self):
        """创建界面"""
        # 主布局：左右分栏
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)

        # ===== 左侧面板 =====
        left_panel = ctk.CTkFrame(self, fg_color="transparent")
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        left_panel.grid_rowconfigure(2, weight=1)

        # 文法输入
        grammar_card = ModernCard(left_panel, title="LR 文法输入")
        grammar_card.pack(fill="x", pady=(0, 12))

        hint_label = ctk.CTkLabel(
            grammar_card,
            text="格式: (1)S->aAcBe (2)A->b ...",
            font=(Theme.FONT_FAMILY, Theme.FONT_SIZE_SMALL),
            text_color=Theme.TEXT_DIM,
            anchor="w"
        )
        hint_label.pack(fill="x", padx=16, pady=(0, 4))

        self.grammar_entry = ModernEntry(
            grammar_card,
            placeholder="(1)S->aAcBe (2)A->b (3)A->Ab (4)B->d"
        )
        self.grammar_entry.pack(fill="x", padx=16, pady=(0, 8))
        self.grammar_entry.insert(0, "(1)S->aAcBe (2)A->b (3)A->Ab (4)B->d")

        analyze_btn = ModernButton(grammar_card, text="构建分析表", command=self._build_table)
        analyze_btn.pack(fill="x", padx=16, pady=(0, 12))

        # 句子输入
        sentence_card = ModernCard(left_panel, title="输入句子")
        sentence_card.pack(fill="x", pady=(0, 12))

        hint2_label = ctk.CTkLabel(
            sentence_card,
            text="请输入待分析的句子（以#结尾）",
            font=(Theme.FONT_FAMILY_CN, Theme.FONT_SIZE_SMALL),
            text_color=Theme.TEXT_DIM,
            anchor="w"
        )
        hint2_label.pack(fill="x", padx=16, pady=(0, 4))

        self.sentence_entry = ModernEntry(sentence_card, placeholder="abbcde#")
        self.sentence_entry.pack(fill="x", padx=16, pady=(0, 8))
        self.sentence_entry.insert(0, "abbcde#")

        parse_btn = ModernButton(sentence_card, text="LR 分析", command=self._parse_sentence)
        parse_btn.pack(fill="x", padx=16, pady=(0, 12))

        # 状态/结果信息
        status_card = ModernCard(left_panel, title="分析状态")
        status_card.pack(fill="both", expand=True)

        self.status_text = ModernTextArea(status_card, height=150)
        self.status_text.pack(fill="both", expand=True, padx=16, pady=(0, 12))
        self._show_status("请输入文法并点击「构建分析表」开始。")

        # ===== 右侧面板 =====
        right_panel = ctk.CTkFrame(self, fg_color="transparent")
        right_panel.grid(row=0, column=1, sticky="nsew")
        right_panel.grid_rowconfigure(1, weight=1)

        # 标签页
        tab_frame = ctk.CTkFrame(right_panel, fg_color="transparent")
        tab_frame.pack(fill="x", pady=(0, 8))

        self.result_tabs = {}
        tab_names = ["LR分析原理", "文法产生式", "ACTION表", "GOTO表", "分析过程"]

        for i, name in enumerate(tab_names):
            btn = TabButton(tab_frame, text=name, active=(i == 0), width=100)
            btn.pack(side="left", padx=(0, 4))
            btn.configure(command=lambda n=name: self._switch_tab(n))
            self.result_tabs[name] = btn

        # 结果内容区
        self.result_container = ctk.CTkFrame(right_panel, fg_color=Theme.BG_TERTIARY, corner_radius=12)
        self.result_container.pack(fill="both", expand=True)

        self.result_frames = {}
        for name in tab_names:
            frame = ctk.CTkFrame(self.result_container, fg_color="transparent")
            text_area = ModernTextArea(frame)
            text_area.pack(fill="both", expand=True, padx=12, pady=12)
            self.result_frames[name] = {"frame": frame, "text": text_area}

        # 设置LR分析原理内容
        self._set_lr_theory()

        self._switch_tab("LR分析原理")

    def _set_lr_theory(self):
        """设置LR分析原理内容"""
        theory_text = """========================================
  LR分析器的基本思想
========================================

LR分析是一种自底向上的语法分析方法，其核心思想是：

1. L (Left-to-right): 从左到右扫描输入串
2. R (Rightmost derivation): 构造最右推导的逆过程（规范归约）

LR分析器使用两个栈：
- 状态栈：记录分析过程中的状态
- 符号栈：记录已识别的文法符号

分析过程通过查询两个表来决定动作：
- ACTION表：根据当前状态和输入符号决定移进或归约
- GOTO表：归约后根据栈顶状态和归约得到的非终结符决定下一状态

========================================
  LR分析器的工作过程
========================================

LR分析算法伪代码：

初始化：状态栈压入0，符号栈压入#，输入指针指向第一个符号

repeat
    令 S 为栈顶状态，a 为当前输入符号
    查询 ACTION[S, a]：

    case 移进 sj:
        将状态 j 和符号 a 压栈
        输入指针前移

    case 归约 rj (产生式 j: A -> β):
        从栈中弹出 |β| 个状态和符号
        令 S' 为当前栈顶状态
        将 GOTO[S', A] 和 A 压栈

    case 接受 acc:
        分析成功，返回

    case 错误:
        报告错误，返回
until 分析结束

========================================
  LR分析表说明
========================================

ACTION表动作类型：
- sj  : 移进，将状态j压入状态栈
- rj  : 用第j条产生式归约
- acc : 接受，分析成功
- 空  : 错误

GOTO表：
- 数字表示转移到的状态
- 空表示错误
"""
        self.result_frames["LR分析原理"]["text"].set_text(theory_text)

    def _switch_tab(self, tab_name: str):
        """切换标签页"""
        for name, data in self.result_frames.items():
            data["frame"].pack_forget()
            self.result_tabs[name].set_active(False)

        self.result_frames[tab_name]["frame"].pack(fill="both", expand=True)
        self.result_tabs[tab_name].set_active(True)

    def _build_table(self):
        """构建 LR 分析表"""
        grammar_str = self.grammar_entry.get().strip()
        if not grammar_str:
            self._show_status("请输入文法！", error=True)
            return

        try:
            self.lr_grammar = LRGrammar()
            self.lr_grammar.parse_grammar(grammar_str)

            self.result_frames["文法产生式"]["text"].set_text(self.lr_grammar.display())

            self.lr_table = LRTable(self.lr_grammar)
            self.lr_table.initialize_table()

            # 分别显示ACTION表和GOTO表
            table_display = self.lr_table.display()
            # 分割显示
            self.result_frames["ACTION表"]["text"].set_text(self._get_action_table_display())
            self.result_frames["GOTO表"]["text"].set_text(self._get_goto_table_display())

            status_msg = "LR分析表构建完成！\n\n"
            status_msg += f"非终结符: {{{', '.join(sorted(self.lr_grammar.non_terminals))}}}\n"
            status_msg += f"终结符: {{{', '.join(sorted(self.lr_grammar.terminals))}}}\n"
            status_msg += f"产生式数量: {len(self.lr_grammar.productions)}\n"
            status_msg += f"状态数量: 10"
            self._show_status(status_msg, success=True)

            self._switch_tab("文法产生式")

        except Exception as e:
            self._show_status(f"构建错误：{str(e)}", error=True)

    def _get_action_table_display(self) -> str:
        """获取ACTION表显示"""
        lines = []
        lines.append("=" * 60)
        lines.append("  ACTION 表")
        lines.append("=" * 60)
        lines.append("")
        lines.append("动作说明：")
        lines.append("  sj  - 移进，转到状态 j")
        lines.append("  rj  - 用产生式 j 归约")
        lines.append("  acc - 接受")
        lines.append("  空  - 错误")
        lines.append("")

        terminals = ['a', 'b', 'c', 'd', 'e', '#']
        col_width = 8

        header = f"{'状态':^6}|"
        for t in terminals:
            header += f"{t:^{col_width}}|"
        lines.append("-" * len(header))
        lines.append(header)
        lines.append("-" * len(header))

        for state in range(10):
            row = f"{state:^6}|"
            for t in terminals:
                action = self.lr_table.get_action(state, t)
                row += f"{action:^{col_width}}|"
            lines.append(row)
        lines.append("-" * len(header))

        return '\n'.join(lines)

    def _get_goto_table_display(self) -> str:
        """获取GOTO表显示"""
        lines = []
        lines.append("=" * 40)
        lines.append("  GOTO 表")
        lines.append("=" * 40)
        lines.append("")
        lines.append("说明：数字表示转移到的状态")
        lines.append("")

        non_terminals = ['S', 'A', 'B']
        col_width = 8

        header = f"{'状态':^6}|"
        for nt in non_terminals:
            header += f"{nt:^{col_width}}|"
        lines.append("-" * len(header))
        lines.append(header)
        lines.append("-" * len(header))

        for state in range(10):
            row = f"{state:^6}|"
            for nt in non_terminals:
                goto = self.lr_table.get_goto(state, nt)
                cell = str(goto) if goto >= 0 else ""
                row += f"{cell:^{col_width}}|"
            lines.append(row)
        lines.append("-" * len(header))

        return '\n'.join(lines)

    def _parse_sentence(self):
        """LR 分析"""
        if not self.lr_table:
            self._show_status("请先构建LR分析表！", error=True)
            return

        sentence = self.sentence_entry.get().strip()
        if not sentence:
            self._show_status("请输入待分析的句子！", error=True)
            return

        try:
            analyzer = LRAnalyzer(self.lr_grammar, self.lr_table)
            success, steps = analyzer.parse(sentence)

            self.result_frames["分析过程"]["text"].set_text(analyzer.display_steps())

            if success:
                self._show_status(f"句子 '{sentence}' 分析成功！\n\n分析步骤数: {len(steps)}\n结果: 接受", success=True)
            else:
                self._show_status(f"句子 '{sentence}' 分析失败！\n\n请检查输入句子是否符合文法。", error=True)

            self._switch_tab("分析过程")

        except Exception as e:
            self._show_status(f"分析错误：{str(e)}", error=True)

    def _show_status(self, message: str, success: bool = False, error: bool = False):
        """显示状态信息"""
        self.status_text.configure(state="normal")
        self.status_text.delete("1.0", "end")
        self.status_text.insert("1.0", message)
        self.status_text.configure(state="disabled")


# ==================== 主应用 ====================
class CompilerApp(ctk.CTk):
    """主应用窗口"""
    def __init__(self):
        super().__init__()

        # 窗口配置
        self.title("编译原理实验 - LL(1)与LR语法分析器")
        self.geometry("1280x800")
        self.minsize(1100, 700)

        # 设置主题
        ctk.set_appearance_mode("dark")
        self.configure(fg_color=Theme.BG_PRIMARY)

        self._create_ui()

    def _create_ui(self):
        """创建界面"""
        # ===== 顶部标题栏 =====
        header = ctk.CTkFrame(self, fg_color=Theme.BG_SECONDARY, height=60, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)

        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left", padx=24, pady=12)

        # 橙色圆点装饰
        dot = ctk.CTkLabel(
            title_frame,
            text="●",
            font=(Theme.FONT_FAMILY, 16),
            text_color=Theme.ACCENT
        )
        dot.pack(side="left", padx=(0, 8))

        title = ctk.CTkLabel(
            title_frame,
            text="编译原理实验",
            font=(Theme.FONT_FAMILY_CN, Theme.FONT_SIZE_TITLE, "bold"),
            text_color=Theme.TEXT_PRIMARY
        )
        title.pack(side="left")

        subtitle = ctk.CTkLabel(
            title_frame,
            text="  LL(1) & LR 语法分析器",
            font=(Theme.FONT_FAMILY_CN, Theme.FONT_SIZE_BODY),
            text_color=Theme.TEXT_SECONDARY
        )
        subtitle.pack(side="left")

        # 右侧说明
        info_label = ctk.CTkLabel(
            header,
            text="设计 LL(1) 文法的词法编译器 | 设计 LR 词法编译器",
            font=(Theme.FONT_FAMILY_CN, Theme.FONT_SIZE_SMALL),
            text_color=Theme.TEXT_DIM
        )
        info_label.pack(side="right", padx=24)

        # ===== 导航标签 =====
        nav_frame = ctk.CTkFrame(self, fg_color=Theme.BG_SECONDARY, height=50, corner_radius=0)
        nav_frame.pack(fill="x")
        nav_frame.pack_propagate(False)

        nav_inner = ctk.CTkFrame(nav_frame, fg_color="transparent")
        nav_inner.pack(side="left", padx=24, pady=8)

        self.nav_buttons = {}

        ll1_btn = TabButton(nav_inner, text="LL(1) 分析器", active=True, width=140)
        ll1_btn.pack(side="left", padx=(0, 8))
        ll1_btn.configure(command=lambda: self._switch_page("ll1"))
        self.nav_buttons["ll1"] = ll1_btn

        lr_btn = TabButton(nav_inner, text="LR 分析器", active=False, width=140)
        lr_btn.pack(side="left")
        lr_btn.configure(command=lambda: self._switch_page("lr"))
        self.nav_buttons["lr"] = lr_btn

        # 分隔线
        separator = ctk.CTkFrame(self, height=1, fg_color=Theme.BORDER)
        separator.pack(fill="x")

        # ===== 主内容区 =====
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, padx=24, pady=16)

        # 创建页面
        self.pages = {}
        self.pages["ll1"] = LL1Page(self.content_frame)
        self.pages["lr"] = LRPage(self.content_frame)

        # 默认显示 LL(1) 页面
        self._switch_page("ll1")

        # ===== 底部状态栏 =====
        footer = ctk.CTkFrame(self, fg_color=Theme.BG_SECONDARY, height=32, corner_radius=0)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        footer_text = ctk.CTkLabel(
            footer,
            text="编译原理课程实验  |  LL(1) 与 LR 语法分析器可视化工具  |  Claude Code 风格界面",
            font=(Theme.FONT_FAMILY_CN, Theme.FONT_SIZE_SMALL),
            text_color=Theme.TEXT_DIM
        )
        footer_text.pack(side="left", padx=24, pady=6)

    def _switch_page(self, page_name: str):
        """切换页面"""
        for name, page in self.pages.items():
            page.pack_forget()
            self.nav_buttons[name].set_active(False)

        self.pages[page_name].pack(fill="both", expand=True)
        self.nav_buttons[page_name].set_active(True)


def main():
    """主函数"""
    app = CompilerApp()
    app.mainloop()


if __name__ == "__main__":
    main()
