#-----------------------------------------异常处理-----------------------------------------
from fastapi import FastAPI, HTTPException

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/news/{id}")
async def get_news(id: int):
    id_list = [1, 2 ,3 ,4 ,5 ,6]
    if id not in id_list:
        """
            语法: raise HTTPException(status_code=状态码, detail="提示信息")
            status_code: 状态码
            detail: 提示信息
            raise: Python 关键字, 意思是抛出一个异常
            
        """
        raise HTTPException(status_code=404, detail="您输入的新闻不存在")
    return {"id": id}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
