#--------------------------------------------请求体校验-----------------------------------------
"""
    FileResponse 是 FastAPI 提供的专门用于高效返回文件内容（如图片、PDF、Excel、音视频等）的响应类。
    它能够智能处理文件路径、媒体类型推断、范围请求和缓存头部，是服务静态文件的推荐方式。
"""

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

class User(BaseModel):
    username: str = Field(default="张三", min_length=2, max_length=10, description="用户名,长度2-10")
    password: str = Field(min_length=6, max_length=20, description="密码,长度6-20")


@app.post("/login")
async def login(user: User):
    return user

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)





