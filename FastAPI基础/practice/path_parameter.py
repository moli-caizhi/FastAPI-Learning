"""
    练习・路径参数
        需求：以用户 id 为路径参数设计 URL，要求响应结果包含用户 id 和名称（普通用户 id）
"""

from fastapi import FastAPI

app = FastAPI()

@app.get("/users/{user_id}")
async def get_user(user_id: int):
    return {"user_id": user_id, "name": "ZhangSan"}

