#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
处理中医学复习资料生成
读取PPT框架和PDF课本内容，生成结构化的复习文档
"""

import json
import zipfile
from xml.etree import ElementTree as ET
import os
import re

# 命名空间
NAMESPACES = {
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
}

def extract_text_from_pptx(pptx_path):
    """从PPTX提取文本内容"""
    text_content = []
    
    with zipfile.ZipFile(pptx_path, 'r') as z:
        # 获取幻灯片列表
        slide_files = [f for f in z.namelist() if f.startswith('ppt/slides/slide') and f.endswith('.xml')]
        slide_files.sort()
        
        for slide_file in slide_files:
            slide_num = int(re.search(r'slide(\d+)\.xml', slide_file).group(1))
            slide_text = {"slide": slide_num, "title": "", "content": []}
            
            xml_content = z.read(slide_file)
            root = ET.fromstring(xml_content)
            
            # 提取所有文本
            for elem in root.iter():
                if elem.tag.endswith('}t'):  # 文本元素
                    text = elem.text
                    if text and text.strip():
                        slide_text["content"].append(text.strip())
            
            if slide_text["content"]:
                slide_text["title"] = slide_text["content"][0] if slide_text["content"] else ""
                text_content.append(slide_text)
    
    return text_content

def read_pdf_json(json_path):
    """读取PDF解析的JSON结果"""
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    if data.get('ok'):
        return data.get('text', '')
    else:
        print(f"Error: {data.get('error', {}).get('message', 'Unknown error')}")
        return None

def extract_key_concepts(text, keywords):
    """从文本中提取关键概念"""
    concepts = []
    lines = text.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # 检查是否包含关键词
        for keyword in keywords:
            if keyword in line and len(line) < 200:  # 避免太长的段落
                concepts.append(line)
                break
    
    return list(set(concepts))  # 去重

def generate_study_doc(ppt_content, pdf_text, output_path):
    """生成复习文档"""
    doc_lines = []
    
    # 文档标题
    doc_lines.append("# 中医学基础 - 导论 复习资料")
    doc_lines.append("")
    doc_lines.append("---")
    doc_lines.append("")
    
    # 根据PPT结构组织内容
    for slide in ppt_content:
        slide_num = slide['slide']
        title = slide['title']
        content = slide['content']
        
        # 跳过空幻灯片
        if not content:
            continue
        
        # 添加章节标题
        doc_lines.append(f"## {title}")
        doc_lines.append("")
        
        # 根据PPT内容点，从PDF中找到对应知识点
        for point in content[1:]:  # 跳过标题
            if len(point) < 5:  # 跳过太短的文本
                continue
            
            doc_lines.append(f"### {point}")
            doc_lines.append("")
            
            # 从PDF中查找相关内容
            related_content = find_related_content(pdf_text, point)
            if related_content:
                doc_lines.append(related_content)
                doc_lines.append("")
            else:
                doc_lines.append("（待补充详细内容）")
                doc_lines.append("")
        
        doc_lines.append("---")
        doc_lines.append("")
    
    # 写入文档
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(doc_lines))
    
    print(f"文档已生成: {output_path}")

def find_related_content(pdf_text, keyword):
    """在PDF文本中查找与关键词相关的内容"""
    # 简化处理：查找包含关键词的段落
    paragraphs = pdf_text.split('\n\n')
    
    for para in paragraphs:
        if keyword in para and len(para) > 50:
            # 清理文本
            cleaned = para.replace('\n', ' ').strip()
            if len(cleaned) < 500:  # 限制长度
                return cleaned
    
    return None

if __name__ == "__main__":
    # 文件路径
    pptx_path = r"D:\openclaw\workspace\temp_chapter1.pptx"
    pdf_json_path = r"C:\Users\Laurrie\AppData\Local\Temp\paddleocr\doc-parsing\results\result_20260405_234340_376935_a2acbc4a.json"
    output_path = r"D:\openclaw\workspace\导论_复习资料_新版.md"
    
    print("正在读取PPT内容...")
    ppt_content = extract_text_from_pptx(pptx_path)
    print(f"读取了 {len(ppt_content)} 页幻灯片")
    
    print("\nPPT结构预览:")
    for slide in ppt_content[:5]:  # 只显示前5页
        print(f"  幻灯片 {slide['slide']}: {slide['title'][:50]}...")
    
    print("\n正在读取PDF内容...")
    pdf_text = read_pdf_json(pdf_json_path)
    
    if pdf_text:
        print(f"PDF文本长度: {len(pdf_text)} 字符")
        print("\n正在生成复习文档...")
        generate_study_doc(ppt_content, pdf_text, output_path)
    else:
        print("无法读取PDF内容")
