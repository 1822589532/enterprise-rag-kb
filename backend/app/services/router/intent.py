"""意图路由 — medical / marketing / general"""

import re

MEDICAL_KEYWORDS = ["药", "诊疗", "病", "症状", "处方", "医院", "患者", " aspirin", "阿司匹林", "合规", "病历"]
MARKETING_KEYWORDS = ["营销", "投放", "转化", "品牌", "话术", "ROI", "广告", "种草", "直播", "私域"]
GAME_KEYWORDS = ["游戏", "充值", "关卡", "玩家", "副本"]


def classify_intent(query: str) -> str:
    q = query.lower()
    if any(k in q for k in MEDICAL_KEYWORDS) or re.search(r"药|诊|疗", query):
        return "medical"
    if any(k in q for k in MARKETING_KEYWORDS):
        return "marketing"
    if any(k in q for k in GAME_KEYWORDS):
        return "game"
    return "general"


def get_route_prompt_suffix(route: str) -> str:
    if route == "medical":
        return (
            "\n【医疗合规】本回答仅供参考，不构成诊疗建议。"
            "涉及药品剂量、禁忌、处方时，必须引用原文并提示「请咨询执业药师/医师」。"
            "禁止给出个性化诊断。"
        )
    if route == "marketing":
        return (
            "\n【营销合规】涉及广告法禁止的绝对化用语时，主动规避并提示合规风险。"
            "数据引用必须来自参考资料，禁止虚构 ROI/转化率。"
        )
    return ""
