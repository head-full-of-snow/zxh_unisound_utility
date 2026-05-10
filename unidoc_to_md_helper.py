import os
import re
import pdfplumber
import camelot
import pandas as pd
from docx import Document
from docx.shared import Inches
from typing import Tuple, List, Dict, Optional
from requests.exceptions import RequestException
import json
from io import BytesIO
# --coding:utf-8--

import uuid
import time
import requests

# ------------------------------------------------------
# 作者: 张发,曾星航
# 文件：api_test_demo.py
# 创建: 2025/10/24  下午6:42
# 功能：调用UniDoc API 实现文件转换
# 版本：1.0.0
# 说明：
# 版权所有：云知声智能科技股份有限公司
# ------------------------------------------------------


class PDFToWordConverter:
    def __init__(self):
        """初始化PDF转Word转换器

        Args:
            pdf_path: PDF文件的路径
        """
        # self.pdf_path = pdf_path
        # self.filename = os.path.splitext(os.path.basename(pdf_path))[0]
        self.content = []  # 存储提取的内容，包括文本和表格
        self.document = Document()

    def convert(self, pdf_path=None,) -> str:
        """执行完整的转换流程

        Args:
            output_path: 输出文件路径

        Returns:
            保存的文件路径
        """

        file_volumn = self.get_file_size(pdf_path, unit='MB')[0]
        print(f"文件大小：{file_volumn}mb")
        if float(file_volumn) > 0.5:
            print(pdf_path)
            md_content = self.async_convert_file(
                file_path=pdf_path)
            print(f"异步函数转化字数{len(md_content)}")

        else:
            md_content = self.sync_convert_file(
                file_path=pdf_path)
            print(f"同步函数转化字数{len(md_content)}")

        return md_content

    def sync_convert_file(self, file_path=None, file_content=None, target_type="md", func="unisound"):
        """
        sync_convert_file 是一个同步函数，用于将文件转换为 target_type 格式，返回转换后的内容。
        :param file_path: 需要转换的文件路径
        :param target_type: 转换后的目标格式，默认是 "md"
        :param func: 转换使用的方式，默认是 "unisound"
        :return: 转换后的内容
        """
        upload_url = "http://unidoc.uat.hivoice.cn/syncUploadFile"
        export_url = "http://unidoc.uat.hivoice.cn/exportFile"

        # 上传文件
        body = {"uid": uuid.uuid4().hex, "func": func}
        if file_path:
            with open(file_path, 'rb') as file:
                files = {'file': file}
                response = requests.post(upload_url, data=body, files=files)
        else:
            files = {'file': file_content}
            response = requests.post(upload_url, data=body, files=files)

        try:
            res = response.json()
            file_id = res.get("result").get("fileId")

            # 获取转换后的文件URL 并读取内容
            params = {"fileId": file_id, "targetType": target_type}
            response = requests.get(url=export_url, params=params)
            try:

                if response.status_code == 200 and response.text.strip():

                    export_res = response.json()
                    file_url = export_res.get("result")
                    md_content = requests.get(file_url).content.decode('utf-8')
                    return md_content
            except (RequestException, json.JSONDecodeError) as e:

                print(f"PDF转化请求或解析失败：{e}")
                return "解析失败"
        except (RequestException, json.JSONDecodeError) as e:

            print(f"PDF上传请求或解析失败：{e}")
            return "解析失败"

    def async_convert_file(self, file_path, target_type="md", func="unisound"):
        """
        async_convert_file 是一个异步函数，用于将文件转换为 target_type 格式，返回转换后的内容。
        :param file_path: 需要转换的文件路径
        :param target_type: 转换后的目标格式，默认是 "md"
        :param func: 转换使用的方式，默认是 "unisound"
        :return: 转换后的内容
        """
        upload_url = "http://unidoc.uat.hivoice.cn/asyncUploadFile"
        export_url = "http://unidoc.uat.hivoice.cn/exportFile"
        status_url = f"http://unidoc.uat.hivoice.cn/getFileStatus"
        try:
            # 上传文件
            body = {"uid": uuid.uuid4().hex, "func": func}
            with open(file_path, 'rb') as file:
                files = {'file': file}
                response = requests.post(upload_url, data=body, files=files)
            res = response.json()
            file_id = res.get("result")

            task_status = None
            # 轮询任务状态，直到任务完成或失败
            while task_status not in ["SUCCESS", "FAILED"]:
                params = {"fileId": file_id}
                response = requests.get(url=status_url, params=params)
                status_res = response.json()
                task_status = status_res.get("result", {}).get("status")
                time.sleep(1)

            # 任务完成，获取转换后的文件URL 并读取内容
            params = {"fileId": file_id, "targetType": target_type}
            response = requests.get(url=export_url, params=params)
            export_res = response.json()
            file_url = export_res.get("result")
            md_content = requests.get(file_url).content.decode('utf-8')
            return md_content
        except (RequestException, json.JSONDecodeError) as e:
            print(f"PDF异步转化失败:{e}")
            return "解析错误"

    def get_file_size(self, file_path, unit='auto'):
        """
        获取单个文件的大小

        :param file_path: 文件路径
        :param unit: 单位，可选值：'B'（字节）、'KB'、'MB'、'GB'、'auto'（自动转换）
        :return: 包含大小数值和单位的元组 (size, unit)
        """
        try:
            if not os.path.isfile(file_path):
                raise FileNotFoundError(f"文件不存在: {file_path}")

            # 获取字节数
            size_bytes = os.path.getsize(file_path)

            # 单位转换
            units = ['B', 'KB', 'MB', 'GB', 'TB']
            unit_index = 0

            if unit == 'auto':
                # 自动转换到最合适的单位
                while size_bytes >= 1024 and unit_index < len(units) - 1:
                    size_bytes /= 1024
                    unit_index += 1
                return (round(size_bytes, 2), units[unit_index])
            else:
                # 手动指定单位
                if unit not in units:
                    raise ValueError(f"不支持的单位: {unit}，可选单位：{units}")

                unit_index = units.index(unit)
                converted_size = size_bytes / (1024 ** unit_index)
                return (round(converted_size, 2), unit)
        except Exception as e:
            print(f"获取文件大小失败: {e}")
            return (0, unit)


converter = PDFToWordConverter()
if __name__ == "__main__":

    pdf_folder = r"law_uploads/龙岩市奇和洞遗址保护条例.docx"
   # 检查文件是否存在
    if not os.path.exists(pdf_folder):
        print(f"错误: 文件 '{pdf_folder}' 不存在")

    # 创建转换器实例并执行转换
    with open(pdf_folder, 'rb')as f:
        content = f.read()
    file_content = BytesIO(content)
    file_content.seek(0)
    print("开始转换PDF到Word文档...")
    result = converter.convert(file_content=file_content)

    if pdf_folder:
        print(f"转换完成!")
        print(result)
