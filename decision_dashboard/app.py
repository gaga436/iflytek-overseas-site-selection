"""
科大讯飞出海选址 · 交互式决策仪表板
支持拖动滑块调整7个指标权重，实时更新城市排名
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="科大讯飞出海选址", page_icon="🌏", layout="wide")

# 城市评分数据（满分100）
DATA = {
    "城市": ["新加坡", "迪拜", "吉隆坡", "曼谷", "雅加达", "东京", "胡志明市", "利雅得", "首尔", "马尼拉"],
    "市场潜力": [98, 85, 82, 80, 88, 90, 78, 80, 75, 70],
    "政策友好度": [92, 95, 88, 78, 68, 82, 75, 78, 70, 62],
    "人才供给": [96, 72, 78, 70, 65, 88, 60, 55, 82, 58],
    "成本优势": [30, 60, 88, 82, 90, 25, 92, 62, 28, 88],
    "基础设施": [97, 91, 83, 75, 60, 92, 65, 78, 85, 55],
    "地缘稳定性": [88, 80, 82, 75, 65, 90, 70, 72, 78, 62],
    "文化适配": [85, 70, 92, 80, 75, 55, 70, 50, 58, 65],
    "战略定位": ["亚太总部·AI研发中心", "中东总部·零税枢纽", "东南亚运营中心·成本洼地",
              "东南亚市场拓展", "人口红利市场", "技术合作·高端研发",
              "制造业+客服中心", "Vision 2030红利", "技术合作", "英语BPO中心"],
    "首年成本(万CNY)": ["1,200-1,500", "800-1,000", "500-700", "450-650", "400-600",
                  "2,000-2,500", "300-450", "700-900", "1,500-1,800", "250-400"],
}

CITY_DETAILS = {
    "新加坡": {
        "优势": "全球AI第一枢纽(95/100), LinkedIn AI岗位1,100+, AI企业666家, 平均AI薪资$123K",
        "劣势": "人力成本年涨8-12%, 办公室租金全球第3贵, 汇率强势不利出口服务",
        "建议": "总部+AI研发(30人核心团队), 执行岗外包吉隆坡",
        "成本": "写字楼$12-15/平方英尺/月, AI工程师$10-12K/月, 企业所得税17%",
        "政策": "EDB Tech@SG签证, 最高50%研发补贴, 知识产权保护全球最强"
    },
    "吉隆坡": {
        "优势": "成本仅为新加坡1/3, MDEC提供5-10年税收减免, 英语普及率高, 华人社区庞大",
        "劣势": "AI高端人才需从新加坡/中国引进, 数据主权法规趋严, 政治不确定性",
        "建议": "区域运营中心+客服+本地化团队(50人), 利用MDEC补贴降低初始投入",
        "成本": "写字楼$2-4/平方英尺/月, AI工程师$3-5K/月, 企业所得税24%(可减免)",
        "政策": "MDEC Malaysia Digital Status, Pioneer Status 5年免税, 投资税收津贴60%"
    },
    "迪拜": {
        "优势": "DMCC自由区0%企业所得税50年, 100%外资所有权, 中东最大金融/科技枢纽",
        "劣势": "本地AI人才稀缺全依赖引进, 夏季极端高温影响工作, 文化差异较大",
        "建议": "中东BD+解决方案中心(10人), 参加GITEX展会获客",
        "成本": "DMCC写字楼$4-6/平方英尺/月, AI工程师$8-10K/月(需提供住房补贴), 0%税",
        "政策": "DMCC自由区牌照, UAE Golden Visa 10年长签, 无外汇管制"
    }
}

# 侧边栏 - 权重调整
st.sidebar.title("🎛️ 指标权重调整")
st.sidebar.markdown("拖动滑块调整各维度权重，排名实时更新")

dimensions = ["市场潜力", "政策友好度", "人才供给", "成本优势", "基础设施", "地缘稳定性", "文化适配"]
defaults = [20, 15, 20, 15, 10, 10, 10]

weights = {}
for dim, default in zip(dimensions, defaults):
    weights[dim] = st.sidebar.slider(dim, 0, 40, default, 5)

# 归一化权重
total = sum(weights.values())
if total > 0:
    weights = {k: v / total * 100 for k, v in weights.items()}

st.sidebar.markdown("---")
st.sidebar.markdown("### 快捷情景")
col1, col2, col3 = st.sidebar.columns(3)
if col1.button("🛡️ 保守型"):
    weights = {"市场潜力": 10, "政策友好度": 25, "人才供给": 20, "成本优势": 5, "基础设施": 10, "地缘稳定性": 20, "文化适配": 10}
    st.rerun()
if col2.button("💰 成本型"):
    weights = {"市场潜力": 10, "政策友好度": 15, "人才供给": 25, "成本优势": 30, "基础设施": 0, "地缘稳定性": 10, "文化适配": 10}
    st.rerun()
if col3.button("🚀 增长型"):
    weights = {"市场潜力": 35, "政策友好度": 10, "人才供给": 25, "成本优势": 5, "基础设施": 10, "地缘稳定性": 5, "文化适配": 10}
    st.rerun()

# 计算综合得分
df = pd.DataFrame(DATA)
scores = pd.DataFrame({"城市": df["城市"]})
for dim in dimensions:
    scores[dim] = df[dim]
scores["综合得分"] = sum(scores[dim] * weights[dim] / 100 for dim in dimensions)
scores = scores.sort_values("综合得分", ascending=False).reset_index(drop=True)
scores["排名"] = range(1, len(scores) + 1)
scores["战略定位"] = [DATA["战略定位"][DATA["城市"].index(c)] for c in scores["城市"]]
scores["成本"] = [DATA["首年成本(万CNY)"][DATA["城市"].index(c)] for c in scores["城市"]]

# 主界面
st.title("🌏 科大讯飞海外选址 · 决策仪表板")
st.caption("当前权重：市场潜力 {:.0f}% | 政策友好度 {:.0f}% | 人才供给 {:.0f}% | 成本优势 {:.0f}% | 基础设施 {:.0f}% | 地缘稳定性 {:.0f}% | 文化适配 {:.0f}%".format(*[weights[d] for d in dimensions]))

# Top 3 卡片
st.markdown("### 🏆 Top 3 城市")
cols = st.columns(3)
medals = ["🥇", "🥈", "🥉"]
for i, col in enumerate(cols):
    with col:
        city = scores.iloc[i]
        st.metric(
            f"{medals[i]} {city['城市']}",
            f"{city['综合得分']:.1f} 分",
            f"#{city['排名']} · {city['战略定位']}"
        )

# 完整排名表
st.markdown("### 📊 城市排名详情")
display_df = scores[["排名", "城市", "综合得分", "战略定位", "成本"]].copy()
display_df["综合得分"] = display_df["综合得分"].round(1)

# 高亮当前排名
def highlight_top3(row):
    if row["排名"] <= 3:
        return ['background-color: #e8f5e9'] * len(row)
    return [''] * len(row)

st.dataframe(display_df.style.apply(highlight_top3, axis=1), use_container_width=True, hide_index=True)

# 雷达图
st.markdown("### 🕸️ Top 5 城市雷达对比")
fig_radar = go.Figure()
for i in range(min(5, len(scores))):
    city = scores.iloc[i]
    fig_radar.add_trace(go.Scatterpolar(
        r=[city[d] for d in dimensions],
        theta=dimensions,
        fill='toself',
        name=f"#{city['排名']} {city['城市']} ({city['综合得分']:.0f}分)"
    ))
fig_radar.update_layout(polar=dict(radialaxis=dict(range=[0, 100], ticksuffix="")), height=500)
st.plotly_chart(fig_radar, use_container_width=True)

# 城市详情
st.markdown("### 🔍 城市详情")
selected_city = st.selectbox("选择一个城市查看详细分析报告", scores["城市"].tolist())

if selected_city in CITY_DETAILS:
    detail = CITY_DETAILS[selected_city]
    cols = st.columns(2)
    with cols[0]:
        st.success(f"**✅ 优势**\n\n{detail['优势']}")
        st.warning(f"**⚠️ 劣势**\n\n{detail['劣势']}")
    with cols[1]:
        st.info(f"**💡 建议**\n\n{detail['建议']}")
        st.markdown(f"**💰 成本**\n\n{detail['成本']}")
        st.markdown(f"**📜 政策**\n\n{detail['政策']}")
else:
    city_idx = DATA["城市"].index(selected_city)
    st.info(f"**战略定位**：{DATA['战略定位'][city_idx]}")
    st.markdown(f"**首年成本估算**：{DATA['首年成本(万CNY)'][city_idx]} 万人民币")
    st.markdown("（详细分析报告待补充，请联系项目组）")

# 权重灵敏度分析
st.markdown("### 📈 权重灵敏度分析")
selected_dim = st.selectbox("选择维度观察权重变化对排名的影晌", dimensions)
dim_range = list(range(0, 41, 5))
sensitivity = []
for w in dim_range:
    temp_weights = weights.copy()
    remaining = 100 - w
    other_sum = sum(v for k, v in temp_weights.items() if k != selected_dim)
    if other_sum > 0:
        for k in temp_weights:
            if k != selected_dim:
                temp_weights[k] = temp_weights[k] / other_sum * remaining
    temp_weights[selected_dim] = w
    temp_scores = scores.copy()
    temp_scores["temp_score"] = sum(temp_scores[d] * temp_weights[d] / 100 for d in dimensions)
    temp_ranked = temp_scores.sort_values("temp_score", ascending=False)["城市"].tolist()
    for rank, city in enumerate(temp_ranked[:5], 1):
        sensitivity.append({"权重": w, "排名": rank, "城市": city})

sens_df = pd.DataFrame(sensitivity)
fig = px.line(sens_df, x="权重", y="排名", color="城市", markers=True,
              title=f"「{selected_dim}」权重从0%到40%变化时 Top5 城市排名变化",
              labels={"权重": f"{selected_dim} 权重 (%)", "排名": "城市排名"})
fig.update_yaxes(autorange="reversed")
st.plotly_chart(fig, use_container_width=True)

# 导出
st.markdown("---")
st.markdown("### 📥 导出")
st.download_button("下载当前排名 CSV", scores[["排名", "城市", "综合得分"] + dimensions].to_csv(index=False).encode('utf-8'), "city_ranking.csv", "text/csv")

st.caption("科大讯飞出海选址决策支持系统 v1.0 · 2026年6月 · 数据来源详见 appendix/data_sources.md")
