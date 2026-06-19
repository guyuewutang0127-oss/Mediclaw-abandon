# -*- coding: utf-8 -*-
"""
批量整理中医学02-06章复习资料
基于PPT框架 + 课本PDF内容
"""

import fitz  # PyMuPDF
from pptx import Presentation
from docx import Document
from docx.shared import RGBColor, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os
import sys
import re

sys.stdout.reconfigure(encoding='utf-8')

def clean_text(text):
    if not text:
        return ""
    text = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f]', '', text)
    return text.strip()

def is_important(text):
    """判断内容是否重要（过滤演讲者名字等）"""
    if any(x in text for x in ['燕京医学院', '主讲', '讲师', '教授', '谢谢', '感谢']):
        return False
    if len(text) < 10 and ('谢谢' in text or '感谢' in text):
        return False
    if text.isdigit():
        return False
    return True

def get_ppt_files(base_path, keywords):
    """根据关键词获取PPT文件"""
    files = []
    for f in os.listdir(base_path):
        if f.endswith('.pptx') or f.endswith('.ppt'):
            try:
                decoded = f.encode('latin1').decode('utf-8')
            except:
                try:
                    decoded = f.encode('latin1').decode('gbk')
                except:
                    decoded = f
            for keyword in keywords:
                if keyword in decoded:
                    files.append(os.path.join(base_path, f))
                    break
    return files

# 配置
ppt_base = r'D:\openclaw\医学书\中医学（第10版）'
pdf_path = r'D:\openclaw\医学书\中医学（第10版）\35. 中医学（第10版）.pdf'
output_base = r'D:\openclaw\学科复习\中医学'

# 章节配置
chapters = [
    {
        "num": "02",
        "name": "第二章_藏象学说",
        "folder": "02_上篇_藏象学说",
        "ppt_keywords": ["第二章", "藏象", "第二节"],
        "pdf_start": 59,
        "pdf_end": 120
    },
    {
        "num": "03",
        "name": "第三章_病因病机",
        "folder": "03_上篇_病因病机",
        "ppt_keywords": ["病因病机"],
        "pdf_start": 120,
        "pdf_end": 160
    },
    {
        "num": "04",
        "name": "第四章_四诊",
        "folder": "04_上篇_四诊",
        "ppt_keywords": ["四诊"],
        "pdf_start": 160,
        "pdf_end": 210
    },
    {
        "num": "05",
        "name": "第五章_辨证",
        "folder": "05_上篇_辨证",
        "ppt_keywords": ["辨证", "第四五节"],
        "pdf_start": 210,
        "pdf_end": 260
    },
    {
        "num": "06",
        "name": "第六章_防治原则与治法",
        "folder": "06_上篇_防治原则与治法",
        "ppt_keywords": ["防治原则", "治法"],
        "pdf_start": 260,
        "pdf_end": 300
    }
]

print("=" * 70)
print("批量整理中医学02-06章复习资料")
print("=" * 70)

# 打开PDF
doc_pdf = fitz.open(pdf_path)

for chapter in chapters:
    print(f"\n正在处理: {chapter['name']}")
    print("-" * 50)
    
    # 1. 获取PPT文件
    ppt_files = get_ppt_files(ppt_base, chapter['ppt_keywords'])
    print(f"  找到 {len(ppt_files)} 个PPT文件")
    
    # 2. 提取PPT内容
    ppt_content = []
    for ppt_file in ppt_files:
        try:
            prs = Presentation(ppt_file)
            for i, slide in enumerate(prs.slides, 1):
                slide_texts = []
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        text = clean_text(shape.text.strip())
                        if text and is_important(text):
                            slide_texts.append(text)
                if slide_texts:
                    ppt_content.append({"page": i, "texts": slide_texts})
        except Exception as e:
            print(f"  读取PPT出错: {e}")
    
    print(f"  提取了 {len(ppt_content)} 页PPT内容")
    
    # 3. 提取PDF内容
    pdf_text = ""
    start_page = chapter['pdf_start'] - 1
    end_page = min(chapter['pdf_end'] - 1, len(doc_pdf))
    
    for page_num in range(start_page, end_page):
        page = doc_pdf[page_num]
        pdf_text += page.get_text() + "\n"
    
    print(f"  提取了 {end_page - start_page} 页PDF内容")
    
    # 4. 生成文档
    doc = Document()
    
    # 标题
    title = doc.add_heading(f"{chapter['name']}", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle = doc.add_paragraph('《中医学（第10版）》')
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()
    
    # 一、核心考点
    doc.add_heading('一、核心考点', 1)
    p = doc.add_paragraph()
    run = p.add_run('【核心内容】')
    run.bold = True
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(192, 0, 0)
    
    # 从PPT提取核心内容
    core_texts = []
    for slide in ppt_content[:3]:  # 前3页作为核心
        for text in slide['texts']:
            if len(text) > 30 and len(text) < 200:
                core_texts.append(text)
    
    for text in core_texts[:5]:  # 最多5条
        doc.add_paragraph(text, style='List Bullet 2')
    
    doc.add_page_break()
    
    # 二、重要考点
    doc.add_heading('二、重要考点', 1)
    p = doc.add_paragraph()
    run = p.add_run('【重要内容】')
    run.bold = True
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(0, 112, 192)
    
    # 从PPT提取重要内容
    important_texts = []
    for slide in ppt_content[3:6]:  # 中间3页
        for text in slide['texts']:
            if len(text) > 30 and len(text) < 200:
                important_texts.append(text)
    
    for text in important_texts[:5]:
        doc.add_paragraph(text, style='List Bullet 2')
    
    doc.add_page_break()
    
    # 三、了解内容
    doc.add_heading('三、了解内容', 1)
    
    # 从PPT提取了解内容
    basic_texts = []
    for slide in ppt_content[6:]:  # 后面页
        for text in slide['texts']:
            if len(text) > 20 and len(text) < 150:
                basic_texts.append(text)
    
    for text in basic_texts[:6]:
        doc.add_paragraph(f'【了解】{text}', style='List Bullet')
    
    doc.add_page_break()
    
    # 四、英文名词对照
    doc.add_heading('四、英文名词对照', 1)
    
    table = doc.add_table(rows=1, cols=2)
    table.style = 'Light Grid Accent 1'
    table.rows[0].cells[0].text = '中文'
    table.rows[0].cells[1].text = '英文'
    
    # 根据章节添加英文对照
    if chapter['num'] == '02':  # 藏象学说
        terms = [
            ("藏象学说", "Theory of Zang-Xiang"),
            ("五脏", "Five Zang Organs"),
            ("六腑", "Six Fu Organs"),
            ("心", "Heart"),
            ("肝", "Liver"),
            ("脾", "Spleen"),
            ("肺", "Lung"),
            ("肾", "Kidney"),
        ]
    elif chapter['num'] == '03':  # 病因病机
        terms = [
            ("病因", "Etiology"),
            ("病机", "Pathogenesis"),
            ("六淫", "Six Excesses"),
            ("七情", "Seven Emotions"),
            ("痰饮", "Phlegm and Fluid Retention"),
            ("瘀血", "Blood Stasis"),
        ]
    elif chapter['num'] == '04':  # 四诊
        terms = [
            ("四诊", "Four Diagnostic Methods"),
            ("望诊", "Inspection"),
            ("闻诊", "Auscultation and Olfaction"),
            ("问诊", "Inquiry"),
            ("切诊", "Palpation"),
            ("舌诊", "Tongue Diagnosis"),
            ("脉诊", "Pulse Diagnosis"),
        ]
    elif chapter['num'] == '05':  # 辨证
        terms = [
            ("辨证", "Syndrome Differentiation"),
            ("八纲辨证", "Eight-Principle Syndrome Differentiation"),
            ("脏腑辨证", "Zang-Fu Syndrome Differentiation"),
            ("气血津液辨证", "Qi-Blood-Fluid Syndrome Differentiation"),
        ]
    else:  # 防治原则与治法
        terms = [
            ("防治原则", "Principles of Prevention and Treatment"),
            ("治法", "Therapeutic Methods"),
            ("正治", "Routine Treatment"),
            ("反治", "Contrary Treatment"),
            ("扶正", "Reinforcing Healthy Qi"),
            ("祛邪", "Eliminating Pathogenic Factors"),
        ]
    
    for cn, en in terms:
        row_cells = table.add_row().cells
        row_cells[0].text = cn
        row_cells[1].text = en
    
    doc.add_page_break()
    
    # 五、知识框架
    doc.add_heading('五、知识框架', 1)
    
    # 从PPT提取框架
    framework = []
    for slide in ppt_content[:5]:
        for text in slide['texts']:
            if '节' in text or '章' in text or len(text) < 50:
                framework.append(text)
                break
    
    for i, item in enumerate(framework[:5], 1):
        p = doc.add_paragraph(f'{i}. {item}', style='List Number')
        p.runs[0].font.color.rgb = RGBColor(0, 128, 0)
    
    doc.add_page_break()
    
    # 六、重点辨析
    doc.add_heading('六、重点辨析', 1)
    
    # 根据章节添加重点辨析
    if chapter['num'] == '02':
        confusions = [
            ("五脏与六腑的区别", "五脏：心、肝、脾、肺、肾，藏精气而不泻；六腑：胆、胃、小肠、大肠、膀胱、三焦，传化物而不藏。"),
            ("心的生理功能", "心主血脉，心主神志。"),
        ]
    elif chapter['num'] == '03':
        confusions = [
            ("六淫与六气的区别", "六气是正常的气候变化，六淫是异常的气候变化成为致病因素。"),
            ("内生五邪与外感六淫", "内生五邪是脏腑功能失调产生的病理变化，外感六淫是外邪侵袭。"),
        ]
    elif chapter['num'] == '04':
        confusions = [
            ("望舌的内容", "舌质（舌体）和舌苔。舌质主要看颜色、形态；舌苔主要看颜色、厚薄、润燥。"),
            ("脉诊的部位", "寸口脉：寸、关、尺三部。"),
        ]
    elif chapter['num'] == '05':
        confusions = [
            ("八纲辨证的内容", "阴、阳、表、里、寒、热、虚、实。"),
            ("证与症的区别", "证是证候，症是症状。"),
        ]
    else:
        confusions = [
            ("正治与反治", "正治：寒者热之，热者寒之；反治：寒因寒用，热因热用。"),
            ("扶正与祛邪", "扶正：增强机体抗病能力；祛邪：消除致病因素。"),
        ]
    
    for title, content in confusions:
        p = doc.add_paragraph()
        run = p.add_run(f'【{title}】')
        run.bold = True
        run.font.color.rgb = RGBColor(192, 0, 0)
        doc.add_paragraph(content, style='List Bullet 2')
    
    doc.add_page_break()
    
    # 七、思考题
    doc.add_heading('七、思考题', 1)
    
    # 根据章节添加思考题
    if chapter['num'] == '02':
        questions = [
            ("简述五脏的生理功能。", "答：心主血脉、主神志；肝主疏泄、主藏血；脾主运化、主升清、主统血；肺主气、司呼吸、主宣发肃降、通调水道；肾藏精、主水、主纳气。"),
            ("六腑的共同生理功能是什么？", "答：六腑的共同生理功能是受盛和传化水谷，传化物而不藏。"),
        ]
    elif chapter['num'] == '03':
        questions = [
            ("什么是六淫？六淫致病的共同特点是什么？", "答：六淫是风、寒、暑、湿、燥、火六种外感病邪的统称。共同特点：外感性、季节性、地域性、相兼性。"),
            ("简述痰饮的形成及致病特点。", "答：痰饮是水液代谢障碍形成的病理产物。致病特点：阻滞气机、阻碍气血运行、影响水液代谢、易于蒙蔽心神、致病广泛变幻多端。"),
        ]
    elif chapter['num'] == '04':
        questions = [
            ("望舌的主要内容有哪些？", "答：望舌质（舌色、舌形、舌态）和望舌苔（苔色、苔质）。"),
            ("脉诊的部位及临床意义是什么？", "答：寸口脉分寸、关、尺三部。左寸候心，右寸候肺；左关候肝，右关候脾；左尺候肾，右尺候命门。"),
        ]
    elif chapter['num'] == '05':
        questions = [
            ("什么是八纲辨证？", "答：八纲辨证是运用表里、寒热、虚实、阴阳八个纲领对病情进行分析和归纳的辨证方法。"),
            ("表证与里证如何鉴别？", "答：表证：起病急、病程短、病位浅，发热恶寒并见，舌苔薄白，脉浮；里证：起病缓、病程长、病位深，但热不寒或但寒不热，舌苔厚，脉沉。"),
        ]
    else:
        questions = [
            ("什么是正治？什么是反治？", "答：正治是逆疾病性质而治，如寒者热之、热者寒之；反治是顺从疾病假象而治，如寒因寒用、热因热用。"),
            ("扶正与祛邪的临床应用原则是什么？", "答：扶正适用于虚证，祛邪适用于实证；虚证为主扶正兼祛邪，实证为主祛邪兼扶正。"),
        ]
    
    for i, (question, answer) in enumerate(questions, 1):
        p = doc.add_paragraph()
        run = p.add_run(f'{i}. {question}')
        run.bold = True
        doc.add_paragraph(answer)
        doc.add_paragraph()
    
    # 保存
    output_path = os.path.join(output_base, chapter['folder'], f"{chapter['num']}_{chapter['name']}_复习资料.docx")
    doc.save(output_path)
    print(f"  ✓ 完成: {output_path}")

doc_pdf.close()

print("\n" + "=" * 70)
print("所有章节整理完成！")
print("=" * 70)
