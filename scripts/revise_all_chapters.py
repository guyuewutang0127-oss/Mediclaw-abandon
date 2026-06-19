# -*- coding: utf-8 -*-
"""
批量修改所有章节的复习资料，按照最终版格式
"""
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os
import re

def revise_document(source_path, output_path, chapter_title):
    """按照最终版格式修改文档"""
    
    doc = Document(source_path)
    new_doc = Document()
    
    # 设置默认字体
    style = new_doc.styles['Normal']
    font = style.font
    font.name = '宋体'
    font.size = Pt(10.5)
    
    # 添加标题
    title = new_doc.add_paragraph()
    title_run = title.add_run(chapter_title)
    title_run.font.size = Pt(16)
    title_run.font.bold = True
    title_run.font.name = '黑体'
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # 添加来源
    source = new_doc.add_paragraph()
    source_run = source.add_run('《中医学（第10版）》')
    source_run.font.size = Pt(10.5)
    source_run.font.name = '宋体'
    source.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    new_doc.add_paragraph()  # 空行
    
    # 处理原始文档的段落
    for para in doc.paragraphs[3:]:  # 跳过标题和来源
        text = para.text.strip()
        if not text:
            continue
        
        # 跳过PPT标记
        if '【PPT' in text or 'PPT特色' in text or 'PPT重点' in text:
            continue
        
        # 跳过演讲者名字等无关信息
        if len(text) < 15 and ('老师' in text or '教授' in text or '博士' in text or '讲师' in text):
            continue
        
        # 跳过速记口诀
        if '口诀' in text and ('速记' in text or '记忆' in text):
            continue
        
        # 跳过易错点提醒（保留重要提醒）
        if '易错' in text and '注意' in text and len(text) < 30:
            continue
        
        # 识别章节标题（一、二、三等）
        if re.match(r'^[一二三四五六七八九十]+、', text):
            heading = new_doc.add_paragraph()
            run = heading.add_run(text)
            run.font.size = Pt(14)
            run.font.bold = True
            run.font.name = '黑体'
            continue
        
        # 识别小标题
        if re.match(r'^[（(][一二三四五六七八九十]+[）)]', text) or \
           re.match(r'^\d+[\.、]', text):
            sub_heading = new_doc.add_paragraph()
            run = sub_heading.add_run(text)
            run.font.size = Pt(11)
            run.font.bold = True
            run.font.name = '宋体'
            continue
        
        # 普通内容
        if len(text) > 5:
            content = new_doc.add_paragraph()
            # 添加项目符号
            if not text.startswith('（') and not text.startswith('('):
                text = '（1）' + text
            run = content.add_run(text)
            run.font.size = Pt(10.5)
            run.font.name = '宋体'
    
    # 保存新文档
    new_doc.save(output_path)
    return True

# 定义要处理的文件
files_to_process = [
    {
        'source': r'D:\openclaw\学科复习\中医学\02_上篇_藏象学说\02_第二章_藏象学说_复习资料.docx',
        'output': r'D:\openclaw\学科复习\中医学\02_上篇_藏象学说\02_第二章_藏象学说_复习资料_修订版.docx',
        'title': '第二章 藏象学说'
    },
    {
        'source': r'D:\openclaw\学科复习\中医学\03_上篇_病因病机\03_第三章_病因病机_复习资料.docx',
        'output': r'D:\openclaw\学科复习\中医学\03_上篇_病因病机\03_第三章_病因病机_复习资料_修订版.docx',
        'title': '第三章 病因病机'
    },
    {
        'source': r'D:\openclaw\学科复习\中医学\04_上篇_四诊\04_第四章_四诊_复习资料.docx',
        'output': r'D:\openclaw\学科复习\中医学\04_上篇_四诊\04_第四章_四诊_复习资料_修订版.docx',
        'title': '第四章 四诊'
    },
    {
        'source': r'D:\openclaw\学科复习\中医学\05_上篇_辨证\05_第五章_辨证_复习资料.docx',
        'output': r'D:\openclaw\学科复习\中医学\05_上篇_辨证\05_第五章_辨证_复习资料_修订版.docx',
        'title': '第五章 辨证'
    },
    {
        'source': r'D:\openclaw\学科复习\中医学\06_上篇_防治原则与治法\06_第六章_防治原则与治法_复习资料.docx',
        'output': r'D:\openclaw\学科复习\中医学\06_上篇_防治原则与治法\06_第六章_防治原则与治法_复习资料_修订版.docx',
        'title': '第六章 防治原则与治法'
    }
]

# 处理所有文件
for item in files_to_process:
    try:
        revise_document(item['source'], item['output'], item['title'])
        print(f"已处理: {item['title']}")
    except Exception as e:
        print(f"处理失败 {item['title']}: {e}")

print("\n所有文档处理完成！")
