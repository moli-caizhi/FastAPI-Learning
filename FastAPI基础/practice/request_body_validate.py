"""
    练习・请求体参数
        需求：设计接口新增图书，图书信息包含：书名、作者、出版社、售价
            具体要求如下：
                书名：不能为空；长度 2 ~ 20
                作者：长度 2 ~ 10
                出版社：默认值 “黑马出版社”
                售价：不能为空；价格大于 0 元
"""

from fastapi import FastAPI
from pydantic import BaseModel, Field


app = FastAPI()

class Book(BaseModel):
    title: str = Field(...,min_length=2, max_length=20)
    author: str = Field(...,min_length=2, max_length=10)
    publisher: str = Field(default="黑马出版社")
    price: float = Field(..., gt=0)

@app.post("/books")
async def add_book(book: Book):
    return book

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)

