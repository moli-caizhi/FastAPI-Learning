# FastAPI-Learning
用来记录我的 FastAPI 学习路程

## 项目结构
- **FastAPI基础**：FastAPI 框架简介、第一个程序、路由、路径参数、查询参数、请求体、响应类型、自定义响应、异常处理，以及对应的 practice 练习
- **FastAPI进阶**：中间件、依赖注入、ORM 模型定义、ORM 的增删改查、条件查询、模糊查询、聚合查询、分页查询，以及在路由中使用 ORM
- **Python异步编程**：同步串行与异步并发的对比示例，为后续 FastAPI 异步接口打基础

## 目录说明
### 1. FastAPI基础
- **FastAPI_basic.py**：第一个 FastAPI 程序，了解框架的基本启动方式和最简单的接口写法
- **FastAPI_route.py**：学习路由的定义方式，包括 GET、POST 等请求方法和路由路径的写法
- **FastAPI_path_parameter.py**：学习路径参数，在 URL 路径段中传递参数
- **FastAPI_path_parameter_validate.py**：使用 `Path` 类型注解对路径参数做校验（类型、范围等）
- **FastAPI_query_parameter.py**：学习查询参数，通过 `?key=value` 的形式传递参数
- **FastAPI_request_body.py**：学习请求体参数，使用 Pydantic 的 `BaseModel` 接收前端传来的 JSON 数据
- **FastAPI_request_body_validate.py**：使用 `Field` 类型注解对请求体字段做校验
- **FastAPI_response_type_json.py**：返回 JSON 格式的响应数据
- **FastAPI_response_type_HTML.py**：返回 HTML 格式的响应数据
- **FastAPI_response_type_File.py**：返回文件类型的响应数据，`file` 目录下存放了用于测试的图片 `moli.png`
- **FastAPI_custom_response.py**：自定义响应数据格式
- **FastAPI_exception_handling.py**：学习异常响应处理，统一返回错误信息
- **practice**：基础部分的练习，包含路由、路径参数及校验、查询参数、请求体及校验的独立练习文件

### 2. FastAPI进阶
- **FastAPI_middleware.py**：学习中间件，在请求进入路由前后统一处理逻辑
- **FastAPI_dependencies.py**：学习依赖注入，把公共的参数校验、数据库连接等逻辑抽成可复用的依赖
- **FastAPI_ORM_models.py**：定义 ORM 模型，使用 `Mapped` 和 `mapped_column` 描述表结构
- **FastAPI_ORM_query.py**：ORM 基础查询，查询全部数据
- **FastAPI_ORM_where_query.py**：条件查询，使用 `where` 做比较判断，多个条件用逗号并列表示 AND
- **FastAPI_ORM_like_query.py**：模糊查询，使用 `like` 做字符串匹配
- **FastAPI_ORM_aggregate_query.py**：聚合查询，使用 `func.count` 等聚合函数统计数据
- **FastAPI_ORM_limit_query.py**：分页查询，使用 `offset` 和 `limit` 实现分页
- **FastAPI_ORM_add.py**：ORM 新增数据
- **FastAPI_ORM_update.py**：ORM 更新数据，使用 `update().values()` 完成修改
- **FastAPI_ORM_delete.py**：ORM 删除数据
- **FastAPI_ORM_depends_route.py**：在路由中使用 ORM，结合依赖注入获取数据库会话完成数据操作

### 3. Python异步编程
- **sync_serial.py**：同步串行执行的示例，多个任务按顺序一个接一个执行
- **async_concurrent_base.py**：异步并发执行的示例，使用 `asyncio` 让多个任务并发运行，和同步串行版本做对比，体会两者在耗时上的差异

## 环境依赖
- Python 3.14.10
- 第三方库：`fastapi`、`uvicorn`、`sqlalchemy`、`aiomysql`（ORM 练习需要连接 MySQL）
- ORM 练习使用 MySQL 数据库，连接前先确保数据库服务已启动，并按代码中的连接串配置好账号密码

## 运行方式
- 普通的 `.py` 练习文件：在 PyCharm 中右键直接运行，或在终端执行 `python 文件名.py`
- 带 FastAPI 接口的文件：在对应目录下执行 `uvicorn 文件名:app --reload`，启动后在浏览器访问 `http://127.0.0.1:8000`，接口文档地址为 `http://127.0.0.1:8000/docs`
