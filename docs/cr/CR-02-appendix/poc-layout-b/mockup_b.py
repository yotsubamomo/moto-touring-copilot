"""CR-02 方案 B（版面重整）的靜態樣稿。

只用 Streamlit 1.67 的標準元件（沒有自訂 HTML、CSS 或 JavaScript），數值全部是示範情境 S-01 與
S-06 的合成資料，直接寫在這個檔案裡；不匯入產品程式，也不呼叫任何 API。按鈕不會真的規劃。
用 poc-theme-a 的 theme 執行（見 CR-02 第 6 節）。
"""
import datetime as dt

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Moto Touring Copilot（方案 B 樣稿）", layout="wide")

DAY = dt.date(2026, 11, 22)
STATES = {
    "S-01 可行的計畫": dict(
        status=("FEASIBLE 可行", "green"),
        headline="最晚 16:45 出發，保守估計 16:51 回到出發點，比期限早 8 分鐘。",
        depart="16:45", typical="16:51", safe="16:51", deadline="17:00", margin="8 分",
        valid=True,
        rules=[("規則 1 日照與期限", "PASS", "保守抵達時間 16:51 不晚於時間限制 17:00。"),
               ("規則 2 油量", "PASS", "每個檢查點的剩餘油量都不低於安全保留油量 2.4 公升。"),
               ("規則 3 天氣", "PASS", "示範用的合成規則 3 結果：沒有高降雨機率的時段。"),
               ("規則 4 路況", "PASS", "事件來源中沒有這條路線在 2026-11-22 的封閉或管制事件。"),
               ("規則 5 可追溯", "PASS", "最終輸出的驗證。")],
        fuel=[("起點", "去程", "—", "80%（9.6 公升）", "不加油"),
              ("折返點", "去程", "16:48–16:48", "79%（9.5 公升）", "不加油"),
              ("終點", "回程", "16:51–16:51", "78%（9.4 公升）", "不加油")],
        stops=["示範出發點", "示範山莊", "示範山頂"], coverage=0.5,
        replan=[("0", "—", 44, "FEASIBLE 可行")],
        alt=None,
    ),
    "S-06 重新規劃兩次之後仍然不可行": dict(
        status=("INFEASIBLE 不可行", "red"),
        headline="44 個出發時間都不可行，全部沒有通過規則 2 油量。代表性失敗候選是 16:30 出發，它不是有效的建議。",
        depart="16:30", typical="—", safe="16:46", deadline="17:00", margin="—",
        valid=False,
        rules=[("規則 1 日照與期限", "PASS", "保守抵達時間 16:46 不晚於時間限制 17:00。"),
               ("規則 2 油量", "FAIL", "抵達終點時的剩餘油量 2.3 公升，低於安全保留油量 2.4 公升。"),
               ("規則 3 天氣", "PASS", "示範用的合成規則 3 結果：沒有高降雨機率的時段。"),
               ("規則 4 路況", "UNKNOWN", "沒有可用的路況事件來源。出發前到公路主管機關的路況資訊，確認沿線有沒有封閉或管制；自行確認不會把這條規則改為 PASS。")],
        fuel=None,
        stops=["示範車站", "示範山莊", "示範山頂"], coverage=None,
        replan=[("0", "—", 44, "INFEASIBLE 不可行"),
                ("1", "在示範山莊休息 5 分鐘。", 44, "INFEASIBLE 不可行"),
                ("2", "示範山莊的休息由 5 分鐘改為 10 分鐘。", 44, "INFEASIBLE 不可行")],
        alt="提高出發油量後重新規劃，或改走沿線有加油站的路線。（替代方案未經驗證，不會自動執行。）",
    ),
}
BADGE = {"PASS": ("PASS 通過", "green"), "FAIL": ("FAIL 未通過", "red"), "UNKNOWN": ("UNKNOWN 無法判定", "gray")}

# ---------------------------------------------------------------- sidebar：情境與 Profile
with st.sidebar:
    st.subheader("Moto Touring Copilot")
    with st.container(horizontal=True):
        st.badge("資料快照", color="blue")
        st.badge("模擬", color="violet")
    st.caption("示範模式：資料全部是合成的，Planner 的回覆是預先寫好的腳本。結果只展示介面與流程，不是真實行程的建議，也不是實驗結果。")
    state_name = st.selectbox("示範情境", list(STATES))
    st.button("載入情境", use_container_width=True)
    st.divider()
    st.markdown("**騎士 Profile**")
    c1, c2, c3 = st.columns(3)
    c1.metric("行程", 9)
    c2.metric("路段", 54)
    c3.metric("公里", "54.0")
    st.caption("低、中、高曲率三類的資料都足夠估計。")
    with st.expander("各類別的資料量"):
        st.dataframe(pd.DataFrame({"類別": ["低曲率", "中曲率", "高曲率"], "路段數": [18, 18, 18],
                                   "來自幾趟": [9, 9, 9], "資料夠不夠": ["足夠"] * 3}), hide_index=True)

S = STATES[state_name]

# ---------------------------------------------------------------- 主畫面：左邊條件、右邊結果
st.title("行程規劃")
left, right = st.columns([4, 7], gap="medium")

with left:
    with st.container(border=True):
        st.markdown("##### 行程條件")
        st.text_area("行程描述", "從示範出發點出發，經示範山莊到示範山頂來回，整趟不休息。", height=96,
                     help="這段文字會送給語言模型。請用公路或地標描述，不要寫住家地址或座標。")
        st.pills("可用的地標", ["示範車站", "示範山莊", "示範山頂"], help="行程描述只能使用清單內的名稱。")
        a, b, c = st.columns(3)
        a.date_input("日期", DAY, disabled=True)
        b.time_input("最早出發", dt.time(6, 0))
        c.time_input("最晚回到出發點", dt.time(17, 0))
        d, e = st.columns([2, 3])
        d.number_input("出發油量（%）", value=80.0, step=5.0)
        e.segmented_control("行程型態", ["單向", "來回"], default="來回")
        with st.expander("進階：目標路線 GPX、資料模式"):
            st.text_input("目標路線 GPX 的檔案路徑", disabled=True)
            st.toggle("Snapshot Mode", value=True, disabled=True)
        st.button("規劃", type="primary", use_container_width=True)
        st.caption("訊息與錯誤會出現在這個按鈕的正下方。")

with right:
    # Hero：狀態、一句話結論、四個時間
    with st.container(border=True):
        with st.container(horizontal=True, vertical_alignment="center"):
            st.badge(S["status"][0], color=S["status"][1])
            st.caption("來回 · 6.1 公里 · 示範公路一號、示範公路二號")
        st.markdown(f"#### {S['headline']}")
        m = st.columns(4)
        m[0].metric("最晚出發" if S["valid"] else "候選出發", S["depart"], border=True)
        m[1].metric("典型抵達", S["typical"], border=True)
        m[2].metric("保守抵達", S["safe"], border=True)
        m[3].metric("時間餘裕", S["margin"], border=True)

        t = lambda s: dt.datetime.combine(DAY, dt.time.fromisoformat(s))
        ride = pd.DataFrame([{"start": t(S["depart"]), "end": t(S["safe"]), "y": "行程"}])
        slack = pd.DataFrame([{"start": t(S["safe"]), "end": t(S["deadline"]), "y": "行程"}])
        marks = pd.DataFrame([{"at": t(S["depart"]), "label": f"出發 {S['depart']}", "dy": -22, "side": "left"},
                              {"at": t(S["safe"]), "label": f"保守抵達 {S['safe']}", "dy": 24, "side": "left"},
                              {"at": t(S["deadline"]), "label": f"期限 {S['deadline']}", "dy": -22, "side": "right"}])
        x = alt.X("start:T", axis=alt.Axis(format="%H:%M", title=None, tickCount=8),
                  scale=alt.Scale(domain=[t("16:15"), t("17:10")]))
        color = "#15803D" if S["valid"] else "#B91C1C"
        chart = (alt.Chart(ride).mark_bar(height=18, cornerRadius=6, color=color).encode(x=x, x2="end:T", y=alt.Y("y:N", title=None, axis=None))
                 + alt.Chart(slack).mark_bar(height=18, color="#D1D5DB", opacity=0.6).encode(x="start:T", x2="end:T", y="y:N")
                 + alt.Chart(marks).mark_rule(strokeDash=[4, 3], color="#1C2430").encode(x="at:T")
                 + alt.Chart(marks[(marks.dy < 0) & (marks.side == "left")]).mark_text(dy=-22, dx=-6, align="right", fontSize=12, color="#1C2430").encode(x="at:T", text="label:N")
                 + alt.Chart(marks[(marks.dy < 0) & (marks.side == "right")]).mark_text(dy=-22, dx=6, align="left", fontSize=12, color="#1C2430").encode(x="at:T", text="label:N")
                 + alt.Chart(marks[marks.dy > 0]).mark_text(dy=24, dx=6, align="left", fontSize=12, color="#1C2430").encode(x="at:T", text="label:N"))
        st.altair_chart(chart.properties(height=110), use_container_width=True)
        st.caption("綠色或紅色是騎乘時間（含排入的休息與加油），灰色是到期限前的餘裕。")

    # 路線與涵蓋度
    with st.container(border=True):
        st.markdown("##### 路線")
        with st.container(horizontal=True):
            for i, name in enumerate(S["stops"] + ["回到起點"]):
                if i:
                    st.caption("→")
                st.badge(name, color="gray")
        if S["coverage"] is not None:
            st.progress(S["coverage"], text=f"配速資料涵蓋這條路線約 {S['coverage']:.0%} 的里程")
            st.caption("比例只比對用來建立配速表的行程，不代表你騎過的所有道路。")
        else:
            st.caption("這個情境沒有路線涵蓋比例。")

    trip, valid = st.tabs(["Trip Result", "Validation & Replanning"])
    with trip:
        if S["alt"]:
            st.warning(S["alt"])
        st.markdown("**說明**")
        st.write(S["headline"] + " 需要自行確認的項目，請看 Validation & Replanning。")
        with st.expander("採用的條件"):
            st.caption("（樣稿只放了標題；內容與現行畫面相同。）")
        with st.expander("加油安排"):
            if S["fuel"]:
                st.dataframe(pd.DataFrame(S["fuel"], columns=["檢查點", "去程／回程", "抵達時段", "抵達時剩餘油量", "補油安排"]),
                             hide_index=True, use_container_width=True)
            else:
                st.caption("不可行的計畫沒有加油安排；油量的問題見 Validation & Replanning。")
        with st.expander("天氣與來源證據"):
            st.caption("示範情境沒有逐段的天氣資料。來源證據的每一列都標示「模擬」。")

    with valid:
        n = {k: sum(1 for r in S["rules"] if r[1] == k) for k in BADGE}
        st.markdown(f"**{len(S['rules'])} 條規則：{n['PASS']} 通過 · {n['FAIL']} 未通過 · {n['UNKNOWN']} 無法判定**")
        first = [r for r in S["rules"] if r[1] != "PASS"]
        passed = [r for r in S["rules"] if r[1] == "PASS"]
        for name, result, why in first:
            with st.container(border=True):
                with st.container(horizontal=True, vertical_alignment="center"):
                    st.badge(BADGE[result][0], color=BADGE[result][1])
                    st.markdown(f"**{name}**")
                st.caption(why)
        with st.expander(f"通過的規則（{len(passed)}）", expanded=not first):
            for name, result, why in passed:
                with st.container(horizontal=True, vertical_alignment="center"):
                    st.badge(BADGE[result][0], color=BADGE[result][1])
                    st.markdown(f"**{name}**")
                st.caption(why)
        st.markdown("**重新規劃紀錄**")
        st.dataframe(pd.DataFrame(S["replan"], columns=["輪次", "結構化的變更", "評估的候選數", "最佳狀態"]),
                     hide_index=True, use_container_width=True)
