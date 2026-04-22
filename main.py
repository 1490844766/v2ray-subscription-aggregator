from web_app import app
from src.scheduler import start_scheduler, ScheduledTask
from config.config import Config
import atexit

def main():
    """主函数，启动V2Ray订阅聚合服务"""
    print('启动V2Ray订阅聚合服务...')
    
    # 初始化并执行一次爬取任务
    task = ScheduledTask()
    task.run()
    
    # 启动定时任务调度器
    scheduler = start_scheduler()
    
    # 定义关闭函数
    def shutdown():
        """服务关闭时执行的函数"""
        scheduler.shutdown()
    
    # 注册关闭函数
    atexit.register(shutdown)
    
    # 启动Flask应用
    app.run(host=Config.HOST, port=Config.PORT, debug=False)

if __name__ == '__main__':
    # 执行主函数
    main()
