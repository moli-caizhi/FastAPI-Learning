#--------------------------------------自定义响应数据格式-----------------------------------------

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

# 定义新闻模型
"""
    模型写的是什么类型, 就要求传什么类型, 对不上就 422 --> 类型注解 str 就是要传 str 类型的数据
    
"""
class News(BaseModel):
    id: int
    title: str
    content: str

@app.get("/")
async def root():
    return {"message": "Hello World"}

# 自定义响应数据格式
# 定义新闻接口 --> 响应数据格式: id, title, content
"""
    我的疑惑:
        1. 为什么是 id: int, 而不是 id:News
            id: int 是路径参数, 从URL中获取；
            如果写 id:News, FastAPI会识别成请求体参数, GET请求不支持请求体, 会报错
        2. response_model=News 这个的作用?
            指定这个接口的返回数据, 必须符合 News 这个模型结构, 缺少必填字段、类型错误时会报错;
            多余字段自动过滤, 自动做类型校验、转 json, 同时自动生成接口文档
"""

@app.get("/news/{id}", response_model=News)
async def get_news(id: int):
    return  {
        "id": id,
        "title": "新闻标题",
        "content": "新闻内容"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
