#--------------------------------------注入路由----------------------------------------
from datetime import datetime
from contextlib import asynccontextmanager

# Depends: "依赖注入"标记。写在参数默认值位置，意思是"这个参数不用自己造，框架帮你调函数取"
# —— 它是函数，不是装饰器，只有放在参数的 = 后面才有用
from fastapi import FastAPI, Depends

# select: 查询构造器，select(Book) 会被翻译成 select * from book
# 它是"写查询"的工具，不是执行器，真正执行要靠 session.execute()
from sqlalchemy import DateTime, func, String, Float, select

# create_async_engine: 创建异步引擎（连接池）
# async_sessionmaker: 会话"工厂"，负责生产会话对象；它不是会话，加括号才是
# AsyncSession: 异步会话类，所有增删改查都通过它发 SQL
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

"""
前置：装依赖 → 建好 fastapi_db 库（ORM 不能建库）
   ↓
────────── 阶段一 · 搭基础设施（一个项目只做一次）──────────
1. 连接串 → 2. create_async_engine 引擎
   ↓
3. Base 基类 → 4. Book 继承 Base
   ↓
5. create_tables()（begin 事务 + run_sync(create_all)）
   ↓
6. lifespan（@asynccontextmanager，里面调 create_tables）
   ↓
7. app = FastAPI(lifespan=lifespan) → 8. uvicorn.run(app)
   ↓
────────── 阶段二 · 写查询（每个接口都复用它）──────────
9. async_sessionmaker → AsyncSessionLocal 会话工厂
   ↓
10. get_database() 依赖项（yield session + commit / rollback / close）
   ↓
11. 路由里 Depends(get_database) 注入 db → select(Book) → scalars().all()
"""

# 1. 创建异步引擎
ASYNC_DATABASE_URL = "mysql+aiomysql://root:123456@localhost:3306/fastapi_db?charset=utf8mb4"
async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=True,  # 可选，输出 SQL 日志
    pool_size=10,  # 设置连接池活跃的连接数
    max_overflow=20  # 允许额外的连接数
)

# 2. 定义模型类： 基类 + 表对应的模型类
# 基类：创建时间、更新时间；书籍表：id、书名、作者、价格、出版社
class Base(DeclarativeBase):
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        # default=：Python 层默认值，ORM 插入时在本地算好再写进去
        # 原来这里还写了 insert_default，它和 default 是同一个意思（都是 Python 层），
        # 新版 SQLAlchemy 把两者设为互斥，同时写会报 ArgumentError，所以删掉 insert_default
        # 想要数据库层默认值（建表时生成 DEFAULT now()），要写 server_default=func.now()
        insert_default=func.now(),
        comment="创建时间"
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        insert_default=func.now(),
        onupdate=func.now(),
        comment="修改时间"
    )

class Book(Base):
    __tablename__ = "book"

    id: Mapped[int] = mapped_column(primary_key=True, comment="书籍id")
    bookname: Mapped[str] = mapped_column(String(255), comment="书名")
    author: Mapped[str] = mapped_column(String(255), comment="作者")
    price: Mapped[float] = mapped_column(Float, comment="价格")
    publisher: Mapped[str] = mapped_column(String(255), comment="出版社")

# 3. 建表：定义函数建表 → FastAPI 启动的时候调用建表的函数
async def create_tables():
    # 获取异步引擎，创建事务 - 建表
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)  # Base 模型类的元数据创建

@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    yield

app = FastAPI(lifespan=lifespan)

@app.get("/")
async def root():
    return {"message": "Hello World"}

# ============ 会话工厂 ============
# from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession
# 三层关系：async_sessionmaker（类）→ 实例化得到"工厂对象" → 工厂再调用一次，造出一个 Session
# AsyncSessionLocal：变量名，惯例带 Local，表示"本进程用的会话工厂"
# async_sessionmaker(...)：实例化这个类，返回一个"能造会话的可调用对象"（还没造会话）
# AsyncSession：异步会话类，造出来的会话就是它
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,        # bind=：绑定引擎。会话要用连接时，向这个引擎的连接池借
    class_=AsyncSession,      # class_=：指定造出来的会话类型。带下划线是因为 class 是关键字
    expire_on_commit=False,   # expire_on_commit=：提交会话不过期, 不会重新查询数据库
)

# ============ 依赖项 ============
# 作用：请求进来时发一个会话，请求处理完负责提交 / 回滚 / 关闭
# async def：定义协程函数，调用它不会立刻执行函数体
# get_database：函数名，后面要写进 Depends() 里（注意传函数本身，不带括号）
async def get_database():

    # async with：异步上下文管理器，进入时拿资源，退出时自动释放
    # AsyncSessionLocal()：注意有括号！这一步才真正造出一个会话对象
    # as session：把造好的会话存到变量 session
    async with AsyncSessionLocal() as session:

        # try：可能出错的代码放这里面
        try:
            # yield：关键字，把函数从中间劈成两半
            # 前半段（请求进来时跑）→ 到 yield 暂停，把 session 交给路由函数
            # 后半段（路由函数返回后跑）→ 从 yield 下一行继续
            # 这就是依赖项"能给东西、还能收尾"的原理
            yield session  # 返回数据库会话给路由处理函数

            # await：等待可等待对象完成，期间让出事件循环
            # session.commit()：提交事务，把本次请求的改动真正写进数据库
            await session.commit()

        # except Exception：捕获所有普通异常（不含 KeyboardInterrupt 这类系统级退出）
        except Exception:
            # rollback()：回滚，撤销本次事务里所有改动，等于没发生过
            await session.rollback()  # # 有异常，回滚

            # raise：把异常原样再抛出去，不能吞。吞了前端只会看到成功，问题被藏起来
            raise

        # finally：不管成功还是失败都执行的收尾段
        finally:
            # close()：关闭会话，连接还给连接池。不关的话连接会被慢慢耗尽
            await session.close()

# ============ 查询图书接口 ============
# @app.get("/book/books")：注册"GET 方法 + 路径 /book/books"的接口
# @ 是语法糖，等价于 app.get("/book/books")(get_book_list)
@app.get("/book/books")
# db: 参数名，函数体里用它查库（名字随便起，叫 session 也行）
# AsyncSession: 类型标注，只给编辑器做提示，运行时不参与 --> 会话类型
# Depends(get_database): 依赖注入 → 每个请求自动调一次 get_database()，
# 把 yield 出来的 session 赋给 db，请求结束后自动 commit / close
# 只能传函数本身，加括号会报 'coroutine' object is not callable
async def get_book_list(db: AsyncSession = Depends(get_database)):


    # select(Book): 构造查询语句，实际生成的是
    # select book.id, book.bookname, book.author, book.price, book.publisher, ... from book
    # —— 会显式列出每一列，不是 select *（开 echo=True 能看到）
    # await db.execute(...): 通过会话真正发给数据库执行，返回 Result 对象（还不能直接用）
    result = await db.execute(select(Book))

    # result.scalars(): 把每行外面包的 Row 壳剥掉，只留 Book 对象
    # .all(): 全部取出，返回列表
    # 只要第一条用 .first()；要求有且仅有一条用 .one()（0 条或多条都会报错）
    book = result.scalars().all()

    # return: 直接返回 ORM 对象列表，FastAPI 自动按模型字段转成 JSON
    # 能顺利序列化，靠的正是上面 expire_on_commit=False
    return book

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
