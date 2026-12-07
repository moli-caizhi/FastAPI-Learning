#-----------------------------------------模糊查询----------------------------------------
# 模糊查询: like()
# %: 任意个字符（0 个或多个）
# _: 单个字符
#
# 逻辑组合查询（与 / 或 / 非）:
# &: 与
# |: 或
# ~: 非
#
# 包含查询:
# in_(): 值在给定列表里

from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends

from sqlalchemy import DateTime, func, String, Float, select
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


# ---------- 7. 依赖项 ----------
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


# ---------- 8. 各种条件查询 ----------
# 获取数据 --> 查询
@app.get("/book/books")
async def get_book_list(db: AsyncSession = Depends(get_database)):
    # 需求: 出版社以"茉"开头的书籍 --> 模糊查询
    # like("茉%")：茉 开头
    # like("%茉%")：包含 茉
    # like("%茉")：茉 结尾
    # like("_茉%")：第二个字是 茉
    result = await db.execute(select(Book).where(Book.publisher.like("茉%")))

    # 需求: 价格在10到100之间的书籍 --> 逻辑组合查询
    # & 是位运算，优先级比 > < 高，所以每个条件必须自己加括号：
    # ook.price > 10 & Book.price < 100  --> 会被解析错
    # (Book.price > 10) & (Book.price < 100) --> 正确
    # 想取反用 ~(条件)，想取或用 |
    # result = await db.execute(select(Book).where((Book.price > 10) & (Book.price < 100)))

    # 需求: 查找出版社在"人民邮电出版社", "机械工业出版社"的书籍 --> 包含查询
    # in_() 等价于 publisher = 'A' or publisher = 'B'
    # result = await db.execute(select(Book).where(Book.publisher.in_(["人民邮电出版社", "机械工业出版社"])))

    books = result.scalars().all()      # 剥壳 + 转列表
    return books                        # 直接返回列表，FastAPI 自动转 JSON 数组


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
