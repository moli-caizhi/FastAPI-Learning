#--------------------------------------响应类型--文件格式--------------------------------------
from fastapi import FastAPI
from fastapi.responses import FileResponse

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

# 响应文件格式 --> 返回响应对象
@app.get("/file")
async def get_file():
    return FileResponse(path="file/moli.png")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
