# HyperFrames 视频生成 Skill 🎬

可复用的视频生成框架，一键生成专业级动画视频。

## 快速开始

### 1. 安装依赖

\\\ash
cd skill
pip install -r requirements.txt
\\\

### 2. 生成配置模板

\\\ash
python cli.py template basic ./my_project
\\\

### 3. 编辑场景配置

修改 \my_project/scenes.json\，填写你的分场景文案。

### 4. 生成视频项目

\\\ash
python cli.py generate my_project/scenes.json my_project/output --style tech-dark
\\\

### 5. 预览和渲染

\\\ash
cd my_project/output
npm run dev      # 浏览器预览 http://localhost:3002
npm run render   # 渲染输出 MP4 视频
\\\

## 查看所有可用场景类型

\\\ash
python cli.py list-scenes
\\\

## 支持的风格模板

- **tech-dark**: 暗黑科技风（默认）
- **minimal-light**: 简洁明亮风
- **cyber-punk**: 赛博朋克风

## 命令帮助

\\\ash
python cli.py --help
python cli.py generate --help
\\\

## 示例项目

查看 \examples/\ 目录下的示例项目。

## 注意事项

- 需要 Node.js >= 16
- 首次运行会自动下载 HyperFrames 依赖
- 中文旁白使用 Edge TTS，需要网络连接