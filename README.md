# 编译原理实验 - LL(1) 与 LR 语法分析器

一个功能完整的语法分析器可视化工具，实现了 LL(1) 和 LR 两种经典的语法分析算法，并提供现代化的图形用户界面。

## 项目简介

本项目是编译原理课程实验的实现，主要包含两部分内容：

1. **LL(1) 语法分析器** - 自顶向下的预测分析
2. **LR 语法分析器** - 自底向上的移进-归约分析

项目采用 Python 语言开发，使用 CustomTkinter 库构建现代风格的深色主题 GUI 界面。

## 功能特性

### LL(1) 分析器

- 文法输入与解析
- 自动计算 FIRST 集
- 自动计算 FOLLOW 集
- 自动计算 SELECT 集
- LL(1) 文法判定
- LL(1) 分析表构建
- 表驱动的预测分析
- 语法树构建与可视化
- 分析过程步骤展示

### LR 分析器

- LR 文法输入与解析
- ACTION 表展示
- GOTO 表展示
- LR 分析算法实现
- 移进-归约过程可视化
- 分析过程步骤展示

### 用户界面

- 现代深色主题设计（Claude Code 风格）
- 标签页切换
- 实时状态反馈
- 格式化的表格展示
- 树形结构的语法树显示

## 项目结构

```
Lexical_compiler/
├── gui_app.py              # 主程序入口，GUI界面实现
├── ll1_parser/             # LL(1) 分析器模块
│   ├── __init__.py         # 模块导出
│   ├── grammar.py          # 文法处理（产生式、文法类）
│   ├── first_follow.py     # FIRST/FOLLOW/SELECT 集计算
│   ├── ll1_table.py        # LL(1) 分析表构建
│   ├── predictive_parser.py # 预测分析器
│   └── syntax_tree.py      # 语法树构建
├── lr_parser/              # LR 分析器模块
│   ├── __init__.py         # 模块导出
│   ├── lr_grammar.py       # LR 文法处理
│   ├── lr_table.py         # LR 分析表（ACTION/GOTO）
│   └── lr_analyzer.py      # LR 分析器
├── utils/                  # 工具模块
│   ├── __init__.py
│   └── display.py          # 显示工具
└── venv/                   # Python 虚拟环境
```

## 环境要求

- Python 3.8+
- CustomTkinter

## 安装与运行

### 1. 克隆项目

```bash
git clone <repository-url>
cd Lexical_compiler
```

### 2. 创建虚拟环境（可选）

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install customtkinter
```

### 4. 运行程序

```bash
python gui_app.py
```

## 使用说明

### LL(1) 分析器使用

1. **输入文法**
   - 格式：`E->TE', E'->+TE'|ε, T->FT', T'->*FT'|ε, F->(E)|i`
   - 多个产生式用逗号分隔
   - 同一非终结符的多个候选式用 `|` 分隔
   - 空串使用 `ε` 表示
   - 非终结符使用大写字母（可带撇号如 `E'`）

2. **点击「分析文法」**
   - 系统将自动计算 FIRST、FOLLOW、SELECT 集
   - 判断是否为 LL(1) 文法
   - 若是 LL(1) 文法，则构建分析表

3. **输入句子**
   - 格式：`i*i+i#`
   - 句子应以 `#` 结尾

4. **点击「预测分析」**
   - 查看分析过程的每一步
   - 查看生成的语法树

### LR 分析器使用

1. **输入文法**
   - 格式：`(1)S->aAcBe (2)A->b (3)A->Ab (4)B->d`
   - 产生式需要编号

2. **点击「构建分析表」**
   - 查看 ACTION 表和 GOTO 表

3. **输入句子**
   - 格式：`abbcde#`
   - 句子应以 `#` 结尾

4. **点击「LR 分析」**
   - 查看移进-归约的每一步过程

## 测试数据

### LL(1) 测试数据

**文法 G：**
```
E -> TE'
E' -> +TE' | ε
T -> FT'
T' -> *FT' | ε
F -> (E) | i
```

**输入格式：**
```
E->TE', E'->+TE'|ε, T->FT', T'->*FT'|ε, F->(E)|i
```

**测试句子：** `i*i+i#`

### LR 测试数据

**文法 G[S]：**
```
(1) S -> aAcBe
(2) A -> b
(3) A -> Ab
(4) B -> d
```

**输入格式：**
```
(1)S->aAcBe (2)A->b (3)A->Ab (4)B->d
```

**测试句子：** `abbcde#`

## 核心算法说明

### FIRST 集算法

对于文法符号 X，FIRST(X) 的计算规则：

1. 若 X 是终结符，则 FIRST(X) = {X}
2. 若 X 是非终结符，且有产生式 X → Y₁Y₂...Yₖ：
   - 将 FIRST(Y₁) - {ε} 加入 FIRST(X)
   - 若 ε ∈ FIRST(Y₁)，再将 FIRST(Y₂) - {ε} 加入，以此类推
   - 若所有 Yᵢ 的 FIRST 集都包含 ε，则将 ε 加入 FIRST(X)

### FOLLOW 集算法

对于非终结符 A，FOLLOW(A) 的计算规则：

1. 将 # 加入 FOLLOW(S)，其中 S 是开始符号
2. 对于产生式 A → αBβ：
   - 将 FIRST(β) - {ε} 加入 FOLLOW(B)
   - 若 ε ∈ FIRST(β) 或 β 为空，将 FOLLOW(A) 加入 FOLLOW(B)

### SELECT 集算法

对于产生式 A → α：

- 若 ε ∉ FIRST(α)，则 SELECT(A → α) = FIRST(α)
- 若 ε ∈ FIRST(α)，则 SELECT(A → α) = (FIRST(α) - {ε}) ∪ FOLLOW(A)

### LL(1) 文法判定

文法 G 是 LL(1) 文法当且仅当：对于同一非终结符的任意两个产生式 A → α | β，有：
```
SELECT(A → α) ∩ SELECT(A → β) = ∅
```

### LR 分析算法

```
初始化：状态栈压入 0，符号栈压入 #
repeat
    令 S 为栈顶状态，a 为当前输入符号
    查询 ACTION[S, a]：

    case 移进 sj:
        将状态 j 和符号 a 压栈
        输入指针前移

    case 归约 rj (产生式 j: A → β):
        从栈中弹出 |β| 个状态和符号
        令 S' 为当前栈顶状态
        将 GOTO[S', A] 和 A 压栈

    case 接受 acc:
        分析成功

    case 错误:
        报告错误
until 分析结束
```

## 界面预览

程序采用现代深色主题设计，包含：

- **标题栏**：显示项目名称和说明
- **导航栏**：在 LL(1) 和 LR 分析器之间切换
- **左侧面板**：文法输入、句子输入、状态显示
- **右侧面板**：多标签页展示分析结果
  - LL(1)：文法信息、FIRST集、FOLLOW集、SELECT集、分析表、分析过程、语法树
  - LR：LR分析原理、文法产生式、ACTION表、GOTO表、分析过程

## 技术实现

- **编程语言**：Python 3
- **GUI 框架**：CustomTkinter（基于 Tkinter 的现代化封装）
- **设计模式**：面向对象设计，模块化架构
- **算法实现**：迭代不动点算法计算集合

## 注意事项

1. 输入文法时请确保格式正确，否则可能解析失败
2. 非终结符必须使用大写字母（可带撇号）
3. 终结符使用小写字母或特殊符号
4. 句子必须以 `#` 作为结束标记
5. LL(1) 分析仅适用于 LL(1) 文法

## 许可证

本项目仅供学习和教育目的使用。

## 作者

编译原理课程实验项目
