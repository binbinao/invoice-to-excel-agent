# Copyright (c) Microsoft. All rights reserved.
"""Tests for field extractor"""
import pytest
from invoice_processor import FieldExtractor


def test_extract_invoice_no():
    """测试发票号提取"""
    extractor = FieldExtractor()
    text = "发票号: 1234567890123456"
    fields = extractor.extract(text)
    assert fields.invoice_no == "1234567890123456"


def test_extract_date():
    """测试日期提取"""
    extractor = FieldExtractor()
    text = "开票日期: 2024年6月13日"
    fields = extractor.extract(text)
    assert fields.date == "2024-06-13"


def test_extract_amount():
    """测试金额提取"""
    extractor = FieldExtractor()
    text = "金额: ¥100.50"
    fields = extractor.extract(text)
    assert fields.amount == "100.50"


def test_extract_buyer():
    """测试买方提取"""
    extractor = FieldExtractor()
    text = "购买方: 测试公司"
    fields = extractor.extract(text)
    assert fields.buyer == "测试公司"