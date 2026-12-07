import asyncio
import time


# ========== 1. 两个协程函数 ==========
# async def 定义的函数叫「协程函数」，调用它不会立刻执行，
# 只会返回一个「协程对象」，必须交给事件循环才会真正跑起来。
async def task1() -> int:
    print("task1开始执行")
    # await 后面只跟可等待对象（协程对象、Task对象、Future --> IO 等待）就行，asyncio.sleep() 返回的就是可等待对象
    # await：把控制权交还事件循环，当前协程挂起；等后面的可等待对象完成后，事件循环再把控制权交回来，继续往下执行。
    # asyncio.sleep 是异步休眠：挂起期间不阻塞事件循环，别的任务可以继续跑。
    # 千万不要用 time.sleep，它是同步阻塞，会把整个事件循环卡死。
    await asyncio.sleep(5)      # 模拟耗时 5 秒的 I/O 操作
    print("task1执行完毕")
    return 10


async def task2() -> int:
    print("task2开始执行")
    await asyncio.sleep(3)      # 模拟耗时 3 秒的 I/O 操作
    print("task2执行完毕")
    return 20


# ========== 2. 异步主函数：并发调度 ==========
async def main() -> None:
    print("main开始执行")
    # TaskGroup 是 Python 3.11+ 推荐的「结构化并发」写法，
    # async with 代码块结束时，会保证组内所有任务都已执行完毕。
    async with asyncio.TaskGroup() as tg:
        # create_task：把协程包装成 Task 并立刻注册进事件循环，开始排队执行，
        # 不是等到 await 才开始跑，这一点和直接调用协程函数完全不同。
        # name 参数只是给任务起个名字，方便调试和看日志。
        t1 = tg.create_task(task1(), name="task1")
        t2 = tg.create_task(task2(), name="task2")
        """
            1. ← 离开 with 块时，事件循环接管
            2.t1 跑到 await asyncio.sleep(5) 挂起
            3. 立刻切到 t2，跑到 await asyncio.sleep(3) 挂起
            4. 两个都在等，互不阻塞
            5. 3 秒后 t2 醒来结束，5 秒后 t1 醒来结束
        """

    print("main执行完毕")
    # 走到这里说明 t1、t2 都已经结束（TaskGroup 保证的），
    # 用 task.result() 取返回值即可，不用再 await。
    print('任务1执行结果:', t1.result())
    print('任务2执行结果:', t2.result())


# ========== 3. 入口：启动事件循环 ==========
if __name__ == '__main__':
    start = time.time()
    # asyncio.run 内部一次性完成：创建事件循环 → 设为当前循环 → 运行 main 协程 → 全部结束后关闭循环并清理。
    asyncio.run(main())

    print('总耗时:', time.time() - start)
