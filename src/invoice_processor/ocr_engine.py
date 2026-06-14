# Copyright (c) Microsoft. All rights reserved.
"""OCR 引擎 - 从图片和 PDF 提取文字"""
import io
import os
import subprocess
from typing import Optional

import pdfplumber


class OCREngine:
    """发票文字提取引擎"""

    # 项目目录作为临时文件目录（tesseract在/tmp有权限问题）
    # __file__ = ocr_engine.py, parent = invoice_processor, grandparent = project root
    TEMP_DIR = os.path.dirname(os.path.abspath(__file__))

    def __init__(self, tesseract_cmd: Optional[str] = None):
        """初始化 OCR 引擎

        Args:
            tesseract_cmd: Tesseract 可执行文件路径（可选）
        """
        self.tesseract_cmd = tesseract_cmd or "tesseract"

    def _get_temp_path(self, ext: str = "png") -> str:
        """获取临时文件路径"""
        return os.path.join(self.TEMP_DIR, f"temp_invoice.{ext}")

    def extract_text_from_image(self, image_data: bytes) -> str:
        """从图片提取文字

        Args:
            image_data: 图片二进制数据

        Returns:
            提取的文本
        """
        # 保存到项目目录的临时文件
        temp_path = self._get_temp_path("png")
        with open(temp_path, "wb") as f:
            f.write(image_data)

        # 使用subprocess调用tesseract（中英混合识别）
        result = subprocess.run(
            [self.tesseract_cmd, temp_path, "stdout", "-l", "chi_sim+eng", "--psm", "6"],
            capture_output=True,
        )

        # 清理临时文件
        try:
            os.remove(temp_path)
        except OSError:
            pass

        # 处理输出编码
        if result.stdout:
            try:
                return result.stdout.decode("utf-8")
            except UnicodeDecodeError:
                return result.stdout.decode("latin-1")
        return ""

    def extract_text_from_pdf(self, pdf_data: bytes) -> str:
        """从 PDF 提取文字

        Args:
            pdf_data: PDF 二进制数据

        Returns:
            提取的文本
        """
        text_parts = []
        with pdfplumber.open(io.BytesIO(pdf_data)) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)
        return "\n".join(text_parts)

    def extract_text(self, data: bytes, file_type: str) -> str:
        """根据文件类型提取文字

        Args:
            data: 文件二进制数据
            file_type: 文件类型 ("pdf", "jpg", "png", "jpeg")

        Returns:
            提取的文本
        """
        file_type = file_type.lower()
        if file_type == "pdf":
            return self.extract_text_from_pdf(data)
        elif file_type in ("jpg", "jpeg", "png"):
            return self.extract_text_from_image(data)
        else:
            raise ValueError(f"不支持的文件类型: {file_type}")