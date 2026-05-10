import os
import docx
import re
from loguru import logger


def word_to_md(word_file_name=None, doc_content=None):
    """
    将Word文档转换为Markdown格式

    Args:
        word_file_name: Word文件路径

    Returns:
        dict: 包含转换后的Markdown内容的字典
    """
    try:
        # 检查文件是否存在
        word_file = word_file_name
        if word_file_name == None:
            word_file_name = "\0invalid.docx"
        if not os.path.exists(word_file_name):
            logger.info(f"文件不存在: {word_file_name}")
            if doc_content:
                logger.info("使用类文件对象")
                # 这里可以添加处理doc_content的逻辑
                word_file = doc_content
            else:
                logger.info("未提供有效的Word文件")
                return {"content": "未提供有效的Word文件"}
        # 检查文件扩展名
        _, ext = os.path.splitext(word_file_name)
        if ext.lower() not in ['.docx']:
            logger.info(f"不支持的文件类型: {ext}")
            if doc_content:
                logger.info("使用类文件对象")
                # 这里可以添加处理doc_content的逻辑
                word_file = doc_content
            else:
                logger.info("未提供有效的Word文件")
                return {"content": "未提供有效的Word文件"}

        # 读取Word文档
        doc = docx.Document(word_file)

        # 转换为Markdown
        md_content = []

        for para in doc.paragraphs:
            # 跳过空段落
            if not para.text.strip():
                continue

            # 处理标题
            if para.style.name.startswith('Heading'):
                level = int(para.style.name.split(' ')[1])
                md_content.append(f"{'#' * level} {para.text}")
            else:
                # 处理普通段落
                text = para.text

                # 处理加粗
                for run in para.runs:
                    if run.bold:
                        pattern = re.escape(run.text)
                        text = re.sub(pattern, f"**{run.text}**", text)

                # 处理斜体
                for run in para.runs:
                    if run.italic:
                        pattern = re.escape(run.text)
                        text = re.sub(pattern, f"*{run.text}*", text)

                md_content.append(text)

            # 添加空行
            md_content.append("")

        # 处理表格
        for table in doc.tables:
            # 表头
            header_row = []
            for cell in table.rows[0].cells:
                header_row.append(cell.text.strip())

            md_content.append("| " + " | ".join(header_row) + " |")
            md_content.append(
                "| " + " | ".join(["---"] * len(header_row)) + " |")

            # 表格内容
            for row in table.rows[1:]:
                row_content = []
                for cell in row.cells:
                    row_content.append(cell.text.strip())
                md_content.append("| " + " | ".join(row_content) + " |")

            # 表格后添加空行
            md_content.append("")

        # 合并所有内容
        markdown_text = "\n".join(md_content)

        return {"content": markdown_text}

    except Exception as e:
        logger.error(f"Word转Markdown失败: {str(e)}")
        return {"content": "传入的文件对象不是docx格式"}


if __name__ == "__main__":
    # result = word_to_md(word_file_name=r"law_uploads/龙岩市客家文化保护条例.docx")
    result = word_to_md(word_file_name=r"law_uploads/龙岩市奇和洞遗址保护条例.docx")
    print(result['content'])
