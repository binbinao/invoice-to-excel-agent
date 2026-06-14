# 发票转Excel Agent - 开发指南

**版本:** 0.1.0
**更新日期:** 2026-06-14

---

## 1. 项目概述

这是一个基于 Web 的发票处理工具，可以从图片（JPG/PNG）和 PDF 文件中自动识别并提取关键字段，将数据汇总导出到 Excel 文件中。

### 核心功能

- 支持多种格式：PDF、JPG、PNG
- OCR 文字识别（Tesseract）
- 自动字段提取：日期、金额、发票号、买方、卖方
- 批量处理多张发票
- Excel 导出

---

## 2. 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                    Streamlit Web 应用                      │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────┐    ┌──────────────┐    ┌────────────┐  │
│  │  文件上传    │───▶│  处理引擎    │───▶│  结果展示   │  │
│  │  UI 组件    │    │  (Processor) │    │  DataFrame │  │
│  └──────────────┘    └──────────────┘    └────────────┘  │
│         │                   │                   │                │
│         ▼                   ▼                   ▼                │
│  ┌──────────────────────────────────────────────────┐    │
│  │              OCR 引擎层                          │    │
│  │  ┌─────────────┐      ┌─────────────┐           │    │
│  │  │ Tesseract  │      │ pdfplumber │           │    │
│  │  │ (图片OCR) │      │ (PDF解析)  │           │    │
│  │  └─────────────┘      └─────────────┘           │    │
│  └──────────────────────────────────────────────────┘    │
│                         │                               │
│                         ▼                               │
│  ┌──────────────────────────────────────────────────┐    │
│  │              字段提取层                          │    │
│  │  ┌─────────────────────────────────────────┐     │    │
│  │  │         正则表达式匹配                  │     │    │
│  │  │  - 发票号    - 日期    - 金额           │     │    │
│  │  │  - 买方      - 卖方                     │     │    │
│  │  └─────────────────────────────────────────┘     │    │
│  └──────────────────────────────────────────────────┘    │
│                         │                               │
│                         ▼                               │
│  ┌──────────────────────────────────────────────────┐    │
│  │              Excel 导出层                        │    │
│  │           Pandas + OpenPyXL                     │    │
│  └──────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

### 技术栈

| 层级 | 技术 |
|------|------|
| Web 框架 | Streamlit |
| OCR | Tesseract |
| PDF 解析 | pdfplumber |
| 数据处理 | Pandas |
| Excel 导出 | openpyxl |

---

## 3. 项目结构

```
my-agent-platform/
├── src/
│   ├── app.py                      # Streamlit 主应用
│   └── invoice_processor/
│       ├── __init__.py
│       ├── ocr_engine.py          # OCR 引擎
│       └── field_extractor.py    # 字段提取器
├── tests/
│   └── test_field_extractor.py
├── docs/
│   ├── 2026-06-13-invoice-to-excel-design.md  # 设计文档
│   └── DEVELOPMENT_GUIDE.md    # 本指南
├── pyproject.toml
├── requirements.txt
├── README.md
└── CLAUDE.md
```

---

## 4. 核心模块

### 4.1 OCR 引擎 (`ocr_engine.py`)

负责从图片和 PDF 中提取文字。

```python
from src.invoice_processor import OCREngine

engine = OCREngine()

# 从图片提取
text = engine.extract_text(image_data, 'jpeg')

# 从 PDF 提取
text = engine.extract_text(pdf_data, 'pdf')
```

**关键实现：**
- 使用 subprocess 调用 tesseract 命令行（避免编码问题）
- 临时文件保存在项目目录（避免 /tmp 权限问题）
- 支持 JPEG、PNG、PDF 格式

### 4.2 字段提取器 (`field_extractor.py`)

从识别的文本中提取关键字段。

```python
from src.invoice_processor import FieldExtractor

extractor = FieldExtractor()
fields = extractor.extract(text)

# 访问提取的字段
print(fields.date)      # 日期
print(fields.amount)   # 金额
print(fields.invoice_no)  # 发票号
print(fields.buyer)    # 买方
print(fields.seller)   # 卖方
```

**提取规则：**
- 日期：YYYY-MM-DD, YYYY.MM.DD, YYYY X:XX 格式
- 金额：百分比数字、最大小数金额
- 发票号：#开头的数字、连续10位以上数字

### 4.3 Streamlit 应用 (`app.py`)

Web 界面，提供文件上传、处理、导出功能。

```bash
# 启动应用
streamlit run src/app.py
```

---

## 5. 本地开发

### 5.1 环境准备

```bash
# 1. 克隆项目
cd my-agent-platform

# 2. 安装依赖
pip install -r requirements.txt

# 3. 安装 Tesseract OCR
# macOS
brew install tesseract
brew install tesseract-lang

# Ubuntu
sudo apt install tesseract-ocr tesseract-ocr-chi-sim
```

### 5.2 运行

```bash
# 方式1：直接运行
streamlit run src/app.py

# 方式2：指定端口
streamlit run src/app.py --server.port 8501
```

### 5.3 测试

```bash
# 运行单元测试
pytest tests/

# 测试 OCR 模块
python3 -c "
from src.invoice_processor import OCREngine
engine = OCREngine()
text = engine.extract_text(open('test.jpg', 'rb').read(), 'jpeg')
print(text)
"
```

---

## 6. 已知问题和限制

### 6.1 当前限制

- **OCR 识别率**：Tesseract 对手写体识别效果有限
- **字段提取**：依赖固定格式的正则匹配，不同模板可能失败
- **图片质量**：模糊或倾斜的图片识别效果差
- **语言支持**：目前主要支持英文，中文需要额外配置

### 6.2 常见问题

| 问题 | ��因 | 解决方案 |
|------|------|----------|
| OCR 返回空 | Tesseract 未安装 | 安装 tesseract 和 tesseract-lang |
| 字段提取为空 | 格式不匹配 | 调整正则表达式 |
| 中文乱码 | 编码问题 | 使用 subprocess 调用 |

---

## 7. 下一步开发方向

### 7.1 高优先级

#### 支持中文 OCR
```python
# 在 tesseract 调用中添加中文语言
result = subprocess.run(
    ["tesseract", temp_path, "stdout", "-l", "chi_sim+eng"],
    ...
)
```

**需要：**
- 安装中文语言包：`brew install tesseract-lang`（已安装）
- 或下载更多语言数据

#### 改进字段提取
- 添加更多模板支持
- 支持自定义字段映射
- 提供手动编辑修正界面

#### PDF 表单解析
- 使用 pdfplumber 提取表格
- 识别 PDF 表单字段

### 7.2 中优先级

#### 云端 OCR API
- Azure Computer Vision
- Google Cloud Vision
- AWS Textract

**优势：** 识别率更高
**劣势：** 需要 API 密钥，有成本

```python
# 示例：Azure OCR
from azure.ai.formrecognizer import DocumentAnalysisClient

client = DocumentAnalysisClient(endpoint, credential)
poller = client.begin_analyze_document_from_url(model_id, file_url)
result = poller.result()
```

#### 模板系统
- 创建可配置的发票模板
- 支持自定义字段映射规则

#### 批量处理优化
- 进度条
- 并行处理
- 错误日志

### 7.3 低优先级

#### 导出格式扩展
- CSV 导出
- JSON 导出
- 数据库导出

#### 报告生成
- 汇总统计
- 图表展示

#### API 接口
- REST API
- Webhook 支持

---

## 8. 贡献指南

### 代码规范

- 使用 Python 3.10+
- 遵循 PEP 8
- 添加类型注解
- 包含测试

### 提交规范

```bash
# 提交前检查
python3 -m pytest tests/
```

---

## 9. 参考资料

- [Streamlit 文档](https://docs.streamlit.io/)
- [Tesseract 文档](https://tesseract.project.pages.dev/)
- [pdfplumber 文档](https://github.com/jsvine/pdfplumber)
- [Pandas 文档](https://pandas.pydata.org/)

---

## 10. 许可证

MIT License