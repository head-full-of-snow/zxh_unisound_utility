import fastapi
from common.law_download_helper import law_detail
from common.law_helper import law_search
import uvicorn
import asyncio
from fastapi.middleware.cors import CORSMiddleware
import requests
import time
import threading

# ------------------------------------------------------
# 作者: 曾星航
# 更新：2025/10/21
# 功能：法律查询后端服务入口
# ------------------------------------------------------
app = fastapi.FastAPI(
    title="law service API",
    description="API for law searching",
    version="1.0.0",
    contact={
        "name": "曾星航",
        "email": "zxh19859769907@163.com",
    },
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境中应该限制为特定域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/laws/all/detail")
async def search_all(
    title: str
):
    '''
    搜索全国人大法律库(包含所有法律)
    '''
    law_dict, full_result = law_search.search_all(title)
    # print(law_dict)
    for name in law_dict.keys():

        id = law_dict[name]
        id = id
        title = name
        law_dict[name] = law_detail.load_all_law(id, title)

    return law_dict


@app.get("/laws/admin/detail")
async def search_admin(
    title: str
):
    '''
    搜索司法部行政法
    '''
    law_dict, full_result = law_search.search_admin(title)
    # print(law_dict)
    for name in law_dict.keys():
        id = law_dict[name]
        id = id[6:]
        law_dict[name] = law_detail.load_admin_law(id)

    return law_dict


def test_api():
    # 等待服务器启动

    url = "http://localhost:17890/laws/admin/detail"
    url = "http://localhost:17890/laws/all/detail"
    params = {"title": "劳动保障"}
    try:
        response = requests.get(url, params=params)
        print("API Response:", response.json())
        return response.json()
    except Exception as e:
        print("Error calling API:", str(e))
        return None


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=17890)
    # 在新线程中启动服务器
    # server_thread = threading.Thread(
    #     target=lambda: uvicorn.run(app, host="0.0.0.0", port=17890))
    # server_thread.daemon = True
    # server_thread.start()

    # # 测试API
    # test_api()

    # # 保持服务器运行
    # try:
    #     while True:
    #         time.sleep(1)
    # except KeyboardInterrupt:
    #     print("服务器已停止")
