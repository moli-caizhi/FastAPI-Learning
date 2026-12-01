#-----------------------------------------------路由--------------------------------------------
"""
    路由就是 URL 地址和处理函数之间的映射关系，
    它决定了当用户访问某个特定网址时，服务器应该执行哪段代码来返回结果
    FastAPI的路由定义基于Python的装饰器模式
"""

from fastapi import FastAPI

# 创建 FastAPI 实例
app = FastAPI()

# 定义路由
"""
    @: 装饰器的语法符号
    @app.get("/"): 装饰器，定义路由
    app: FastAPI 实例
    get: 请求方法
    "/": 请求路径
"""
@app.get("/")
async def root():
    # 响应结果
    return {"message": "Hello World"}

@app.get("/hello")
async def get_hello():
    return {"message": "Hello FastAPI"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)





