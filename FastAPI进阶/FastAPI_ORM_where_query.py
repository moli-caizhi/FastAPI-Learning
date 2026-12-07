#--------------------------------------条件查询------------------------------------------
from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends
from sqlalchemy import DateTime, func, String, Float, select
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# ---------- 1. 数据库连接 ----------
# 连接串：mysql + 异步驱动 aiomysql + 账号密码 + 库名 + 字符集
ASYNC_DATABASE_URL = "mysql+aiomysql://root:123456@localhost:3306/fastapi_db?charset=utf8mb4"

# 异步引擎：内部维护连接池，整个项目一个就够
async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=True,          # 打印执行的 SQL，学习期开着方便看
    pool_size=10,       # 连接池常驻连接数
    max_overflow=20     # 高峰期允许超额创建的连接数
)

# ---------- 2. 模型定义 ----------
# 基类：放公共字段（创建时间/修改时间），所有表模型继承它
class Base(DeclarativeBase):
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        insert_default=func.now(),      # 插入时自动填当前时间（Python 层）
        comment="创建时间"
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        insert_default=func.now(),
        onupdate=func.now(),            # 每次 update 自动刷新
        comment="修改时间"
    )

# 书籍表：类 ↔ 表，属性 ↔ 字段，对象 ↔ 一行数据
class Book(Base):
    __tablename__ = "book"

    id: Mapped[int] = mapped_column(primary_key=True, comment="书籍id")     # 主键，自增
    bookname: Mapped[str] = mapped_column(String(255), comment="书名")
    author: Mapped[str] = mapped_column(String(255), comment="作者")
    price: Mapped[float] = mapped_column(Float, comment="价格")
    publisher: Mapped[str] = mapped_column(String(255), comment="出版社")

# ---------- 3. 建表 ----------
async def create_tables():
    # begin()：开一个事务；run_sync：把同步的 create_all 塞进异步环境执行
    # create_all 只建不存在的表，已存在的会跳过（不会删数据）
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

# ---------- 4. 生命周期 ----------
# yield 之前 = 启动时执行；yield 之后 = 关闭时执行
@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    yield

app = FastAPI(lifespan=lifespan)        # 把 lifespan 挂到应用上

# ---------- 5. 根路由 ----------
@app.get("/")
async def root():
    return {"message": "Hello World"}   # 简单探活，确认服务起来了

# ---------- 6. 会话工厂 ----------
# 工厂本身不连库；加括号 AsyncSessionLocal() 才造出一个会话
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,                  # 绑引擎，会话从它的连接池借连接
    class_=AsyncSession,                # 造出来的会话类型
    expire_on_commit=False,             # 提交后对象不过期，返回数据不会触发二次查询
)

# ---------- 7. 依赖项 ----------
# 每个请求进来给一个会话，请求结束自动 commit / rollback / close
async def get_database():
    async with AsyncSessionLocal() as session:
        try:
            yield session               # 前半段：把会话交给路由
            await session.commit()      # 后半段：正常结束则提交
        except Exception:
            await session.rollback()    # 出错回滚
            raise                       # 原样抛出，不吞异常
        finally:
            await session.close()       # 归还连接

# @app.get("/book/{book_id}")
# async def get_book_list(book_id: int, db: AsyncSession = Depends(get_database)):
#     result = await db.execute(select(Book).where(Book.id == book_id))
#     book = result.scalar_one_or_none()
#     return book

"""
出现的问题:
price 路由报 422
原因:
路由顺序问题。/book/price 被 /book/{book_id} 抢先处理了。
FastAPI（底层是 Starlette）的路由匹配规则是按注册顺序从上往下逐个匹配，第一个匹配上的就用，而不是 “越精确越优先”。

@app.get("/book/{book_id}") --> 排在前面，先被匹配 --> 动态（通配）
@app.get("/book/price") --> 永远轮不到它 --> 静态

    请求 /book/price 进来时，/book/{book_id} 先匹配成功，
    于是 FastAPI 把 price 这个字符串当作 book_id 去转 int，转不了 → 422

解决方法:
1. 路由顺序:
    把静态路由挪到动态路由前面（推荐）
2. 路由参数:
    给动态路由换个不容易撞的路径
"""

# ---------- 8. 条件查询：静态路由在前 ----------
# 需求：查询价格大于等于100的书
@app.get("/book/price")
async def get_book_price(db: AsyncSession = Depends(get_database)):
    # select(Book)：构造查询语句（此时还没执行）
    # .where(...)：加过滤条件，生成 where book.price >= 100
    result = await db.execute(select(Book).where(Book.price >= 100))   # 真正发 SQL
    # scalars()：剥掉每行的 Row 外壳，只留 Book 对象
    # .all()：全部取出来，返回列表
    books = result.scalars().all()
    return books            # FastAPI 自动序列化成 JSON 数组

# 获取数据 --> 查询
# 需求：路径参数 书籍id
# ---------- 9. 按主键查：动态路由在后 ----------
@app.get("/book/{book_id}")
async def get_book_list(book_id: int, db: AsyncSession = Depends(get_database)):
    # book_id: int → FastAPI 自动把路径里的字符串转成整数，转不了就 422
    result = await db.execute(select(Book).where(Book.id == book_id))
    # scalar_one_or_none()：0 条返回 None，1 条返回对象，多条报错
    book = result.scalar_one_or_none()
    return book             # 查不到时返回 null（更规范的做法是抛 404）

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
