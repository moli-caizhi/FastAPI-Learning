#--------------------------------------响应类型--JSON格式(默认)--------------------------------------
"""
    默认情况下，FastAPI 会自动将路径操作函数返回的 Python 对象（字典、列表、Pydantic 模型等），
    经由 jsonable_encoder 转换为 JSON 兼容格式，并包装为 JSONResponse 返回。
    这省去了手动序列化的步骤，让开发者能更专注于业务逻辑。

    如果需要返回非 JSON 数据（如 HTML、文件流），FastAPI 提供了丰富的响应类型来返回不同数据。
"""
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
async def root():
    # 1. 你代码里写的 {"message": "Hello FastAPI"} --> Python 字典
    # 2. FastAPI 收到这个字典, 自动序列化, 变成 JSON 字符串,
    # 3. 前端 / 接口文档里, 把这种 {key:value} 格式叫做 JSON 对象
    return {"message": "Hello World"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
