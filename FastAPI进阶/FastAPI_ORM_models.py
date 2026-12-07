#-----------------------------------------建表------------------------------------------
# from: 从某个模块里导入东西
# ... .contextlib: 标准库模块，提供上下文管理器相关工具
# import asynccontextmanager: 导入这个装饰器，用来把 async 生成器变成异步上下文管理器
from contextlib import asynccontextmanager

# datetime: 标准库的日期时间模块；这里导的是"类"本身，后面当类型标注用
# （写 import datetime 也能用，但 Mapped[datetime] 就得改成 Mapped[datetime.datetime]）
from datetime import datetime

# FastAPI: Web 框架的核心类，app = FastAPI() 就是创建一个应用实例
from fastapi import FastAPI

# 从 sqlalchemy 顶层导入具体的东西：
#   DateTime: 数据库的 datetime 列类型
#   Float: 数据库的 float 列类型
#   String: 数据库的 varchar 列类型，可带长度 String(255)
#   func: SQL 函数集合，func.now() 会被翻译成 MySQL 的 now()
from sqlalchemy import DateTime, Float, String, func

# create_async_engine: 创建"异步"引擎的工厂函数（同步版是 create_engine）
# 注意 from sqlalchemy.ext.asyncio —— 异步相关的东西都在这个扩展包里
from sqlalchemy.ext.asyncio import create_async_engine

# DeclarativeBase: 2.0 新式的声明式基类，所有模型都要继承它
# Mapped: 泛型标注工具，Mapped[int] 表示"这一列对应 Python 的 int"
# mapped_column: 真正定义数据库列的工厂函数，字段的类型、主键、默认值都写在这
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


"""
ORM 全称 Object-Relational Mapping(关系对象映射)，用于在面向对象编程语言与关系型数据库之间建立映射关系。
类对应表、属性对应字段、对象对应行

步骤:
装依赖 → 建好 fastapi_db 库(ORM不能建库)
   ↓
1. 连接串 → 2. create_async_engine 引擎
   ↓
3. Base 基类 → 4. Book 继承 Base
   ↓
5. create_tables()（begin 事务 + run_sync(create_all)）
   ↓
6. lifespan（@asynccontextmanager，里面调 create_tables）
   ↓
7. app = FastAPI(lifespan=lifespan) → 8. uvicorn.run(app)
"""

# 1. 创建异步引擎
"""
    1.  mysql+aiomysql
        mysql：目标数据库是 MySQL
        aiomysql：使用异步驱动，不会阻塞 FastAPI 的异步请求，和同步的 pymysql 区分开。
    2. root:123456@localhost:3306
        root：MySQL 用户名
        123456：密码
        localhost：本机，等价 127.0.0.1
        3306：MySQL 默认端口
    3. fastapi_db
        就是你建好的数据库名称。
    4. charset=utf8mb4
        连接时使用完整 UTF-8，支持 emoji、生僻字。
"""
ASYNC_DATABASE_URL = "mysql+aiomysql://root:123456@localhost:3306/fastapi_db?charset=utf8mb4"

"""
    async_engine 引擎是什么?
        引擎是 SQLAlchemy 和 MySQL 之间的 “大管家”，不是一条单独连接。它负责：
            1. 管理连接池
            2. 把 ORM 模型翻译成 SQL
            3. 发送 SQL 给 MySQL、拿回结果
    
    echo=True: 正式项目一定要关掉，避免日志泄露信息、拖慢速度
    总上限：最多同时 30 个连接。临时的用完会自动回收
"""
async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=True,       # 可选, 表示是否输出 SQL 日志
    pool_size=10,    # 可选, 连接池常驻空闲连接数量
    max_overflow=20, # 可选, 连接池占满后, 额外允许的临时连接上限
)


# 2. 定义模型类 --> 基类; 表对应模型
# 基类: 创建时间, 更新时间
"""
    导入的模块和功能:
    1. DeclarativeBase, Mapped, mapped_column
        from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
    2. Mapped[datetime] --> datetime:
        from datetime import datetime, 使用 import datetime 会报错
        或: 
       Mapped[datetime.datetime]
        import datetime
    3. mapped_column(DateTime) --> DateTime: 
        from sqlalchemy import DateTime
    4. insert_default=func.now() --> func.now():
        from sqlalchemy import DateTime, func
"""
# class: 定义类
# Base(DeclarativeBase)：继承 DeclarativeBase，这个类就成了所有模型的"公共基类"
# 继承它的表会自动带上下面这两个时间字段，不用每张表重复写
class Base(DeclarativeBase):
    # 属性名 create_time 就是数据库里的列名
    # Mapped[datetime]：类型标注，告诉编辑器和 SQLAlchemy"这列是时间类型",它只影响提示和校验，本身不生成列
    # mapped_column：定义数据库字段，设置字段类型、默认值、注释等属性
    create_time: Mapped[datetime] = mapped_column(
        DateTime,                  # 数据库里这一列是时间格式(时间 + 日期), 给 MySQL 看的
        insert_default=func.now(), # 插入新数据时，自动填入当前时间
        comment="创建时间"          # 写进数据库表结构的注释，方便日后看表
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        insert_default=func.now(), # insert_default: 插入数据时，自动填时间
        onupdate=func.now(),       # 只要这行数据被 update，这一列自动刷新为当前时间，create_time 保持不变。
        comment="更新时间"
    )


# 书籍表: id, 书名, 作者, 价格, 出版社
# class Book(Base)：定义一个模型类，继承 Base，就自动拿到了两个时间字段
# 一个类 = 一张表
class Book(Base):
    # __tablename__：双下划线包裹的是 Python 的"特殊属性"，SQLAlchemy 靠它读表名
    # 不写的话表名会自动按类名生成（book），写死更直观
    __tablename__ = "book" # 表名

    # id: 属性名 = 列名
    # Mapped[int]：这一列对应 Python 的 int
    # primary_key=True：设为主键，唯一标识每一行，MySQL 里会自动变成自增
    id: Mapped[int] = mapped_column(primary_key=True, comment="书籍ID")

    # Mapped[str]：对应 Python 的字符串
    # String(255)：数据库里是 varchar(255)，最多 255 个字符
    # String(255) --> from sqlalchemy import DateTime, func, String
    bookname: Mapped[str] = mapped_column(String(255), comment="书名")

    author: Mapped[str] = mapped_column(String(255), comment="作者")

    # Float --> from sqlalchemy import DateTime, func, String, Float
    price: Mapped[float] = mapped_column(Float, comment="价格")

    publisher: Mapped[str] = mapped_column(String(255), comment="出版社")


# 3. 建表 --> FastAPI 启动时调用建表的函数
# async def：定义"协程函数"。调它不会马上执行，只是造出一个协程对象，得交给事件循环，才会真正跑起来
async def create_tables():
    # 获取异步引擎, 创建事务 -- 建表
    # async with：异步上下文管理器，进入时拿资源、退出时自动释放（这里退出还会自动 commit）
    # async_engine.begin()：从连接池取一条连接 + 开启事务成功 → 自动 commit；抛异常 → 自动 rollback
    # as conn：把借到的连接存进变量 conn，后面就用它干活（名字随便起）
    async with async_engine.begin() as conn:
        # await：等待一个可等待对象完成；期间当前协程挂起，事件循环可以去跑别的任务
        # conn.run_sync(...)：在"异步连接"上运行"同步函数"的桥, 让你能在"异步"环境里调用"同步"函数
        # create_all 是同步 API，不能直接 await，必须用 run_sync 包一层
        # Base: 所有模型的基类
        # MetaData 是 SQLAlchemy 里的一个容器类，专门用来装 “表长什么样” 这份定义；
        # Base.metadata：所有模型的登记簿（MetaData 对象），记录你声明过哪些表
        # .create_all：注意没有括号！这里传的是"函数本身"，给的是"要做的事"，不是"已经做完的结果"
        # run_sync 会自动把连接当第一个参数塞进去
        # 执行效果：读登记簿 → 查表在不在 → 缺哪张建哪张
        await conn.run_sync(Base.metadata.create_all)


# @asynccontextmanager --> from contextlib import asynccontextmanager
# @asynccontextmanager：装饰器，把下面的"异步生成器函数"包装成异步上下文管理器
# —— 它不是"开启事件循环"，只是让 FastAPI 能以 async with 的方式调用它
# lifespan：FastAPI 的生命周期钩子函数，服务启动和关闭时会被调用
# app: FastAPI：参数类型标注，FastAPI 会把 app 实例传进来
@asynccontextmanager
# lifespan：FastAPI生命周期函数，app就是FastAPI实例，表示这个函数在FastAPI启动时执行，用于创建表
async def lifespan(app: FastAPI):
    # yield 之前 = 服务"启动时"执行，且会在开始接收请求之前完成
    # 在这里建表，保证服务一起来表就存在
    await create_tables()

    # yield：生成器的分界线
    # yield 之前 → 启动逻辑
    # yield 之后 → 关闭逻辑（比如 await async_engine.dispose() 关连接池）
    # 这里的 yield 不返回值，只起"把函数切成前后两半"的作用
    yield

# FastAPI(lifespan=lifespan)：创建应用实例，并把生命周期函数挂上去
# 关键字参数 lifespan= ：把这个函数交给 FastAPI 管理
# 注意：必须在 lifespan 定义"之后"写，Python 从上往下执行，引用不到会 NameError
app = FastAPI(lifespan=lifespan)

@app.get("/")
async def root():
    return {"message": "Hello World"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)

