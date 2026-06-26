---
name: reusable-video-generator
description: 生成可复用的 HyperFrames 视频项目，支持科技发展史、产品介绍、教育讲解等多场景动画视频，包含场景模板、中文旁白、预览和渲染工作流。
metadata:
  short-description: 可复用 HyperFrames 视频生成器
---
# HyperFrames 视频生成 Skill v1.1

## 功能简介
一键生成专业级 1080p 动画视频，支持 10+ 场景类型、中文旁白、字幕同步。

## 快速开始

### 1. 准备场景配置 (scenes.json)
 `json
{
  "duration": 60,
  "fps": 30,
  "width": 1920,
  "height": 1080,
  "voice": "zh-CN-YunjianNeural",
  "scenes": [
    {
      "i": 1,
      "start": 0,
      "dur": 8,
      "era": "序言",
      "year": "2024", 
      "title": "视频标题",
      "subtitle": "SUBTITLE",
      "caption": "第一行旁白",
      "caption2": "第二行旁白",
      "kind": "title"
    }
  ]
}
 `

### 2. 生成视频项目
 `bash
cd skill
python cli.py generate scenes.json ../my_video --style tech-dark
 `

### 3. 预览和渲染
 `bash
cd ../my_video
npm run dev      # 浏览器预览 http://localhost:3002
npm run render   # 渲染输出 MP4
 `

## 场景类型 (kind)
| 类型 | 视觉效果 | 适用场景 |
|------|----------|----------|
| title | 大标题+粒子背景 | 开场/章节标题 |
| origin | CRT终端+打字机 | 历史起源 |
| rules | 节点图谱+连线 | 逻辑系统 |
| rl | 网格+智能体移动 | 强化学习 |
| llm | 注意力机制+Token流 | 大语言模型 |
| agent | 环形工具流+辐射 | 自主Agent |
| multi | 多节点协作网络 | 多智能体 |
| future | 粒子聚合+能量场 | 未来展望 |
| timeline | 时间轴+里程碑 | 发展历程 |
| compare | 左右对比+图表 | 数据分析 |
| code | 代码编辑器+高亮 | 技术演示 |

## 风格模板
- 	ech-dark: 暗黑科技风 (默认)
- minimal-light: 简洁明亮风
- cyber-punk: 赛博朋克风

## 目录结构
 `
skill/
├── SKILL.md           # 本文档
├── cli.py             # 命令行入口
├── requirements.txt   # Python依赖
├── core/              # 核心模块
│   ├── generator.py   # 项目生成器
│   └── builder.py     # 场景构建器
├── utils/             # 工具函数
├── templates/         # 项目模板
└── scenes/            # 场景组件库
 `