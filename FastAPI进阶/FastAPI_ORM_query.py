#--------------------------------------查询------------------------------------------
# 核心语句: result = await db.execute(select(模型类))
#   → 返回 Result（结果集容器），不是 ORM 对象！
# 获取所有数据: result.scalars().all()       → list[Book]，没有则 []
# 获取第一条数据: result.scalars().first()    → Book | None
# 获取单个数据: await db.get(模型类, 主键值)   → Book | None

"""
result = await db.execute(select(模型类))
返回的是 Result（结果集容器），里面每行是 Row，Row 里才是 Book 对象。
所以要先剥壳（scalars）再取值（all / first / one）。

result.scalar()
  → 返回: 第一行第一列的值（int / float / None）
  → 多条结果: 取第一条，不报错
  → 没有结果: None

result.scalars().all()
  → 返回: list[Book]
  → 多条结果: 全部返回
  → 没有结果: []

result.scalars().first()
  → 返回: 第一个 Book
  → 多条结果: 取第一条，不报错
  → 没有结果: None

result.scalar_one()
  → 返回: 唯一一条的值
  → 多条结果: 报错
  → 没有结果: 报错

result.scalar_one_or_none()
  → 返回: 唯一一条的值
  → 多条结果: 报错
  → 没有结果: None

await db.get(模型类, 主键值)
  → 返回: 单个 Book（按主键查，天然唯一）
  → 没有结果: None
  → 注意: 必须 await，且只能按主键
"""

from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends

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


# ---------- 8. 查询接口 ----------
# 获取数据 --> 查询
@app.get("/book/books")
async def get_book_list(db: AsyncSession = Depends(get_database)):
    # result = await db.execute(select(Book)) # 查询 --> 返回一个 ORM 对象
    # book = result.scalars().all() # 获取所有数据
    # book = result.scalars().first() # 获取 第一个 数据
    book = await db.get(Book, 1) # 获取 单个 数据 --> 根据主键值
    # 1 是写死的，实际用的时候来自路径参数：await db.get(Book, book_id)
    return book


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
