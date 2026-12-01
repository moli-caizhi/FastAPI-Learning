"""
    练习・路径参数 - 类型注解
        需求：定义两个接口，携带路径参数，并使用 Path 来实现类型注解
            具体如下：
                接口 1：以新闻分类 id 为参数设计 URL，id 范围为 1 ~ 100
                接口 2：以新闻分类名称为参数设计 URL，分类名称长度为 2 ~ 10
"""
"""
    运行时出现的问题: 
        两个路由地址都是 /news/{xxx}, 因为 {xxx} 是占位符, FastAPI 分不清谁是谁,
        两个路径长得一模一样, 访问的时候永远只会匹配上面第一个, 第二个接口永远访问不到
    
    文档里两个接口都显示出来, 是因为 FastAPI 解析代码的时候, 能读到你写了两个路由定义
    但是 运行 的时候，这两个路径冲突！访问时永远只会匹配第一个 /news/{news_id}, 第二个永远走不到
"""
from fastapi import FastAPI, Path

app = FastAPI()

# 接口 1：以新闻分类 id 为参数设计 URL，id 范围为 1 ~ 100
# ge 表示大于等于
# le 表示小于等于
# @app.get("/news/{news_id}")
@app.get("/news/id/{news_id}")
async def get_news(news_id: int = Path(..., ge=1, le=100)):
    return {"news_id": news_id}

# 接口 2：以 新闻分类名称 为参数设计 URL，分类名称长度为 2 ~ 10
# @app.get("/news/{news_name}")
@app.get("/news/name/{news_name}")
async def get_news_name(news_name: str = Path(..., min_length=2, max_length=10)):
    return {"news_name": news_name}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
