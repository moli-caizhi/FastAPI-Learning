"""
    练习・请求体参数
        需求：设计接口新增图书，图书信息包含：书名、作者、出版社、售价
"""

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

# 定义图书请求体模型，继承BaseModel，自动校验JSON数据
class Book(BaseModel):
    title: str        # 书名
    author: str       # 作者
    publisher: str    # 出版社
    price: float      # 售价

# 新增图书接口，POST请求接收请求体JSON
@app.post("/books")
async def add_book(book: Book):
    # 直接返回模型对象，FastAPI自动转为JSON响应
    return book

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)



