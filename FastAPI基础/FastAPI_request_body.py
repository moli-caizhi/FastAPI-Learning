#-----------------------------------------------请求体--------------------------------------------
"""
    在 HTTP 协议中，一个完整的请求由三部分组成：
        请求行：包含方法、URL、协议版本
        请求头：元数据信息（Content-Type、Authorization 等）
        请求体：实际要发送的数据内容
"""
"""
    请求体: 
        位置：HTTP 请求的消息体(body)中
        作用：创建、更新资源, 携带大量数据, 如：JSON
        方法：POST、PUT 等
"""

# 导入FastAPI框架
from fastapi import FastAPI
# 从pydantic导入BaseModel，用来定义请求体数据模型，提供数据校验、序列化能力
from pydantic import BaseModel

# 创建FastAPI应用实例
app = FastAPI()

# 根路径接口
@app.get("/")
async def root():
    return {"message": "Hello World"}

# 定义请求体模型，继承BaseModel
# BaseModel来自pydantic，用来规范接收的JSON参数，自动校验、支持序列化转字典
class User(BaseModel):
    username: str   # 用户名，字符串类型
    password: str   # 密码，字符串类型

"""
    出现的问题:
        1. 浏览器默认是 GET 请求, 不能直接发 POST 请求
            浏览器地址栏直接输网址回车, 默认一定是 GET, 不能直接发 POST, 否则会得到 405
        2. 把 post 请求写成 get
            代码可以正常启动, 不会启动报错
            但是: user: User 依然告诉 FastAPI: 这个参数要从请求体 body 读取 JSON
            直接浏览器访问 /login、或者在 /docs 尝试调用: 一般 GET 请求不带请求体, 校验失败,
            返回 422 Unprocessable Entity, 提示缺少 username、password
            
"""
# 登录接口，POST请求，接收请求体JSON
@app.post("/login")
async def login(user: User):
    # user 是Pydantic模型对象
    # 直接返回对象，FastAPI会自动把它转成JSON格式返回给前端
    return user

# 程序入口，直接运行此文件时启动uvicorn服务
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
