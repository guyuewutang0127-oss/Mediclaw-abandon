# -*- coding: utf-8 -*-
"""
分析最终版文档的结构特点
"""
from docx import Document
import os

file_path = r'D:\openclaw\学科复习\中医学\01_上篇_导论\01_导论_复习资料_最终版.docx'

doc = Document(file_path)

# 分析文档结构
structure = {
    'title': '',
    'source': '',
    'sections': [],
    'current_section': None
}

for para in doc.paragraphs:
    text = para.text.strip()
    if not text:
        continue
    
    style = para.style.name if para.style else "Normal"
    
    # 识别标题
    if style == 'Title':
        structure['title'] = text
    # 识别来源
    elif '第10版' in text or '《中医学》' in text:
        structure['source'] = text
    # 识别一级标题
    elif style == 'Heading 1':
        structure['current_section'] = {
            'title': text,
            'content': []
        }
        structure['sections'].append(structure['current_section'])
    # 识别内容
    elif structure['current_section']:
        structure['current_section']['content'].append({
            'style': style,
            'text': text
        })

# 输出结构
print("=" * 60)
print("文档结构分析")
print("=" * 60)
print(f"\n标题: {structure['title']}")
print(f"来源: {structure['source']}")
print(f"\n章节数: {len(structure['sections'])}")

for i, section in enumerate(structure['sections']):
    print(f"\n{i+1}. {section['title']}")
    print(f"   内容项数: {len(section['content'])}")
    # 显示前3项
    for j, item in enumerate(section['content'][:3]):
        print(f"   - [{item['style']}] {item['text'][:50]}...")
