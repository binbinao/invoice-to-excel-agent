# Invoice to Excel Agent

从发票（PDF、图片）中提取关键字段，并导出到 Excel 文件的 Web 应用。

## 功能

- 支持 PDF、图片（JPG/PNG）格式的发票
- 自动提取关键字段：发票号、日期、金额、买方、卖方、商品明细
- 多发票汇总导出到单个 Excel
- Web 界面操作

## 安装

```bash
pip install -r requirements.txt
```

## 使用

```bash
streamlit run src/app.py
```

## 依赖

- Tesseract OCR（需单独安装）
  - macOS: `brew install tesseract`
  - Ubuntu: `sudo apt install tesseract-ocr`