#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
HyperFrames 视频生成 Skill - 命令行入口
"""
import click
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

@click.group()
def cli():
    """HyperFrames 视频生成工具"""
    pass

@cli.command()
@click.argument('config_path')
@click.argument('output_dir')
@click.option('--style', default='tech-dark', help='风格模板: tech-dark, minimal-light, cyber-punk')
def generate(config_path, output_dir, style):
    """从配置文件生成视频项目"""
    click.echo(f'正在生成视频项目...')
    click.echo(f'  配置文件: {config_path}')
    click.echo(f'  输出目录: {output_dir}')
    click.echo(f'  风格模板: {style}')
    
    try:
        from core.generator import VideoGenerator
        result = VideoGenerator.from_config(config_path, output_dir, style)
        click.echo(click.style(f'生成成功! 项目路径: {result}', fg='green'))
        click.echo(f'\n下一步:')
        click.echo(f'  cd {output_dir}')
        click.echo(f'  npm run dev     # 预览')
        click.echo(f'  npm run render  # 渲染')
    except Exception as e:
        click.echo(click.style(f'生成失败: {e}', fg='red'), err=True)
        sys.exit(1)

@cli.command()
@click.argument('name')
@click.argument('output_dir')
def template(name, output_dir):
    """生成配置模板文件"""
    templates = {
        'basic': {
            'duration': 30,
            'fps': 30,
            'width': 1920,
            'height': 1080,
            'voice': 'zh-CN-YunjianNeural',
            'scenes': [
                {'i': 1, 'start': 0, 'dur': 10, 'era': '第一章', 'year': '2024', 
                 'title': '标题', 'subtitle': 'SUBTITLE', 
                 'caption': '旁白第一行', 'caption2': '旁白第二行', 'kind': 'title'}
            ]
        }
    }
    
    if name not in templates:
        click.echo(f'未知模板: {name}')
        return
    
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'scenes.json')
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(templates[name], f, ensure_ascii=False, indent=2)
    
    click.echo(f'模板已生成: {output_path}')

@cli.command()
def list_scenes():
    """列出所有可用场景类型"""
    scenes = [
        ('title', '大标题 + 粒子背景', '开场 / 章节标题'),
        ('origin', 'CRT终端 + 打字机效果', '历史起源 / 年代介绍'),
        ('rules', '节点图谱 + 规则连线', '逻辑系统 / 专家系统'),
        ('rl', '网格环境 + 智能体移动', '强化学习 / 决策过程'),
        ('llm', '注意力机制 + Token流', '大语言模型 / NLP'),
        ('agent', '环形工具流 + 辐射动画', '自主Agent / 工具使用'),
        ('multi', '多节点协作 + 信息网络', '多智能体 / 系统协作'),
        ('future', '粒子聚合 + 能量场扩散', '未来展望 / 总结'),
        ('timeline', '时间轴推进 + 里程碑', '发展历程 / 时间线'),
        ('compare', '左右对比 + 数据图表', '对比分析 / 数据展示'),
        ('code', '代码编辑器 + 语法高亮', '技术实现 / 代码演示'),
    ]
    
    click.echo('可用场景类型:\n')
    for kind, visual, usage in scenes:
        click.echo(f'  {click.style(kind, fg="cyan")}')
        click.echo(f'    视觉: {visual}')
        click.echo(f'    适用: {usage}\n')

if __name__ == '__main__':
    cli()