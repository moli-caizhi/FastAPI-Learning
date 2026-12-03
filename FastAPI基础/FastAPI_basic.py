#--------------------------------------------FastAPI基础-----------------------------------------
"""
    安装: JSON View 浏览器扩展, json 数据会变彩色
"""
"""
    FastAPI 是一款高性能、简洁易用的 Python Web 框架，依靠类型注解自动完成数据校验、生成接口文档，同步和异步写法都支持
        1. 性能高：基于 Starlette，属于 ASGI 异步框架，速度快，可支持异步写法。
        2. 自动接口文档：自带 /docs（Swagger）和 /redoc，写完代码直接看、调试接口。
        3. 自动数据校验：依托 Pydantic，类型不对、数值超出范围会自动返回错误信息，不用自己写校验代码。
        4. 类型提示友好：依靠 Python 类型注解，编辑器可以自动补全、提示。
        5. 上手简单：语法简洁，学习成本低，代码可读性好。
        6. 标准兼容：符合 OpenAPI、JSON Schema 规范，方便对接前端、测试工具。
        7. 自动转换：请求体 JSON 自动转成 Python 对象，返回对象自动序列化 JSON。
        8. 异步同步都支持：同一个接口，同步函数、async 异步函数都能写。
"""
"""
    规范: 用 Restful 框架
    Restful 框架：基于 HTTP 协议的接口，使用 GET、POST、PUT、DELETE 等方法进行数据交互
    GET: 查询数据
    POST: 新增数据
    PUT: 修改数据
    DELETE: 删除数据
"""
"""
    pip install "fastapi[standard]"
    一条命令把 fastapi 本体 + 服务器 + 常用附带包全装好：
        fastapi
        uvicorn [standard]（服务器）
        python-multipart（表单、文件上传）
        jinja2（HTML 模板）
        email-validator（邮箱校验）
        httpx（测试）
        fastapi-cli（多一个 `fastapi dev` 启动命令）
"""
from fastapi import FastAPI

# 创建 FastAPI 实例
app = FastAPI()

# FastAPI 的路由定义基于 Python 的装饰器模式
@app.get("/")
# async: 异步函数(IO等待时可以接别的请求)
async def read_root():
    return {"message": "Hello World"}

@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}

if __name__ == "__main__":
    import uvicorn
    """
        运行FastAPI服务 --> 第一和第二个命令需要在终端中运行: --> 不推荐
            fastapi dev "xxxx.py"
            uvicorn "xxxx:app" --reload  
                --reload 代码修改后会自动重启服务器, 在浏览器直接刷新就会看到修改后的效果
            
        推荐: import uvicorn
    """
    uvicorn.run(app, host="127.0.0.1", port=8000)
