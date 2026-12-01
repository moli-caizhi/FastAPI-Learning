#------------------------------------------路径参数校验----------------------------------------------

from fastapi import FastAPI, Path

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

# gt=0 --> greater than 0：必须大于 0
# lt=101 --> less than 101：必须小于 101
@app.get("/book/{id}")
async def get_book(id: int = Path(...,gt=0, lt=101, description="书籍id, 取值范围 1-100")):
    return {"id": id, "title": f"这是第{id}本书"}

# 查找书籍作者, 长度范围 2-10
@app.get("/author/{name}")
async def get_author(name: str = Path(..., min_length=2, max_length=10, description="作者名称")):
    return {"message": f"这是{name}的信息"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)



