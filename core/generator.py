# -*- coding: utf-8 -*-
"""可复用 HyperFrames 项目生成器。"""
import html
import json
import os
import re
import shutil
from pathlib import Path


class VideoGenerator:
    """根据 scenes.json 生成完整 HyperFrames 视频项目。"""

    ROOT = Path(__file__).resolve().parents[1]
    TEMPLATES = ROOT / "templates"

    @classmethod
    def from_config(cls, config_path, output_dir, style="tech-dark"):
        config_file = Path(config_path).resolve()
        target_dir = Path(output_dir).resolve()
        with config_file.open("r", encoding="utf-8-sig") as handle:
            config = json.load(handle)

        generator = cls(config, target_dir, style)
        generator.build()
        return str(target_dir)

    def __init__(self, config, target_dir, style):
        self.config = config
        self.target_dir = target_dir
        self.style = style
        self.scenes = config.get("scenes", [])
        self.duration = float(config.get("duration", self._infer_duration()))
        self.width = int(config.get("width", 1920))
        self.height = int(config.get("height", 1080))
        self.composition_id = config.get("composition_id", self._slug(config.get("title", "dynasty-history")))
        self.title = config.get("title", "中国历代王朝")
        self.audio = config.get("audio", "")
        self.audio_start = float(config.get("audio_start", 0.4))

    def build(self):
        self._prepare_dirs()
        self._copy_static_files()
        self._write_metadata()
        self._write_scenes_config()
        self._write_index()

    def _prepare_dirs(self):
        self.target_dir.mkdir(parents=True, exist_ok=True)
        (self.target_dir / "assets").mkdir(exist_ok=True)
        (self.target_dir / "assets" / "audio").mkdir(parents=True, exist_ok=True)
        (self.target_dir / "compositions").mkdir(exist_ok=True)
        (self.target_dir / "scripts").mkdir(exist_ok=True)
        (self.target_dir / "renders").mkdir(exist_ok=True)

    def _copy_static_files(self):
        shutil.copyfile(self.TEMPLATES / "package.json", self.target_dir / "package.json")
        shutil.copyfile(self.TEMPLATES / "hyperframes.json", self.target_dir / "hyperframes.json")
        css_text = (self.TEMPLATES / "scenes.css").read_text(encoding="utf-8")
        css_text = self._normalize_fonts(css_text)
        (self.target_dir / "assets" / "scenes.css").write_text(css_text, encoding="utf-8")

    def _write_metadata(self):
        meta = {"id": self.composition_id, "name": self.title}
        with (self.target_dir / "meta.json").open("w", encoding="utf-8") as handle:
            json.dump(meta, handle, ensure_ascii=False, indent=2)

    def _write_scenes_config(self):
        with (self.target_dir / "scripts" / "scenes.json").open("w", encoding="utf-8") as handle:
            json.dump(self.config, handle, ensure_ascii=False, indent=2)

    def _write_index(self):
        html_text = (self.TEMPLATES / "index.html").read_text(encoding="utf-8")
        html_text = re.sub(r'@import url\("https://fonts\.googleapis\.com/[^\n]+\n', "", html_text)
        html_text = self._normalize_fonts(html_text)
        html_text = re.sub(r"<title>.*?</title>", f"<title>{html.escape(self.title)}</title>", html_text, flags=re.S)
        html_text = re.sub(r'data-composition-id="[^"]+"', f'data-composition-id="{self.composition_id}"', html_text, count=1)
        html_text = re.sub(r'data-duration="76"', f'data-duration="{self._fmt(self.duration)}"', html_text)
        html_text = html_text.replace('<div id="stage" data-start=', '<div id="stage" class="clip" data-start=')
        html_text = html_text.replace('document.addEventListener("DOMContentLoaded", () => {', '(function () {')
        html_text = html_text.replace('});\n</script>', '})();\n</script>')
        html_text = re.sub(r"const DUR = 76;", f"const DUR = {self._fmt(self.duration)};", html_text)
        html_text = html_text.replace('const tl = gsap.timeline', 'window.__timelines = window.__timelines || {};\n  const tl = gsap.timeline')
        html_text = html_text.replace('repeat: -1', 'repeat: Math.floor(DUR / 1.6) - 1')
        html_text = html_text.replace('tl.to(`#sc-${s.id}`, { opacity: 1, duration: 0.4 }, s.start);', 'tl.to(`#sc-${s.id}`, { opacity: 1, duration: 0.4, overwrite: "auto" }, s.start);')
        html_text = html_text.replace('tl.to(`#sc-${s.id} .scene-content > *`, { opacity: 1, y: 0, stagger: 0.12, duration: 0.6 }, s.start + 0.1);', 'tl.to(`#sc-${s.id} .scene-content > *`, { opacity: 1, y: 0, stagger: 0.12, duration: 0.6, overwrite: "auto" }, s.start + 0.1);')
        html_text = html_text.replace('    // 更新 HUD\n    tl.set("#hud-era", { text: s.era }, s.start);\n    tl.set("#hud-year", { text: s.year }, s.start);\n    tl.set("#tl-stage", { text: `Stage ${s.id.toString().padStart(2, "0")} / 08` }, s.start);\n    tl.set("#tl-time", { text: `${Math.floor(s.start/60).toString().padStart(2,"0")}:${Math.round(s.start%60).toString().padStart(2,"0")} / 01:16` }, s.start);\n', '    // HUD 保持静态，避免依赖额外 GSAP 文本插件\n')
        html_text = html_text.replace('tl.to("#rl-score b", { text: "0100", duration: 0.5, snap: { text: 1 } }, rSt + 0.4 + 4.2);', 'tl.to("#rl-score b", { scale: 1.12, duration: 0.5 }, rSt + 0.4 + 4.2);')
        html_text = html_text.replace('    // 退场\n    tl.to(`#sc-${s.id}`, { opacity: 0, duration: 0.4 }, s.start + s.dur - 0.2);\n    tl.to(`#sc-${s.id} .viz`, { opacity: 0, x: 60, duration: 0.4 }, s.start + s.dur - 0.2);\n', '    // 场景可见性由 HyperFrames clip 时序控制\n')
        html_text = re.sub(r'window\.__timelines\["[^"]+"\] = tl;', f'window.__timelines["{self.composition_id}"] = tl;', html_text)
        html_text = re.sub(r"\n  <!-- 各场景 -->.*?\n</div> <!-- 主合成闭合 -->", self._render_scene_block(), html_text, flags=re.S)
        html_text = re.sub(r"const SCENES = \[.*?\n  \];", self._render_scene_data(), html_text, flags=re.S)
        (self.target_dir / "index.html").write_text(html_text, encoding="utf-8")

    def _render_scene_block(self):
        lines = ["\n  <!-- 各场景 -->"]
        for scene in self.scenes:
            lines.append("  " + self._scene_html(scene))
        if self.audio:
            audio_duration = max(0, self.duration - self.audio_start)
            lines.append("\n  <!-- 旁白音频 -->")
            lines.append(
                f'  <audio id="vo" class="clip" data-start="{self._fmt(self.audio_start)}" '
                f'data-duration="{self._fmt(audio_duration)}" data-track-index="9" '
                f'src="{html.escape(self.audio, quote=True)}"></audio>'
            )
        lines.append("\n</div> <!-- 主合成闭合 -->")
        return "\n".join(lines)

    def _scene_html(self, scene):
        scene_id = int(scene.get("i", scene.get("idx", 1)))
        kind = scene.get("kind", "timeline")
        start = self._fmt(float(scene.get("start", 0)))
        duration = self._fmt(float(scene.get("dur", scene.get("duration", 6))) + 0.6)
        era = self._escape(scene.get("era", "王朝"))
        year = self._escape(scene.get("year", ""))
        subtitle = self._escape(scene.get("subtitle", "DYNASTY"))
        caption = self._escape(scene.get("caption", ""))
        caption2 = self._escape(scene.get("caption2", ""))
        title = self._accent_title(scene.get("title", "王朝更替"))
        viz = self._viz_for(kind, scene_id, scene)
        return (
            f'<div class="scene clip scene-{scene_id} kind-{kind}" id="sc-{scene_id}" '
            f'data-start="{start}" data-duration="{duration}" data-track-index="{scene_id}">'
            f'<div class="scene-content">'
            f'<div class="era-tag"><span class="led"></span>{era} · <span style="color:#fff;letter-spacing:.08em">{year}</span></div>'
            f'<div class="year-line">{year}</div>'
            f'<div class="title-line">{title}</div>'
            f'<div class="subtitle-en">{subtitle}</div>'
            f'<div class="lede"><span class="pop2">{caption}</span> · <span class="pop">{caption2}</span></div>'
            f'</div>{viz}</div>'
        )

    def _render_scene_data(self):
        rows = []
        for scene in self.scenes:
            scene_id = int(scene.get("i", scene.get("idx", 1)))
            start = self._fmt(float(scene.get("start", 0)))
            duration = self._fmt(float(scene.get("dur", scene.get("duration", 6))))
            era = self._js(scene.get("era", ""))
            year = self._js(scene.get("year", ""))
            rows.append(f'    {{id:{scene_id}, start:{start}, dur:{duration}, era:"{era}", year:"{year}"}}')
        return "const SCENES = [\n" + ",\n".join(rows) + "\n  ];"

    def _viz_for(self, kind, scene_id, scene):
        if kind == "title":
            return '<div class="viz viz-title" id="viz-1"><div class="halo"></div><div class="rings"><span></span><span></span><span></span></div></div>'
        if kind == "origin":
            lines = scene.get("lines") or ["王权初定，礼制初成", "青铜与文字记录国家记忆", "华夏文明进入王朝叙事"]
            return (
                '<div class="viz viz-origin" id="viz-2"><div class="crt">'
                + "".join(f'<div class="line" id="o-l{i}">&gt; {self._escape(text)}</div>' for i, text in enumerate(lines[:3], 1))
                + f'</div><div class="big-year">{self._escape(scene.get("year", ""))}</div></div>'
            )
        if kind == "rules":
            nodes = "".join(f'<span class="node n{k}"></span>' for k in range(1, 9))
            edges = "".join(f'<span class="edge e{k}"></span>' for k in range(1, 8))
            chips = scene.get("chips") or ["封建 · 郡县", "车同轨 · 书同文", "制度塑造帝国"]
            return f'<div class="viz viz-rules" id="viz-3"><div class="graph">{edges}{nodes}</div><div class="chip" id="chip-rule1">{self._escape(chips[0])}</div><div class="chip" id="chip-rule2">{self._escape(chips[1])}</div><div class="chip alert" id="chip-rule3">{self._escape(chips[2])}</div></div>'
        if kind == "rl":
            return '<div class="viz viz-rl" id="viz-4"><div class="rl-board"><div class="agent" id="rl-agent"></div><div class="goal"></div><div class="reward" id="rl-r1">郡</div><div class="reward" id="rl-r2">州</div><div class="reward" id="rl-r3">都</div></div><div class="score" id="rl-score">疆域 <b>一统</b></div></div>'
        if kind == "llm":
            tokens = scene.get("tokens") or ["长安", "丝路", "科举", "诗歌", "盛世", "开放", "商旅", "制度", "融合", "→"]
            token_html = "".join(f'<span class="tok t{i}">{self._escape(token)}</span>' for i, token in enumerate(tokens[:10], 1))
            label = self._escape(scene.get("label", "制度 · 经济 · 文化 · 交流"))
            return f'<div class="viz viz-llm" id="viz-5"><div class="layers">{self._layers()}</div><div class="tokens">{token_html}</div><div class="label">{label}</div></div>'
        if kind == "agent":
            tools = scene.get("tools") or ["水运", "市舶", "火药", "印刷", "指南"]
            return f'<div class="viz viz-agent" id="viz-6">{self._tools(tools)}<div class="flow"><div class="step s1">农商</div><div class="arrow a1"></div><div class="step s2">城市</div><div class="arrow a2"></div><div class="step s3">海贸</div><div class="arrow a3"></div><div class="step s4">文明</div></div></div>'
        if kind == "multi":
            names = scene.get("nodes") or ["蒙古", "明初", "内阁", "航海", "边疆"]
            return f'<div class="viz viz-multi" id="viz-7"><div class="team">{self._agents(names)}<svg class="links" viewBox="0 0 600 600" preserveAspectRatio="none"><line x1="300" y1="60" x2="100" y2="260"/><line x1="300" y1="60" x2="500" y2="260"/><line x1="100" y1="260" x2="220" y2="540"/><line x1="500" y1="260" x2="380" y2="540"/><line x1="100" y1="260" x2="500" y2="260"/><line x1="220" y1="540" x2="380" y2="540"/></svg></div></div>'
        if kind == "future":
            slogan = self._escape(scene.get("slogan", "历史长河"))
            particles = "".join(f'<span class="p p{k}"></span>' for k in range(1, 17))
            return f'<div class="viz viz-future" id="viz-8"><div class="core"></div>{particles}<div class="slogan">{slogan}</div></div>'
        return '<div class="viz viz-title"><div class="halo"></div></div>'

    def _infer_duration(self):
        if not self.scenes:
            return 30
        return max(float(s.get("start", 0)) + float(s.get("dur", 6)) for s in self.scenes) + 2

    def _accent_title(self, title):
        clean = self._escape(title)
        if len(title) >= 2:
            prefix = self._escape(title[:2])
            suffix = self._escape(title[2:])
            return f'<span class="accent">{prefix}</span>{suffix}'
        return clean

    @staticmethod
    def _layers():
        return "".join(f'<div class="layer l{k}"></div>' for k in range(1, 5))

    def _tools(self, tools):
        return "".join(f'<div class="tool t{i}">{self._escape(tool)}</div>' for i, tool in enumerate(tools[:5], 1))

    def _agents(self, names):
        return "".join(f'<div class="a a{i}">{self._escape(name)}</div>' for i, name in enumerate(names[:5], 1))

    @staticmethod
    def _slug(value):
        slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", value).strip("-").lower()
        return slug or "dynasty-history"

    @staticmethod
    def _escape(value):
        return html.escape(str(value), quote=False)

    @staticmethod
    def _js(value):
        return str(value).replace("\\", "\\\\").replace('"', '\\"')

    @staticmethod
    def _fmt(value):
        text = f"{value:.3f}".rstrip("0").rstrip(".")
        return text or "0"

    @staticmethod
    def _normalize_fonts(text):
        replacements = {
            '"Noto Sans SC","PingFang SC",sans-serif': 'sans-serif',
            '"Noto Sans SC",sans-serif': 'sans-serif',
            '"Noto Sans SC", sans-serif': 'sans-serif',
            '"PingFang SC",sans-serif': 'sans-serif',
            '"Orbitron", "JetBrains Mono", monospace': 'monospace',
            '"Orbitron","JetBrains Mono",monospace': 'monospace',
            '"JetBrains Mono", monospace': 'monospace',
            '"JetBrains Mono",monospace': 'monospace',
            '"Orbitron",monospace': 'monospace',
            '"Orbitron", monospace': 'monospace',
            '"Microsoft YaHei", "SimHei", sans-serif': 'sans-serif',
            '"Microsoft YaHei", "SimHei", monospace': 'monospace',
            'Consolas, "Microsoft YaHei", monospace': 'monospace',
            'Consolas,"Microsoft YaHei",monospace': 'monospace',
            '"Microsoft YaHei",Consolas,monospace': 'monospace',
        }
        for source, target in replacements.items():
            text = text.replace(source, target)
        return text
