# Copyright (c) Microsoft. All rights reserved.
"""Invoice to Excel Streamlit Web Application"""
import io
from typing import List

import pandas as pd
import streamlit as st
from openpyxl import Workbook

from invoice_processor import OCREngine, FieldExtractor


def get_file_type(filename: str) -> str:
    """从文件名获取文件类型"""
    ext = filename.lower().split(".")[-1]
    if ext in ("pdf", "jpg", "jpeg", "png"):
        return ext
    return ""


def process_invoice(file, ocr_engine: OCREngine, extractor: FieldExtractor) -> dict:
    """处理单个发票文件"""
    # 读取文件内容
    file.seek(0)
    data = file.read()
    file_type = get_file_type(file.name)

    # 提取文字
    text = ocr_engine.extract_text(data, file_type)

    # 提取字段
    fields = extractor.extract(text)

    return {
        "filename": file.name,
        "invoice_no": fields.invoice_no,
        "date": fields.date,
        "amount": fields.amount,
        "buyer": fields.buyer,
        "seller": fields.seller,
        "products": fields.products,
        "text": text,
    }


def to_excel(data_list: List[dict]) -> bytes:
    """将数据转换为 Excel"""
    df = pd.DataFrame(data_list)

    # 选择要导出的列
    export_df = df[["filename", "invoice_no", "date", "amount", "buyer", "seller", "products"]]

    # 写入 Excel
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        export_df.to_excel(writer, index=False, sheet_name="发票")

    return buffer.getvalue()


# Streamlit 页面配置
st.set_page_config(page_title="发票转Excel", page_icon="📄")

# 标题
st.title("📄 发票转Excel")
st.markdown("从发票（PDF、图片）中提取关键字段，导出到 Excel")

# 初始化引擎
if "ocr_engine" not in st.session_state:
    st.session_state.ocr_engine = OCREngine()
if "extractor" not in st.session_state:
    st.session_state.extractor = FieldExtractor()
if "results" not in st.session_state:
    st.session_state.results = []

# 上传区域
st.header("📤 上传发票")
uploaded_files = st.file_uploader(
    "选择发票文件（支持 PDF, JPG, PNG）",
    type=["pdf", "jpg", "jpeg", "png"],
    accept_multiple_files=True,
)

# 处理按钮
if st.button("🚀 开始处理", disabled=not uploaded_files):
    results = []
    errors = []
    progress_bar = st.progress(0)

    for i, file in enumerate(uploaded_files):
        try:
            result = process_invoice(
                file,
                st.session_state.ocr_engine,
                st.session_state.extractor,
            )
            results.append(result)
        except Exception as e:
            errors.append((file.name, str(e)))
            st.error(f"处理 {file.name} 失败: {e}")

        progress_bar.progress((i + 1) / len(uploaded_files))

    st.session_state.results = results

    # 显示处理统计
    if results or errors:
        st.success(f"处理完成：成功 {len(results)} 个，失败 {len(errors)} 个")

# 显示结果
if st.session_state.results:
    st.header("📊 处理结果")

    # 转换为 DataFrame 显示
    df = pd.DataFrame(st.session_state.results)
    display_df = df[["filename", "invoice_no", "date", "amount", "buyer", "seller"]]
    st.dataframe(display_df, use_container_width=True)

    # 导出 Excel
    if st.button("💾 导出Excel"):
        excel_data = to_excel(st.session_state.results)
        st.download_button(
            label="📥 下载Excel",
            data=excel_data,
            file_name="invoices.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

# 说明
st.markdown("---")
st.caption("""
**使用说明:**
1. 上传发票文件（支持 PDF, JPG, PNG）
2. 点击"开始处理"
3. 查看提取结果
4. 点击"导出Excel"下载
""")