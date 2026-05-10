import requests


class Messages():
    def __init__(self):
        self.base_coze_url = "https://api.coze.cn/v1/conversation/message"
        self.comment_coze_url = "https://api.coze.cn/v1/conversations/{conversation_id}/messages/{message_id}/feedback"
        self.header = {
            "Authorization": "Bearer sat_Z3qUcpUm1S6bZgGrx6y5AZPOzXvjBUupQuSc9jew1LBeD8gwEuBfF52QebLB4a5P",
            "Content-Type": "application/json"
        }

    def create_message(self, conversation_id='7552806661178572863', bot_id="7552806661178572863", user_id="101", role="user", content_type="text", content=None,):
        url = f"{self.base_coze_url}/create?conversation_id={conversation_id}&"
        self.data = {
            "role": f"{role}",
            "content_type": f"{content_type}",
            "content": f"{content}",
            "meta_data": {
                "user_id": f"{user_id}",
                "agent_id": f"{bot_id}"
            },
        }

        response = requests.post(url=url, headers=self.header, json=self.data)
        return response.json()

    def search_message(self, conversation_id='7552806661178572863', message_id=""):
        url = f"{self.base_coze_url}/retrieve?conversation_id={conversation_id}&message_id={message_id}&"
        response = requests.get(url=url, headers=self.header)
        return response.json()

    def search_message_list(self, conversation_id="7552806661178572863", before_id='0', page_size=50, order_type="desc", after_id="0"):

        url = f"{self.base_coze_url}/list?conversation_id={conversation_id}&"
        self.message_list = {
            "order": order_type,
            "before_id": before_id,
            "after_id": after_id,
            "limit": page_size,
            "chat_id": ""
        }
        response = requests.get(url=url, headers=self.header)
        return response.json()

    def update_message(self, conversation_id='7552806661178572863', message_id="", bot_id="7552806661178572863", user_id="101", content=None, content_type="text"):
        self.new_data = {

            "content_type": f"{content_type}",
            "content": f"{content}",
            "meta_data": {
                "user_id": f"{user_id}",
                "agent_id": f"{bot_id}"
            },
        }

        url = f"{self.base_coze_url}/modify?conversation_id={conversation_id}&message_id={message_id}&"
        response = requests.post(
            url=url, headers=self.header, json=self.new_data)
        return response.json()

    def commit_message_comment(self, conversation_id='7552806661178572863', message_id="", feedback="like", reason="无原因", comment="无评价"):
        self.comment_data = {
            "feedback_type": feedback,
            "reason_types": [
                f"{reason}"
            ],
            "comment": f"{comment}"
        }
        url = f"https://api.coze.cn/v1/conversations/{conversation_id}/messages/{message_id}/feedback"
        response = requests.post(
            url=url, headers=self.header, json=self.comment_data)
        return response.json()

    def delete_message(self, conversation_id='7552806661178572863', message_id=None):

        url = f"{self.base_coze_url}/delete?conversation_id={conversation_id}&message_id={message_id}&"
        response = requests.post(url=url, headers=self.header)
        return response.json()

    def delete_message_comment(self, conversation_id='7552806661178572863', message_id=""):

        url = f"https://api.coze.cn/v1/conversations/{conversation_id}/messages/{message_id}/feedback"
        response = requests.delete(url=url, headers=self.header)
        return response.json()


message_operator = Messages()
if __name__ == '__main__':
    conversation_id = '7552847194626211891'
    response = message_operator.create_message(
        conversation_id=conversation_id, content="第一次测试")
    print(f"创建消息：{response["data"]}\n\n\n")
    message_id = response["data"]["id"]

    response_search = message_operator.search_message(
        conversation_id=conversation_id, message_id=message_id)
    print(f"查找消息：{response_search["data"]}\n\n\n")

    response_modify = message_operator.update_message(
        conversation_id=conversation_id, message_id=message_id, content="修改后的内容，成功")
    print(f"修改消息：{response_modify["message"]}\n\n\n")

    response_search_list = message_operator.search_message_list(
        conversation_id=conversation_id)
    print(f"查找消息列表：{response_search_list["data"]}\n\n\n")

    response_delete = message_operator.delete_message(
        conversation_id=conversation_id, message_id=message_id)
    print(f"删除消息：{response_delete["data"]}\n\n\n")

    response_comment = message_operator.commit_message_comment(
        conversation_id=conversation_id, message_id=message_id, feedback="like")
    print(f"评价消息：{response_comment}\n\n\n")

    response_comment_delete = message_operator.delete_message_comment(
        conversation_id=conversation_id, message_id=message_id)
    print(f"删除消息评价：{response_comment_delete}\n\n\n")
