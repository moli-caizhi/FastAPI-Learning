#-------------------------------------------查询参数----------------------------------------------

from fastapi import FastAPI, Query

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

"""
    声明的参数不是路径参数时，路径操作函数会把该参数自动解释为查询参数, 即
    不写 Path / Query, 但是写了类型注解的参数, FastAPI 会自动识别:
    和路由 {xxx} 同名 --> 路径参数
    剩下的 --> 查询参数
    位置：URL ? 之后k1=v1&k2=v2
    作用：对资源集合进行过滤、排序、分页等操作
    方法：GET
    ...: 填数字就是默认值
"""
@app.get("/news")
async def get_news(
        skip: int = Query(0, description="跳过的记录数", lt=100),
        limit: int = Query(10, description="返回的记录数")
):
    return {"skip": skip, "limit": limit}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
