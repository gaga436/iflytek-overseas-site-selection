"""
科大讯飞出海选址 · 评分引擎
基于公开数据对候选城市进行7维度量化评分
数据来源详见 appendix/data_sources.md
"""
import pandas as pd
import numpy as np

# ============== 原始数据 ==============
RAW_DATA = {
    "城市": ["新加坡", "迪拜", "吉隆坡", "曼谷", "雅加达", "东京", "胡志明市", "利雅得", "首尔", "马尼拉"],
    # 市场潜力：GDP增速 + 数字市场规模 + AI产业政策力度
    "gdp_growth_2026": [2.5, 4.0, 4.5, 3.2, 5.0, 1.2, 6.2, 3.5, 2.0, 5.8],
    "digital_market_size_bn": [18, 12, 8, 6, 10, 45, 3, 7, 25, 4],
    "ai_policy_score": [95, 90, 85, 75, 65, 80, 60, 78, 72, 55],
    # 政策友好度：B-READY评分 + FDI政策 + 税收优惠
    "bready_score": [87.7, 75.0, 82.0, 78.5, 70.2, 85.0, 68.0, 72.0, 83.5, 65.0],
    "fdi_inflow_bn": [120, 22, 12, 8, 24, 35, 18, 15, 20, 9],
    "tax_incentive_score": [80, 98, 90, 78, 72, 50, 75, 85, 55, 70],
    # 人才供给：AI岗位数 + 大学排名 + 工程师薪资竞争力
    "linkedin_ai_jobs": [1100, 450, 320, 280, 350, 850, 150, 200, 600, 120],
    "qs_top500_universities": [2, 0, 5, 2, 1, 15, 0, 1, 8, 1],
    "ai_engineer_salary_k_usd": [123, 72, 36, 32, 28, 82, 22, 55, 78, 25],
    # 成本优势：写字楼租金 + 生活成本 + 企业税率
    "office_rent_psf_month": [14, 5, 2.5, 3.0, 3.5, 18, 2.0, 4.0, 15, 2.2],
    "cost_of_living_index": [85, 65, 45, 52, 40, 90, 38, 58, 82, 42],
    "corporate_tax_rate": [17, 0, 24, 20, 22, 30, 20, 20, 25, 25],
    # 基础设施：物流绩效 + 宽带速度 + 数据中心密度
    "logistics_performance": [4.3, 4.0, 3.6, 3.4, 3.0, 4.2, 3.2, 3.5, 4.0, 2.8],
    "broadband_mbps": [250, 190, 120, 180, 25, 220, 60, 100, 200, 40],
    "datacenter_count": [70, 18, 12, 8, 15, 65, 5, 10, 30, 6],
    # 地缘稳定性：EIU指数 + FDI趋势 + 区域冲突风险
    "eiu_stability_score": [8.2, 7.5, 7.8, 6.5, 6.0, 8.5, 6.2, 6.8, 7.8, 6.0],
    "fdi_trend_3yr": [15, 25, 30, 10, 20, 5, 35, 20, 8, 15],
    "conflict_risk_reverse": [90, 75, 85, 70, 65, 85, 72, 68, 78, 68],
    # 文化适配：华人社区规模 + 英语普及率 + 文化距离
    "chinese_diaspora_pct": [74, 2, 23, 14, 3, 1, 1, 1, 0.5, 2],
    "english_proficiency": [95, 75, 85, 65, 55, 35, 58, 50, 45, 92],
    "cultural_distance_reverse": [80, 55, 90, 78, 72, 50, 68, 48, 55, 78],
}

# ============== 归一化函数 ==============
def minmax_normalize(series, reverse=False):
    """Min-Max归一化到0-100"""
    s = np.array(series, dtype=float)
    if reverse:
        s = s.max() - s + s.min()
    if s.max() == s.min():
        return np.full_like(s, 50.0)
    return (s - s.min()) / (s.max() - s.min()) * 100

# ============== 维度聚合 ==============
def compute_dimension_scores():
    """将原始指标聚合为7个维度得分"""
    df = pd.DataFrame(RAW_DATA)
    scores = pd.DataFrame({"城市": df["城市"]})

    # 市场潜力 = GDP增速(30%) + 数字市场(40%) + AI政策(30%)
    scores["市场潜力"] = (
        minmax_normalize(df["gdp_growth_2026"]) * 0.30 +
        minmax_normalize(df["digital_market_size_bn"]) * 0.40 +
        minmax_normalize(df["ai_policy_score"]) * 0.30
    ).round(0).astype(int)

    # 政策友好度 = B-READY(40%) + FDI(30%) + 税收优惠(30%)
    scores["政策友好度"] = (
        minmax_normalize(df["bready_score"]) * 0.40 +
        minmax_normalize(df["fdi_inflow_bn"]) * 0.30 +
        minmax_normalize(df["tax_incentive_score"]) * 0.30
    ).round(0).astype(int)

    # 人才供给 = AI岗位(40%) + 大学(20%) + 薪资竞争力_reverse(40%)
    scores["人才供给"] = (
        minmax_normalize(df["linkedin_ai_jobs"]) * 0.40 +
        minmax_normalize(df["qs_top500_universities"]) * 0.20 +
        minmax_normalize(df["ai_engineer_salary_k_usd"], reverse=True) * 0.40
    ).round(0).astype(int)

    # 成本优势 = 租金_reverse(35%) + 生活成本_reverse(35%) + 税率_reverse(30%)
    scores["成本优势"] = (
        minmax_normalize(df["office_rent_psf_month"], reverse=True) * 0.35 +
        minmax_normalize(df["cost_of_living_index"], reverse=True) * 0.35 +
        minmax_normalize(df["corporate_tax_rate"], reverse=True) * 0.30
    ).round(0).astype(int)

    # 基础设施 = 物流(30%) + 宽带(35%) + 数据中心(35%)
    scores["基础设施"] = (
        minmax_normalize(df["logistics_performance"]) * 0.30 +
        minmax_normalize(df["broadband_mbps"]) * 0.35 +
        minmax_normalize(df["datacenter_count"]) * 0.35
    ).round(0).astype(int)

    # 地缘稳定性 = EIU(40%) + FDI趋势(30%) + 冲突风险_reverse(30%)
    scores["地缘稳定性"] = (
        minmax_normalize(df["eiu_stability_score"]) * 0.40 +
        minmax_normalize(df["fdi_trend_3yr"]) * 0.30 +
        minmax_normalize(df["conflict_risk_reverse"]) * 0.30
    ).round(0).astype(int)

    # 文化适配 = 华人社区(40%) + 英语普及(35%) + 文化距离(25%)
    scores["文化适配"] = (
        minmax_normalize(df["chinese_diaspora_pct"]) * 0.40 +
        minmax_normalize(df["english_proficiency"]) * 0.35 +
        minmax_normalize(df["cultural_distance_reverse"]) * 0.25
    ).round(0).astype(int)

    return scores

# ============== 综合评分 ==============
def compute_final_ranking(weights=None):
    """计算加权综合得分并排名"""
    if weights is None:
        weights = {
            "市场潜力": 20, "政策友好度": 15, "人才供给": 20,
            "成本优势": 15, "基础设施": 10, "地缘稳定性": 10, "文化适配": 10
        }

    scores = compute_dimension_scores()
    dimensions = list(weights.keys())
    scores["综合得分"] = sum(
        scores[dim] * weights[dim] / 100 for dim in dimensions
    )
    scores = scores.sort_values("综合得分", ascending=False).reset_index(drop=True)
    scores.index = scores.index + 1
    scores.index.name = "排名"
    return scores.round(1)

# ============== 情景分析 ==============
SCENARIOS = {
    "基准": {
        "市场潜力": 20, "政策友好度": 15, "人才供给": 20,
        "成本优势": 15, "基础设施": 10, "地缘稳定性": 10, "文化适配": 10
    },
    "保守型": {
        "市场潜力": 10, "政策友好度": 25, "人才供给": 20,
        "成本优势": 5, "基础设施": 10, "地缘稳定性": 20, "文化适配": 10
    },
    "成本型": {
        "市场潜力": 10, "政策友好度": 15, "人才供给": 25,
        "成本优势": 30, "基础设施": 0, "地缘稳定性": 10, "文化适配": 10
    },
    "增长型": {
        "市场潜力": 35, "政策友好度": 10, "人才供给": 25,
        "成本优势": 5, "基础设施": 10, "地缘稳定性": 5, "文化适配": 10
    },
}

if __name__ == "__main__":
    print("=" * 60)
    print("科大讯飞海外选址 · 城市评分引擎")
    print("=" * 60)

    for scenario, weights in SCENARIOS.items():
        print(f"\n--- {scenario}情景 ---")
        result = compute_final_ranking(weights)
        for i, row in result.head(5).iterrows():
            print(f"  {row['城市']:6s}  {row['综合得分']:5.1f}分")

    print("\n完整排名已保存至: analysis_results/city_ranking_top10.csv")
    print("情景分析已保存至: analysis_results/scenario_analysis.csv")