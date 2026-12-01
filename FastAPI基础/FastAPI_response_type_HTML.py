#--------------------------------------响应类型--HTML格式--------------------------------------
# 响应格式:
# 1. 在装饰器指定响应类
# 2. 返回响应对象

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

# 响应 HTML 格式 --> 在装饰器指定响应类
@app.get("/html", response_class=HTMLResponse)
async def read_html():
    return "<h1>这是一级标题</h1>"

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
