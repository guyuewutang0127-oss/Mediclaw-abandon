import fitz
import os
import re

# 读取PDF文件
pdf_path = r"D:\openclaw\医学书\内科学（第10版）\21. 内科学（第10版）.pdf"

# 打开PDF
doc = fitz.open(pdf_path)

# 收集所有文本
all_text = []
for page_num in range(min(20, len(doc))):
    page = doc[page_num]
    text = page.get_text()
    all_text.append(f"=== 第 {page_num + 1} 页 ===\n{text}\n")

doc.close()

# 保存到文件
with open(r"D:\openclaw\workspace\pdf_extract_output.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(all_text))

print("PDF文本已提取并保存到 pdf_extract_output.txt")
