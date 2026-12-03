#--------------------------------------中间件-----------------------------------------

from fastapi import FastAPI

app = FastAPI()

"""
    中间件的作用: 为每个请求添加统一的处理逻辑（记录日志、身份认证、跨域、设置响应头、性能监控等）
    中间件控制所有请求, 每个请求都会自动执行中间件里面封装的代码
    多个中间件的执行顺序(自下而上, 先执行的在下面)
        中间件2 start
        中间件1 start
        中间件1 end
        中间件2 end
"""
"""
    request：请求对象，保存本次客户端发来的所有请求信息
    call_next：放行函数，用来把请求交给下一层（下一个中间件 / 接口）
"""
@app.middleware("http")
async def middleware1(request, call_next):
    print("中间件1 start")
    # await call_next(request)：把请求放行，等待内层逻辑全部执行完成，拿到响
    response = await call_next(request)
    print("中间件1 end")
    # 返回响应给上一层（外层中间件，最后发给浏览器）
    return response

@app.middleware("http")
async def middleware2(request, call_next):
    print("中间件2 start")
    response = await call_next(request)
    print("中间件2 end")
    return response

@app.get("/")
async def root():
    return {"message": "Hello World"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
