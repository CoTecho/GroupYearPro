# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

QQ群聊年度报告生成器 - 基于Python的聊天记录分析与可视化工具，支持从QQ导出的文本文件或QQNT数据库中提取并分析聊天记录，生成词云和统计图表。

## 常用命令

```bash
# 运行2024年数据分析（主入口）
cd Old && python QGroupMain.py

# 运行2023年数据分析
cd Old && python main.py

# 安装依赖（无requirements.txt，手动安装）
pip install jieba wordcloud matplotlib seaborn pillow numpy
```

## 架构概览

```
GroupYearPro/
├── Old/                    # 核心分析模块（文本文件解析版）
│   ├── QGroupMain.py       # 2024年主入口 - CMsgReader/CMsgData类
│   ├── main.py             # 2023年主入口 - 函数式实现
│   ├── cloudbuilder.py     # 词云生成器 - BuildCloud()
│   ├── readtxt.py          # 文本解析工具
│   └── *.txt/*.ttf         # 停词表和字体资源
├── data/                   # QQNT数据库存储
│   ├── 2025/nt_msg.db      # SQLCipher加密数据库
│   └── README.md           # 数据库解密导出详细指南
└── .spec-workflow/         # 文档模板系统
```

## 核心业务流程

```
原始.txt文件 → CMsgReader.ReadFile() → List[CMsgData]
    → BuildAtDict() + Wash() (数据清洗)
    → MsgFilter(year/month/member) (条件筛选)
    → GetCutList() (jieba分词)
    → cloudbuilder.BuildCloud() → 词云图片(4K)
```

## 代码约定

### 命名规范（匈牙利命名法）
- 类名: `C` 前缀（`CMain`, `CMsgReader`, `CMsgData`）
- 成员变量: `m_` 前缀（`m_lMsgData`, `m_dAtDict`）
- 类型前缀: `l`=列表, `d`=字典, `s`=字符串, `o`=对象, `i`=整数

### 消息格式正则
```python
# 消息头: "2024-01-15 14:23:45 张三(1234567)"
MSG_HEAD = r"^(\d+-\d+-\d+) (\d+:\d+:\d+) (.+)(\([^)]*\)|<[^>]*>)$"
```

## 关键配置位置

| 配置项 | 文件位置 | 行号 |
|-------|---------|-----|
| 数据源路径 | `Old/QGroupMain.py` | 252 |
| 群名称 | `Old/QGroupMain.py` | 268 |
| 成员ID映射 | `Old/QGroupMain.py` | 24-39 (`MEMBER_DATA`字典) |
| 词云尺寸 | `Old/cloudbuilder.py` | 62-64 |
| 停词表 | `Old/StopW.txt` | - |
| 字体文件 | `Old/LXGWWenKai-Regular.ttf` | - |

## 技术债注意事项

1. **硬编码配置**: 成员映射、文件路径散布在代码中，未外部化
2. **缺少依赖声明**: 无 `requirements.txt` 或 `pyproject.toml`
3. **无自动化测试**: 完全依赖手动验证
4. **异常处理不足**: 文件读取/编码错误时直接崩溃
5. **数据库集成未完成**: `data/` 模块仅有手动导出指南，无自动化脚本
