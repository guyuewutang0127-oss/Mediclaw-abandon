from pptx import Presentation
import os

# 读取PPT文件
ppt_path = r"D:\openclaw\医学书\内科学（第10版）\呼吸系统总论.pptx"

# 检查文件是否存在
if not os.path.exists(ppt_path):
    print(f"文件不存在: {ppt_path}")
    exit(1)

print(f"使用文件路径: {ppt_path}")
print(f"文件存在: {os.path.exists(ppt_path)}")

# 打开PPT
prs = Presentation(ppt_path)

# 收集所有内容
output_lines = []
output_lines.append("=" * 60)
output_lines.append("PPT内容提取: 呼吸系统总论")
output_lines.append("=" * 60)

all_content = []

for i, slide in enumerate(prs.slides, 1):
    output_lines.append(f"\n--- 第 {i} 页 ---")
    slide_content = {"page": i, "title": "", "points": []}
    
    for shape in slide.shapes:
        if hasattr(shape, "text") and shape.text.strip():
            text = shape.text.strip()
            output_lines.append(text)
            if not slide_content["title"]:
                slide_content["title"] = text
            else:
                slide_content["points"].append(text)
    
    all_content.append(slide_content)

output_lines.append("\n" + "=" * 60)
output_lines.append(f"PPT读取完成 - 共 {len(prs.slides)} 页")
output_lines.append("=" * 60)

# 保存到文件
with open(r"D:\openclaw\workspace\ppt_extract_output.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(output_lines))

print("PPT内容已提取并保存到 ppt_extract_output.txt")
print(f"总页数: {len(prs.slides)}")
