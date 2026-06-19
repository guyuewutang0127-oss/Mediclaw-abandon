from pypdf import PdfReader
import os
import sys

def pdf_to_markdown(pdf_path, md_path):
    try:
        reader = PdfReader(pdf_path)
        total_pages = len(reader.pages)
        
        # 获取标题
        title = "内科学（第10版）"
        if reader.metadata and reader.metadata.title:
            title = reader.metadata.title
        
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(f'# {title}\n\n')
            f.write(f'> 来源: {os.path.basename(pdf_path)}\n')
            f.write(f'> 页数: {total_pages}页\n\n')
            f.write('---\n\n')
            
            for i, page in enumerate(reader.pages, 1):
                text = page.extract_text()
                if text and text.strip():
                    f.write(f'## 第{i}页\n\n')
                    f.write(text)
                    f.write('\n\n---\n\n')
        
        print(f'[OK] 转换完成: {os.path.basename(md_path)}')
        return True
    except Exception as e:
        print(f'[ERR] 转换失败 {os.path.basename(pdf_path)}: {e}')
        return False

if __name__ == '__main__':
    from pathlib import Path
    _root = Path(__file__).resolve().parent.parent
    _parent = _root.parent
    default_dir = _parent / '医学书' / '内科学（第10版）' / '拆分文件'
    source_dir = os.getenv('MAIN_SPLIT_DIR', str(default_dir))
    
    if not os.path.isdir(source_dir):
        print(f'[ERR] 目录不存在: {source_dir}')
        print('请设置环境变量 MAIN_SPLIT_DIR 或在本机放置教材拆分文件')
        sys.exit(1)
    
    # 获取所有PDF文件
    pdf_files = [f for f in os.listdir(source_dir) if f.endswith('.pdf')]
    pdf_files.sort()
    
    print(f'找到 {len(pdf_files)} 个PDF文件，开始转换...\n')
    
    success_count = 0
    for pdf_file in pdf_files:
        pdf_path = os.path.join(source_dir, pdf_file)
        md_path = os.path.splitext(pdf_path)[0] + '.md'
        
        print(f'正在转换: {pdf_file}')
        if pdf_to_markdown(pdf_path, md_path):
            success_count += 1
    
    print(f'\n转换完成！成功: {success_count}/{len(pdf_files)}')
