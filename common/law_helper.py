from typing import Type
import requests
import time
from loguru import logger
from bs4 import BeautifulSoup


class law_search_helper():
    def __init__(self) -> None:

        # 1. 配置请求基础信息（基于抓包结果）
        self.url = "https://flk.npc.gov.cn/law-search/highSearch/highSearch"  # 实际高级搜索请求URL
        self.admin_url = "https://xzfg.moj.gov.cn/SearchTitleFront"  # 行政法规URL
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36 Edg/141.0.0.0",
            "Cookie": "wzws_sessionid=gWRmNDZlMaBo8GI3gmZhYjg1ZoAxMDYuMzcuMTc5LjE3OQ==",  # 从抓包获取的会话标识
            "Content-Type": "application/json;charset=UTF-8",  # 明确为JSON格式
            "Origin": "https://flk.npc.gov.cn",  # 来源站点
            "Referer": "https://flk.npc.gov.cn/advanceSearch",  # 跳转前页面
            "Accept": "application/json, text/plain, */*",  # 接受的响应格式
            "Sec-Fetch-Mode": "cors",  # 跨域资源共享模式
            "Sec-Fetch-Site": "same-origin"  # 同域请求
        }
        self.base_search_params = {
            "fieldName": "",       # 搜索字段：法律标题,法律全文
            "values": [],        # 搜索值（数组形式，支持多值）
            "link": 0,             # 条件逻辑：0=并且（AND），1=或者（OR）
            "searchType": 2,       # 搜索类型：2=模糊匹配,1=精确匹配
            "index": 0             # 条件索引（用于排序多个条件）索引
        }

    def search_all(self, title=None, content=None, reference_title=None, anouncement_start_time=None, anouncement_end_time=None, useful=3, page_number=1):
        '''
        在由全国人大支持的国家法律法规数据库中搜索
        '''
        page_size = 10
        dataList = [
            # 条件1：法律标题包含""
            # {
            #     "fieldName": "title",         # 搜索字段：法律标题
            #     "values": [f"{title}"],           # 搜索值（数组形式，支持多值）
            #     "link": 0,                    # 条件逻辑：0=并且（AND），1=或者（OR）
            #     "searchType": 2,              # 搜索类型：2=模糊匹配,1=精确匹配
            #     "index": 0                    # 条件索引（用于排序多个条件）
            # },
            # 条件2：法律全文包含""
            # 条件3：相关资料标题包含""
            # 条件4：公布日期在2018-11-01至2025-11-02之间
            # 条件5：时效性为"有效"

        ]
        if title:
            new_params = self.params_construct("title", title)
            try:
                dataList.append(new_params)
            except TypeError as e:
                logger.info(f"搜索条件生成失败，值为空：{str(e)}")
        if content:
            new_params = self.params_construct("content", content)
            try:
                dataList.append(new_params)
            except TypeError as e:
                logger.info(f"搜索条件生成失败，值为空：{str(e)}")
        if reference_title:
            new_params = self.params_construct("xgzl.title", reference_title)
            try:
                dataList.append(new_params)
            except TypeError as e:
                logger.info(f"搜索条件生成失败，值为空：{str(e)}")
        if anouncement_start_time and anouncement_end_time:
            new_params = self.params_construct(
                "gbrq", [anouncement_start_time, anouncement_end_time])
            try:
                dataList.append(new_params)
            except TypeError as e:
                logger.info(f"搜索条件生成失败，值为空：{str(e)}")

        dataList.append({
            "fieldName": "sxx",           # 搜索字段：时效性
            "values": [3],                # 3=有效（对应网页复选框value）
            "link": 0,
            "searchType": 1               # 搜索类型：2=模糊匹配,1=精确匹配
        })

        # 2. 构造高级搜索参数（JSON格式，对应高级搜索条件）
        search_params = {
            "dataList": dataList,
            "orderByParam": {},               # 排序参数（空表示默认排序）
            "pageNum": page_number,                     # 当前页码
            "pageSize": 10                    # 每页条数
        }

        # 3. 发送请求并处理响应
        try:

            response = requests.post(
                url=self.url,
                headers=self.headers,
                json=search_params,  # 自动序列化JSON并设置Content-Type
                timeout=15
            )
            print(f"响应状态码: {response.status_code}")
            print(f"响应头: {response.headers}")
            # print(f"响应内容: {response.text}")
            response.raise_for_status()  # 若状态码非200则抛出异常

            # 4. 解析JSON响应
            result = response.json()
            total_number = result.get("total")
            print("总条数：", total_number)          # 匹配的法律总数
            name_id_dict = {}
            law_data = result.get("rows")
            for line in law_data:
                law_title = line.get('title').replace(
                    "<em class='highlight'>", "").replace("</em>", "")
                name_id_dict[law_title] = line.get('bbbs')
            if page_number*page_size < total_number:
                print("正在翻页...")
                new_dict, result = self.search_all(
                    title, content, reference_title, anouncement_start_time, anouncement_end_time, useful, page_number=page_number+1)
                name_id_dict.update(new_dict)
                # time.sleep(10)
            return name_id_dict, result
            # 避免频繁请求，设置间隔

        except requests.exceptions.RequestException as e:
            print(f"请求错误：{str(e)}")
            print(f"请求URL: {self.url}")
            print(f"请求头: {self.headers}")
            print(f"请求参数: {search_params}")
        except KeyError as e:
            print(f"响应解析错误（字段不存在）：{str(e)}")

    def search_admin(self, title, page_number=1):
        '''
        在国家行政法规库中搜寻
        '''
        # 用 params 管理查询参数
        params = {
            "SiteID": "122",
            "Query": f"{title}",  # 中文会被自动编码为 %E5%8A%B3%E5%8A%A8
            "Type": "1",
            "QueryAll": f"{title}ZVING1",
            "PageIndex": page_number
        }

        response = requests.get(self.admin_url, params=params)

        html_data = response.text

        soup = BeautifulSoup(html_data, 'lxml')
        law_title = soup.find_all('div', class_='title')

        number = soup.find_all('div', class_='list-header')

        total_number = int(number[0].find("span").text)
        Law_id_table = {}
        html_dict = {}
        html_dict[f"{title}_{page_number}"] = html_data
        for i in law_title:

            link = i.find('a')['href']
            law_id_preix = link.find("LawID")
            law_id_preix_end = link.find("&")
            law_id = link[law_id_preix:law_id_preix_end]
            Law_id_table[i.text] = law_id

        if page_number*10 < total_number:
            print("正在翻页...")
            new_dict, result = self.search_admin(
                title, page_number=page_number+1)
            Law_id_table.update(new_dict)
            html_dict.update(result)

        return Law_id_table, html_dict

    def params_construct(self, name, value, link=None, search_type=None, index=None):
        try:
            if value:
                base_params = self.base_search_params.copy()  # 创建副本避免修改原始配置
                base_params["fieldName"] = f"{name}"
                value_list = []
                if isinstance(value, list):
                    value_list.extend(value)
                else:
                    value_list.append(value)
                base_params["values"] = value_list
                if link is not None:
                    base_params["link"] = link
                if search_type is not None:
                    base_params["searchType"] = search_type
                if index is not None:
                    base_params["index"] = index

                return base_params
        except Exception as e:
            logger.info(f"参数构造错误：{str(e)}")
        # 当value为假值时，显式返回空字典而不是None
            return None


law_search = law_search_helper()
if __name__ == "__main__":

    # dict, full_result = law_search.search("龙岩")
    # print(dict)
    dict, full_result = law_search.search_all("龙岩")
    print(dict)
    print(len(full_result))
