"""
    练习・路由
        需求：访问路径 /user/hello，响应结果是 {"msg": "我正在学习 FastAPI ......"}
"""

from fastapi import FastAPI

app = FastAPI()

@app.get("/user/hello")
async def user_hello():
    return {"message": "我正在学习FastAPI..."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
