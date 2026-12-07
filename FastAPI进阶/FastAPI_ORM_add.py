from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends
from pydantic import BaseModel

from sqlalchemy import DateTime, func, String, Float
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


# ---------- 1. 数据库连接 ----------
# 连接串：mysql + 异步驱动 aiomysql + 账号密码 + 库名 + 字符集
ASYNC_DATABASE_URL = "mysql+aiomysql://root:123456@localhost:3306/fastapi_db?charset=utf8mb4"

# 异步引擎：内部维护连接池，整个项目只建一个
async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=True,          # 打印 SQL 日志，学习期开着方便看
    pool_size=10,       # 连接池常驻连接数
    max_overflow=20     # 高峰期允许超额创建的连接数
)


# ---------- 2. 模型定义 ----------
# 基类：放公共字段（创建时间/修改时间），所有表模型继承它
class Base(DeclarativeBase):
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        insert_default=func.now(),      # 插入时自动填当前时间（Python 层默认值）
        comment="创建时间"
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        insert_default=func.now(),
        onupdate=func.now(),            # 每次 update 自动刷新为当前时间
        comment="修改时间"
    )


# 书籍表：类 ↔ 表，属性 ↔ 字段，一个对象 ↔ 一行数据
class Book(Base):
    __tablename__ = "book"

    id: Mapped[int] = mapped_column(primary_key=True, comment="书籍id")     # 主键，自增
    bookname: Mapped[str] = mapped_column(String(255), comment="书名")
    author: Mapped[str] = mapped_column(String(255), comment="作者")
    price: Mapped[float] = mapped_column(Float, comment="价格")
    publisher: Mapped[str] = mapped_column(String(255), comment="出版社")


# ---------- 3. 建表 ----------
async def create_tables():
    # begin()：开事务；run_sync：把同步的 create_all 塞进异步环境执行
    # create_all 只建不存在的表，已存在的跳过，不会删数据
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


#--------------7. 依赖项----------------
# 每个请求进来给一个会话，请求结束自动 commit / rollback / close
async def get_database():
    async with AsyncSessionLocal() as session:
        try:
            yield session               # 前半段：把会话交给路由
            await session.commit()      # 后半段：正常结束则提交（兜底）
        except Exception:
            await session.rollback()    # 出错回滚，撤销本次事务所有改动
            raise                       # 原样抛出，不吞异常
        finally:
            await session.close()       # 归还连接到连接池


# 需求：用户输入图书信息（书名、作者、价格、出版社） → 新增
# 用户输入 → 参数 → 请求体
# ---------- 8. 请求模型 ----------
class BookCreate(BaseModel):
    # 注意：不写 id，id 由数据库 auto_increment 自动生成
    # 也不写 create_time / update_time，那两个由 ORM 的 insert_default 自动填
    bookname: str
    author: str
    price: float
    publisher: str


# ---------- 9. 新增接口 ----------
@app.post("/book/add_book")
async def add_book(book: BookCreate, db: AsyncSession = Depends(get_database)):
    # book：请求体参数。FastAPI 看到类型是 Pydantic 模型，就把 JSON body 解析成它
    # db：依赖注入，每个请求自动拿到一个会话
    # model_dump()：把 Pydantic 对象转成普通字典
    # {"bookname": "...", "author": "...", "price": 89.0, "publisher": "..."}
    # **：字典解包，把字典拆成一个个关键字参数
    # Book(**{"bookname": "x", "author": "y"})等价于 Book(bookname="x", author="y")
    book_obj = Book(**book.model_dump())

    # add()：把对象放进会话，标记为"待插入"，此时还没真的写库
    # 可以用 print(book_obj.id) 验证：这里还是 None
    db.add(book_obj)

    # commit()：真正执行 insert
    # 提交后 MySQL 会把自增 id 回填到 book_obj.id 上
    # INSERT 成功 → 内部 flush 拿 lastrowid → 写回对象属性
    await db.commit()

    # 返回 ORM 对象，里面有数据库生成的真实 id
    # 如果你返回 book（输入模型），里面是没有 id 的
    # 因为 expire_on_commit=False，提交后属性仍可直接读，不会触发二次查询
    return book_obj


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
