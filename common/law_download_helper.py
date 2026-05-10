import requests
from bs4 import BeautifulSoup
import os
from common.word_helper import word_to_md
# from word_helper import word_to_md
from io import BytesIO
from loguru import logger


class law_detail_helper():
    def __init__(self) -> None:

        # 1. 配置请求基础信息（基于抓包结果）
        self.all_url = "https://flk.npc.gov.cn/law-search/download/pc"  # 人大全部法律详情请求URL
        self.admin_url = "https://xzfg.moj.gov.cn/front/law/detail?"  # 司法部国家行政法规库详情

    def load_all_law(self, id, title=None):
        params = {
            "format": "docx",
            "bbbs": id
        }
        response = requests.get(self.all_url, params=params)
        url = response.json()['data']['url']
        content = requests.get(url)
        upload_folder = "law_uploads"
        try:
            os.makedirs(upload_folder, exist_ok=True)
            path = os.path.join(upload_folder, title+".docx")
            with open(path, "wb") as f:
                f.write(content.content)
            logger.info(f"文件成功保存")
            result = word_to_md(word_file_name=path)['content']
        except Exception as e:
            logger.info(f"保存文件或读取文件失败: {e}")
            docx_file = BytesIO(content.content)
            result = word_to_md(doc_content=docx_file)['content']

        return result

    def load_admin_law(self, id,):
        law = ''
        url = self.admin_url

        params = {
            "LawID": id
        }
        response = requests.get(url=url, params=params)
        soup = BeautifulSoup(response.text, 'lxml')
        content = soup.find_all('p')
        for i in content:
            law += i.text
        # print(response.text)
        return law


law_detail = law_detail_helper()
if __name__ == '__main__':

    result = law_detail.load_all_law(
        id="ff80818188c8b06b0188dd9d993e4e70", title="龙岩市")
    print(result)
