# --coding:utf-8--


# ------------------------------------------------------
# 作者: 曾星航
# 日期: 2026-05-10
# 功能：
# ------------------------------------------------------
import os
import sys
os.environ['HF_ENDPOINT'] = "https://hf-mirror.com"
from huggingface_hub import snapshot_download


def down(repo_id):
    repo_id = repo_id
    file_name = repo_id.replace('/', '_')
    snapshot_download(repo_id=repo_id,
                      repo_type="dataset",
                      cache_dir=f"./{file_name}_che",
                      local_dir=f"./data/{file_name}/",
                      token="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",
                      etag_timeout=100,
                      resume_download=True,
                      max_workers=10
                      )


if __name__ == "__main__":
    args = sys.argv
    if len(args) < 2:
        args_list = ['ServiceNow/BigDocs-Bench']
    else:
        args_list = args[1:]
    for repo_id in args_list:
        down(repo_id)
