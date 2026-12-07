# 核心步骤：查询get→属性重新赋值→ commit提交到数据库
from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException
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

# 依赖项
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

# 需求：修改图书信息：先查再改
# 设计思路：路径参数书籍id：作用是查找；请求体参数：作用是新数据（书名、作者、价格、出版社）
# ---------- 7. 请求模型 ----------
# 输入模型：只写用户能提供的字段，不含 id / 时间（那两个由数据库和 ORM 负责）
class BookUpdate(BaseModel):
    bookname: str
    author: str
    price: float
    publisher: str

# ---------- 8. 更新接口 ----------
@app.put("/book/update_book/{book_id}")
async def update_book(book_id: int, data: BookUpdate, db: AsyncSession = Depends(get_database)):
    # book_id：路径参数，int 标注让 FastAPI 自动做类型转换和校验
    # data：请求体参数，类型是 Pydantic 模型 → FastAPI 从 JSON body 解析并校验
    # db：依赖注入，每个请求自动拿到一个新会话

    # 1. 查找图书
    # get(模型类, 主键值)：按主键查一条，查不到返回 None（不抛异常）
    db_book = await db.get(Book, book_id)

    # 如果未找到 抛出异常
    # HTTPException：FastAPI 提供，抛出后自动转成对应状态码的 JSON 响应
    if db_book is None:
        raise HTTPException(
            status_code=404,
            detail="查无此书"
        )

    # 2. 找到了则修改：重新赋值
    # 直接改 ORM 对象的属性，SQLAlchemy 会自动追踪哪些字段变了（dirty）
    db_book.bookname = data.bookname
    db_book.author = data.author
    db_book.price = data.price
    db_book.publisher = data.publisher

    # 3. 提交到数据库
    # commit()：把改动真正写进库；此时只 UPDATE 变了的字段
    # update_time 因为有 onupdate=func.now()，会自动刷新，不用手动改
    await db.commit()
    return db_book          # 返回 ORM 对象，FastAPI 自动转 JSON

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
