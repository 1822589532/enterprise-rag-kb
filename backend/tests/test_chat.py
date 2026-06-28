"""路由测试"""

from app.services.router.intent import classify_intent


def test_medical_route():
    assert classify_intent("阿司匹林剂量是多少") == "medical"


def test_marketing_route():
    assert classify_intent("直播带货转化话术") == "marketing"


def test_general_route():
    assert classify_intent("今天天气怎么样") == "general"
