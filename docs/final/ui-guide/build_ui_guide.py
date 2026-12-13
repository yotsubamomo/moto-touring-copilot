"""Fill section 3 of index.html with one collapsible block per demo scenario, from the files in img/.

usage: py -3 docs/final/ui-guide/build_ui_guide.py
Replaces everything between the SCENARIO DETAILS markers in index.html.
"""
import html, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
START, END = "<!-- SCENARIO DETAILS -->", "<!-- /SCENARIO DETAILS -->"

# (id, scenario label, trip description typed by the scenario)
SCENARIOS = [
    ("s01", "可行的計畫（附上 Planner 的補充說明）", "從示範出發點出發，經示範山莊到示範山頂來回，整趟不休息。"),
    ("s02", "有條件可行（補充說明沒有通過規則 5）", "從示範車站出發，經示範山莊到示範山頂，單程，整趟不休息。"),
    ("s03", "來回行程的休息需要選擇方向（同一座加油站在去程與回程）", "從示範車站出發，經示範山莊到示範山頂來回，在示範山莊休息 20 分鐘。"),
    ("s04", "同一輪追問起點、行程型態與休息地點", "經示範山莊到示範山頂，在示範湖畔休息 15 分鐘。"),
    ("s05", "重新規劃後找到可行的出發時間", "從示範車站出發，經示範山莊到示範山頂來回，整趟不休息。"),
    ("s06", "重新規劃兩次之後仍然不可行", "從示範車站出發，經示範山莊到示範山頂來回，整趟不休息。"),
    ("s07", "行程描述中的地點不在清單內", "從示範車站出發，經示範小鎮到示範山頂來回。"),
    ("s08", "沒有對應的路線快照", "從示範車站出發，經示範山莊到示範山頂來回，整趟不休息。"),
    ("s09", "評估在中途失敗", "從示範車站出發，經示範山莊到示範山頂來回，整趟不休息。"),
    ("s10", "路線目錄無法建立", "從示範車站出發，經示範山莊到示範山頂來回，整趟不休息。"),
    ("s11", "Planner 拒絕回覆", "從示範車站出發，經示範山莊到示範山頂來回，整趟不休息。"),
    ("s12", "行程描述指定了加油的地點", "從示範車站出發，經示範山莊到示範山頂來回，在示範加油站乙加油。"),
    ("s13", "休息無法排入（方向題不回答）", "從示範車站出發，經示範山莊到示範山頂來回，在示範山莊休息 20 分鐘。"),
    ("s14", "行程描述含門牌的寫法", "從示範路 12 號出發，經示範山莊到示範山頂來回。"),
    ("s15", "目標路線 GPX 的來回行程", "（空白；路線取自情境提供的合成 GPX）"),
    ("s16", "配速資料沒有涵蓋這條路線", "從示範車站出發，經示範山莊到示範山頂來回，整趟不休息。"),
    ("s17", "配速表使用預設的安全餘裕", "從示範車站出發，經示範山莊到示範山頂來回，整趟不休息。"),
]

PARTS = [("a-input", "載入情境後的左側 Mission Input（Trip Planner）"), ("b-questions", "追問（左側）"),
         ("c0-message", "行程描述下方的訊息（左側）"), ("c-mission", "按「規劃」之後的左側：進度與路線"),
         ("c-result", "右側 Trip Result 區：Trip Result 分頁"), ("d-validation", "右側 Trip Result 區：Validation & Replanning 分頁")]


def block(sid, label, desc):
    n = sid[1:]
    out = [f'<details id="S-{n}"><summary>S-{n}　{html.escape(label)}</summary><div class="inner">',
           f"<p><b>行程描述：</b>{html.escape(desc)}</p>"]
    k = 0
    for suffix, cap in PARTS:
        f = f"{sid}-{suffix}.png"
        if not os.path.exists(os.path.join(HERE, "img", f)):
            continue
        k += 1
        out.append(f'<figure><div class="scroll"><a href="img/{f}" target="_blank"><img src="img/{f}" alt="S-{n} {html.escape(cap)}" loading="lazy"></a></div>'
                   f'<figcaption><span class="id">S-{n}{chr(96 + k)}</span>{html.escape(cap)}</figcaption></figure>')
    out.append("</div></details>")
    return "\n".join(out)


def main():
    p = os.path.join(HERE, "index.html")
    s = open(p, encoding="utf-8").read()
    body = "\n".join(block(*x) for x in SCENARIOS)
    new = f"{START}\n{body}\n{END}"
    if END in s:
        s = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: new, s, flags=re.S)
    else:
        s = s.replace(START, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("scenario blocks:", len(SCENARIOS))


if __name__ == "__main__":
    main()
