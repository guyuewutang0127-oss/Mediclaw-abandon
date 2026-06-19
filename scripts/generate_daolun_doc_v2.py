#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
处理中医学导论章节复习资料生成 - 优化版
读取PPT框架和PDF课本内容，生成结构化的复习文档
"""

import json
import zipfile
from xml.etree import ElementTree as ET
import os
import re

def extract_text_from_pptx(pptx_path):
    """从PPTX提取文本内容，按幻灯片组织"""
    slides_content = []
    
    with zipfile.ZipFile(pptx_path, 'r') as z:
        slide_files = [f for f in z.namelist() if f.startswith('ppt/slides/slide') and f.endswith('.xml')]
        slide_files.sort(key=lambda x: int(re.search(r'slide(\d+)\.xml', x).group(1)))
        
        for slide_file in slide_files:
            slide_num = int(re.search(r'slide(\d+)\.xml', slide_file).group(1))
            
            xml_content = z.read(slide_file)
            root = ET.fromstring(xml_content)
            
            texts = []
            for elem in root.iter():
                if elem.tag.endswith('}t') and elem.text:
                    text = elem.text.strip()
                    if text and len(text) > 0:
                        texts.append(text)
            
            # 清理文本
            cleaned_texts = []
            for text in texts:
                # 跳过页码、序号等
                if text in ['01', '02', '03', '1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.', '10.', 'л', '谢谢', '致谢', '']:
                    continue
                # 跳过演讲者信息
                if any(x in text for x in ['医院', '主讲', '教授', '博士', '讲师']) and len(text) < 100:
                    continue
                # 跳过太短的文本
                if len(text) < 3:
                    continue
                cleaned_texts.append(text)
            
            if cleaned_texts:
                slides_content.append({
                    'slide': slide_num,
                    'content': cleaned_texts
                })
    
    return slides_content

def read_pdf_json(json_path):
    """读取PDF解析的JSON结果"""
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    if data.get('ok'):
        return data.get('text', '')
    else:
        print(f"Error: {data.get('error', {}).get('message', 'Unknown error')}")
        return None

def find_best_match(pdf_text, keyword, min_length=100, max_length=600):
    """在PDF文本中查找与关键词最匹配的内容"""
    if not pdf_text or not keyword:
        return None
    
    # 分段
    paragraphs = [p.strip() for p in pdf_text.split('\n') if p.strip()]
    
    best_match = None
    best_score = 0
    
    for para in paragraphs:
        if len(para) < min_length or len(para) > max_length:
            continue
        
        # 计算匹配分数
        score = 0
        # 如果包含完整关键词，加分
        if keyword in para:
            score += 10
        
        # 如果包含关键词的部分内容，也加分
        keyword_parts = [p for p in keyword.split('，') if len(p) > 3]
        for part in keyword_parts[:2]:  # 只取前两部分
            if part in para:
                score += 3
        
        # 优先选择长度适中的段落
        if 150 < len(para) < 400:
            score += 2
        
        if score > best_score:
            best_score = score
            best_match = para
    
    if best_match:
        # 清理文本
        cleaned = re.sub(r'<[^\u003e]*\u003e', '', best_match)
        cleaned = cleaned.replace('\n', ' ').strip()
        return cleaned
    
    return None

def generate_study_doc(ppt_slides, pdf_text, output_path):
    """生成复习文档"""
    doc_lines = []
    used_content = set()  # 用于去重
    
    # 文档标题
    doc_lines.append("# 中医学基础 - 第一章 导论")
    doc_lines.append("")
    doc_lines.append("---")
    doc_lines.append("")
    
    current_section = None
    
    for slide in ppt_slides:
        slide_num = slide['slide']
        content = slide['content']
        
        if not content:
            continue
        
        # 第一行通常是标题
        title = content[0] if content else ""
        
        # 跳过只有"谢谢"的幻灯片
        if title in ['谢谢', 'л', '致谢', '谢'] or len(content) < 2:
            continue
        
        # 检测是否是主要章节标题
        is_main_section = any(marker in title for marker in ['一、', '二、', '三、', '四、', '五、'])
        
        if is_main_section:
            # 主要章节
            current_section = title
            doc_lines.append(f"## {title}")
            doc_lines.append("")
        else:
            # 子章节
            doc_lines.append(f"### {title}")
            doc_lines.append("")
        
        # 处理内容点
        for point in content[1:]:
            if len(point) < 5:
                continue
            
            # 跳过演讲者信息
            if any(x in point for x in ['医院', '主讲', '教授', '博士', '讲师', '大学']) and len(point) < 100:
                continue
            
            # 跳过已处理过的内容
            if point in used_content:
                continue
            used_content.add(point)
            
            # 如果是小标题格式
            if point.startswith('(') and ')' in point[:10]:
                doc_lines.append(f"#### {point}")
                doc_lines.append("")
            elif point.startswith('一、') or point.startswith('二、') or point.startswith('三、'):
                doc_lines.append(f"#### {point}")
                doc_lines.append("")
            else:
                # 从PDF中查找相关内容
                related = find_best_match(pdf_text, point)
                if related and related not in used_content:
                    used_content.add(related)
                    doc_lines.append(related)
                    doc_lines.append("")
                else:
                    # 如果找不到相关内容，直接列出要点
                    doc_lines.append(f"- {point}")
                    doc_lines.append("")
        
        doc_lines.append("---")
        doc_lines.append("")
    
    # 写入文档
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(doc_lines))
    
    print(f"文档已生成: {output_path}")
    print(f"总字符数: {len(''.join(doc_lines))}")

if __name__ == "__main__":
    pptx_path = r"D:\openclaw\workspace\chapter1_daolun.pptx"
    pdf_json_path = r"C:\Users\Laurrie\AppData\Local\Temp\paddleocr\doc-parsing\results\result_20260405_234340_376935_a2acbc4a.json"
    output_path = r"D:\openclaw\workspace\01_导论_复习资料_优化版.md"
    
    print("=" * 60)
    print("中医学导论复习资料生成器 - 优化版")
    print("=" * 60)
    
    print("\n[1/3] 正在读取PPT内容...")
    ppt_slides = extract_text_from_pptx(pptx_path)
    print(f"读取了 {len(ppt_slides)} 页幻灯片")
    
    print("\n[2/3] 正在读取PDF内容...")
    pdf_text = read_pdf_json(pdf_json_path)
    
    if pdf_text:
        print(f"PDF文本长度: {len(pdf_text)} 字符")
        
        print("\n[3/3] 正在生成复习文档...")
        generate_study_doc(ppt_slides, pdf_text, output_path)
        print("\n完成!")
    else:
        print("错误: 无法读取PDF内容")
