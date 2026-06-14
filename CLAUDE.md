# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Invoice to Excel agent - 从发票（PDF、图片）中提取关键字段并导出到 Excel 的 Web 应用。

## Commands

```bash
# 安装依赖
pip install -r requirements.txt

# 运行应用
streamlit run src/app.py

# 运行测试
pytest tests/
```

## Project Structure

```
my-agent-platform/
├── src/
│   ├── app.py              # Streamlit Web 应用
│   └── invoice_processor/
│       ├── ocr_engine.py     # OCR 引擎
│       └── field_extractor.py # 字段提取器
├── tests/                 # 测试
├── docs/                  # 设计文档
├── pyproject.toml
└── requirements.txt
```

## Key Conventions

- 使用 Streamlit 构建 Web 界面
- 使用 pytesseract 进行 OCR
- 使用 pdfplumber 解析 PDF
- 使用 Pandas + openpyxl 导出 Excel