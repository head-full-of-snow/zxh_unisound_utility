from calendar import c
import requests
import json


class conversation():
    def __init__(self):
        self.base_coze_url = "https://api.coze.cn/v1/conversation"
        self.header = {
            "Authorization": "Bearer sat_Z3qUcpUm1S6bZgGrx6y5AZPOzXvjBUupQuSc9jew1LBeD8gwEuBfF52QebLB4a5P",
            "Content-Type": "application/json"
        }

    def create_conversation(self, bot_id='7552806661178572863', topic='会话主题', role="user", message_type="question", content_type="text", content=None, user_id="101"):
        url = f"{self.base_coze_url}/create"
        self.data = {
            "bot_id": f"{bot_id}",
            "name": f"{topic}",
            "meta_data": {
                "user_id": f"{user_id}",
                "agent_id": f"{bot_id}"
            },
            "messages": [
                {
                    "role": f"{role}",
                    "type": f"{message_type}",

                    # question：用户输入内容。
                    # answer：Bot 返回给用户的消息内容，支持增量返回。如果工作流绑定了消息节点，可能会存在多 answer 场景，此时可以用流式返回的结束标志来判断所有 answer 完成。
                    # function_call：Bot 对话过程中调用函数（function call）的中间结果。
                    # tool_response：调用工具 （function call）后返回的结果。
                    # follow_up：如果在 Bot 上配置打开了用户问题建议开关，则会返回推荐问题相关的回复内容。不支持在请求中作为入参。
                    # verbose：多 answer 场景下，服务端会返回一个 verbose 包，对应的 content 为 JSON 格式，content.msg_type = generate_answer_finish 代表全部 answer 回复完成。不支持在请求中作为入参。

                    "content_type": f"{content_type}",
                    "content": f"{content}",
                    "meta_data": {
                        "user_id": f"{user_id}",
                        "agent_id": f"{bot_id}"
                    },

                }
            ],
            "connector_id": "1024"  # API：（默认）1024  ChatSDK：999
        }

        response = requests.post(url=url, headers=self.header, json=self.data)
        return response.json()

    def search_conversation(self, conversation_id='7552806661178572863'):
        url = f"{self.base_coze_url}/retrieve?conversation_id={conversation_id}&"
        response = requests.get(url=url, headers=self.header)
        return response.json()

    def search_agent_conversation_list(self, bot_id='7552806661178572863', page_size=50, page_num="1", order_type="desc", connector_id="1024"):

        url = f"{self.base_coze_url}s?bot_id={bot_id}&page_num={page_num}&page_size={page_size}&sort_order={order_type}&connector_id={connector_id}&"
        response = requests.get(url=url, headers=self.header)
        return response.json()

    def update_conversation_topic(self, conversation_id='7552806661178572863', new_name="新主题"):
        self.new_name = {"name": new_name}

        url = f"{self.base_coze_url}s/{conversation_id}"
        response = requests.put(
            url=url, headers=self.header, json=self.new_name)
        return response.json()

    def clear_conversation_section(self, conversation_id='7552806661178572863'):

        url = f"{self.base_coze_url}s/{conversation_id}/clear"
        response = requests.post(url=url, headers=self.header)
        return response.json()

    def delete_conversation(self, conversation_id='7552806661178572863'):

        url = f"{self.base_coze_url}s/{conversation_id}"
        response = requests.delete(url=url, headers=self.header)
        return response.json()


conversation_creater = conversation()
if __name__ == "__main__":
    response = conversation_creater.create_conversation(
        bot_id='7552806661178572863', content='hello world', topic='会话主题', role="user", message_type="question")
    created_id = response["data"]["id"]
    response_single = conversation_creater.search_conversation(
        conversation_id=created_id)
    response_update = conversation_creater.update_conversation_topic(
        conversation_id=created_id, new_name="test_new_topic")
    response_check = conversation_creater.search_agent_conversation_list(
        bot_id=response["data"]["meta_data"]["agent_id"])

    conversation_list = response_check["data"]["conversations"]
    response_section = conversation_creater.clear_conversation_section(
        conversation_id=created_id)

    response_delete = conversation_creater.delete_conversation(
        conversation_id=created_id)

    print(f"创建会话:{response["data"]}\n\n\n")
    print(f"查询会话:{response_single}\n\n\n")
    print(f"更新会话主题：{response_update}\n\n\n")
    print(f"查询智能体会话:{response_check}\n\n\n")
    print(f"清理会话上下文：{response_section}\n\n\n")
    print(f"删除会话：{response_delete}\n\n\n")
    # print(response.text)
