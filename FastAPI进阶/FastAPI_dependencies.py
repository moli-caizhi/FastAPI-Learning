#--------------------------------------依赖注入-----------------------------------------
from fastapi import FastAPI, Depends,Query

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

# 依赖函数
# 把多个接口都要用的查询参数 skip、limit 抽成公共函数
async def common_parameters(
        skip: int = Query(0, ge=0),
        limit: int = Query(10, ge=10),
):
    return {"skip": skip, "limit": limit}

# Depends(common_parameters)：告诉FastAPI，先执行common_parameters，拿到返回结果赋值给 commons
@app.get("/news/news_list")
async def get_news_list(commons = Depends(common_parameters)):
    # commons 就是 {"skip": skip, "limit": limit}，直接返回
    return commons

@app.get("/user/user_list")
async def get_user_list():
    return {"message": "hello"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
