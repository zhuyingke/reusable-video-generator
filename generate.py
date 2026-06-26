# -*- coding: utf-8 -*-
"""
基于 scenes.json 生成各场景 DOM 片段并追加到 index.html。
不写 GSAP,只写结构与每场景独有的"年代图形"。
"""
import json, os
ROOT = r"F:\视频剪辑\AI发展史\ai-agent-history"
S = json.load(open(os.path.join(ROOT,"scripts","scenes.json"),encoding="utf-8-sig"))

def viz_for(kind, i):
    if kind == "title":
        # 大型扫描标题
        return ("<div class=\"viz viz-title\" id=\"viz-1\">"
                "<div class=\"halo\"></div>"
                "<div class=\"rings\"><span></span><span></span><span></span></div>"
                "</div>")
    if kind == "origin":
        # 老式终端打字机 + 年份字
        return ("<div class=\"viz viz-origin\" id=\"viz-2\">"
                "<div class=\"crt\"><div class=\"line\" id=\"o-l1\">&gt; convene: McCarthy · Minsky · Shannon · Rochester</div>"
                "<div class=\"line\" id=\"o-l2\">&gt; coined: \"ARTIFICIAL INTELLIGENCE\"</div>"
                "<div class=\"line\" id=\"o-l3\">&gt; ignite: 8-week summer workshop @ Dartmouth</div></div>"
                "<div class=\"big-year\">1956</div>"
                "</div>")
    if kind == "rules":
        # 知识图谱节点
        nodes = "".join(f'<span class="node n{k}"></span>' for k in range(1,9))
        edges = "".join(f'<span class="edge e{k}"></span>' for k in range(1,8))
        return ("<div class=\"viz viz-rules\" id=\"viz-3\">"
                f"<div class=\"graph\">{edges}{nodes}</div>"
                "<div class=\"chip\" id=\"chip-rule1\">IF · symptom = fever</div>"
                "<div class=\"chip\" id=\"chip-rule2\">THEN · diagnose = MYCIN</div>"
                "<div class=\"chip alert\" id=\"chip-rule3\">EXCEPTION · world ≠ rules</div>"
                "</div>")
    if kind == "rl":
        # 网格 + agent + reward
        return ("<div class=\"viz viz-rl\" id=\"viz-4\">"
                "<div class=\"rl-board\">"
                "<div class=\"agent\" id=\"rl-agent\"></div>"
                "<div class=\"goal\"></div>"
                "<div class=\"reward\" id=\"rl-r1\">+1</div>"
                "<div class=\"reward\" id=\"rl-r2\">+1</div>"
                "<div class=\"reward\" id=\"rl-r3\">+5</div>"
                "</div>"
                "<div class=\"score\" id=\"rl-score\">SCORE  <b>0001</b></div>"
                "</div>")
    if kind == "llm":
        # token 流 + 神经网络层
        toks = "".join(f'<span class="tok t{k}">{w}</span>' for k,w in enumerate(["人类","你","好","Agent","help","plan","tool","chain","next","→"],1))
        return ("<div class=\"viz viz-llm\" id=\"viz-5\">"
                "<div class=\"layers\">"
                + "".join(f'<div class="layer l{k}"></div>' for k in range(1,5))
                + "</div>"
                f"<div class=\"tokens\">{toks}</div>"
                "<div class=\"label\">GPT-3 / 4 / 4o · Claude · Gemini</div>"
                "</div>")
    if kind == "agent":
        # 工具栏 + 任务流
        return ("<div class=\"viz viz-agent\" id=\"viz-6\">"
                "<div class=\"tool t1\">🔍 SEARCH</div>"
                "<div class=\"tool t2\">⚙ EXEC</div>"
                "<div class=\"tool t3\">🧠 PLAN</div>"
                "<div class=\"tool t4\">📂 FILES</div>"
                "<div class=\"tool t5\">🔗 API</div>"
                "<div class=\"flow\">"
                "<div class=\"step s1\">GOAL</div>"
                "<div class=\"arrow a1\"></div>"
                "<div class=\"step s2\">PLAN</div>"
                "<div class=\"arrow a2\"></div>"
                "<div class=\"step s3\">ACT</div>"
                "<div class=\"arrow a3\"></div>"
                "<div class=\"step s4\">REFLECT</div>"
                "</div>"
                "</div>")
    if kind == "multi":
        # 多 agent 节点协作
        return ("<div class=\"viz viz-multi\" id=\"viz-7\">"
                "<div class=\"team\">"
                "<div class=\"a a1\">PLANNER</div>"
                "<div class=\"a a2\">CRITIC</div>"
                "<div class=\"a a3\">CODER</div>"
                "<div class=\"a a4\">RESEARCHER</div>"
                "<div class=\"a a5\">EXECUTOR</div>"
                "<svg class=\"links\" viewBox=\"0 0 600 600\" preserveAspectRatio=\"none\">"
                "<line x1=\"300\" y1=\"60\" x2=\"100\" y2=\"260\"/>"
                "<line x1=\"300\" y1=\"60\" x2=\"500\" y2=\"260\"/>"
                "<line x1=\"100\" y1=\"260\" x2=\"220\" y2=\"540\"/>"
                "<line x1=\"500\" y1=\"260\" x2=\"380\" y2=\"540\"/>"
                "<line x1=\"100\" y1=\"260\" x2=\"500\" y2=\"260\"/>"
                "<line x1=\"220\" y1=\"540\" x2=\"380\" y2=\"540\"/>"
                "</svg>"
                "</div>"
                "</div>")
    if kind == "future":
        # 未来:粒子聚合 + 标语
        return ("<div class=\"viz viz-future\" id=\"viz-8\">"
                "<div class=\"core\"></div>"
                + "".join(f'<span class="p p{k}"></span>' for k in range(1,17)) +
                "<div class=\"slogan\">HUMAN <b>×</b> AGENT</div>"
                "</div>")
    return ""

scenes_html = []
for s in S["scenes"]:
    viz = viz_for(s["kind"], s["i"])
    accent_title = s["title"].replace("智能","<span class=\"accent\">智能</span>") if "智能" in s["title"] else (
        f'<span class="accent">{s["title"][:2]}</span>{s["title"][2:]}' if len(s["title"])>=4 else s["title"]
    )
    scenes_html.append(
        f'<div class="scene scene-{s["i"]} kind-{s["kind"]}" id="sc-{s["i"]}" '
        f'data-start="{s["start"]}" data-duration="{s["dur"]+0.6}" data-track-index="1">'
        f'<div class="scene-content">'
        f'<div class="era-tag"><span class="led"></span>{s["era"]} · <span style="color:#fff;letter-spacing:.08em">{s["year"]}</span></div>'
        f'<div class="year-line">{s["year"]}</div>'
        f'<div class="title-line">{accent_title}</div>'
        f'<div class="subtitle-en">{s["subtitle"]}</div>'
        f'<div class="lede"><span class="pop2">{s["caption"]}</span> · <span class="pop">{s["caption2"]}</span></div>'
        f'</div>'
        f'{viz}'
        f'</div>'
    )

# 写入 index.html(追加场景 + audio + 闭合 stage div)
with open(os.path.join(ROOT,"index.html"),"a",encoding="utf-8") as f:
    f.write("\n  <!-- 各场景 -->\n")
    for h in scenes_html:
        f.write("  " + h + "\n")
    f.write('\n  <!-- 旁白音频 -->\n')
    f.write(f'  <audio id="vo" data-start="{S["audio_start"]}" data-duration="{S["duration"]-S["audio_start"]}" data-track-index="9" src="{S["audio"]}"></audio>\n')
print("scenes appended:", len(scenes_html))

