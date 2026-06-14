# Copyright (c) Microsoft. All rights reserved.
"""字段提取器 - 从发票/支票文本中提取关键字段"""
import re
from dataclasses import dataclass


@dataclass
class InvoiceFields:
    """发票字段"""
    invoice_no: str = ""
    date: str = ""
    amount: str = ""
    buyer: str = ""
    seller: str = ""
    products: str = ""


class FieldExtractor:
    """发票字段提取器"""

    def extract(self, text: str) -> InvoiceFields:
        """从文本中提取字段"""
        fields = InvoiceFields()
        lines = [l.strip() for l in text.split("\n") if l.strip()]

        fields.date = self._extract_date(text)
        fields.amount = self._extract_amount(text)
        fields.invoice_no = self._extract_invoice_no(text)
        fields.buyer = self._extract_buyer(text, lines)
        fields.seller = self._extract_seller(text, lines)
        fields.products = "\n".join(lines)

        return fields

    def _extract_date(self, text: str) -> str:
        """提取日期 - 优先找 YYYY-MM-DD 格式"""
        # 直接找 YYYY-MM-DD
        match = re.search(r"(20\d{2})-(\d{1,2})-(\d{1,2})", text)
        if match:
            return f"{match.group(1)}-{int(match.group(2)):02d}-{int(match.group(3)):02d}"

        # 找 YYYY.MM.DD
        match = re.search(r"(20\d{2})\.(\d{1,2})\.(\d{1,2})", text)
        if match:
            return f"{match.group(1)}-{int(match.group(2)):02d}-{int(match.group(3)):02d}"

        # 找 "YYYY X:XX" 格式 (如 2021 4:04)
        match = re.search(r"(20\d{1,2})[\s\-\.](\d{1,2})[\:\.](\d{1,2})", text)
        if match:
            return f"{match.group(1)}-{int(match.group(2)):02d}-{int(match.group(3)):02d}"

        return ""

    def _extract_amount(self, text: str) -> str:
        """提取金额 - 优先找百分比后的数字"""
        # 找 "XX.XX%" 格式
        match = re.search(r"(\d+\.\d{2})\s*%", text)
        if match:
            return match.group(1)

        # 找 "AMOUNT" 或 "金额" 后面的数字
        match = re.search(r"(?:AMOUNT|金额)[：:\s]*[\$\¥￥]?\s*(\d+\.\d{2})", text, re.IGNORECASE)
        if match:
            return match.group(1)

        # 找最大的小数金额（1-9999）
        amounts = re.findall(r"\d+\.\d{2}", text)
        valid = [float(a) for a in amounts if 1 <= float(a) <= 9999]
        if valid:
            return str(max(valid))

        return ""

    def _extract_invoice_no(self, text: str) -> str:
        """提取发票号/参考号"""
        # 找 "#" 后的数字
        match = re.search(r"#\s*(\d{6,})", text)
        if match:
            return match.group(1)

        # 找连续10位以上数字
        match = re.search(r"(\d{10,})", text)
        if match:
            return match.group(1)

        return ""

    def _extract_buyer(self, text: str, lines: list) -> str:
        """提取买方/账户信息"""
        match = re.search(r"(?:PAY|TO)[：:\s]*(.+?)(?:\n|$)", text, re.IGNORECASE)
        if match:
            return match.group(1).strip()[:100]

        for line in lines[:5]:
            if len(line) > 3 and not line[0].isdigit():
                return line[:100]

        return ""

    def _extract_seller(self, text: str, lines: list) -> str:
        """提取卖方/银行信息"""
        match = re.search(r"(?:FROM|BANK)[：:\s]*(.+?)(?:\n|$)", text, re.IGNORECASE)
        if match:
            return match.group(1).strip()[:100]

        if len(lines) > 1:
            return lines[1][:100]

        return ""