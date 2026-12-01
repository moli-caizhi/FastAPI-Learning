"""
    练习・查询参数:
        需求：设计接口查询图书，要求携带两个查询参数：图书分类和价格
        参数具体要求：
            图书分类：默认值为 Python 开发，长度限制 5 ~ 255
            价格：限制大小范围 50 ~ 100
"""

from fastapi import FastAPI, Query

app = FastAPI()

@app.get("/books")
async def get_books(
        category: str = Query("Python开发", min_length=5, max_length=255),
        price: float = Query(..., ge=50, le=100)
):
    return {"category": category, "price": price}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)

