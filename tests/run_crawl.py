import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.scheduler import ScheduledTask

if __name__ == '__main__':
    print('开始执行爬取任务...')
    task = ScheduledTask()
    task.run()
    print('爬取任务执行完成')
    
    # 检查订阅文件
    import os
    if os.path.exists('subscriptions.txt'):
        print('订阅文件已生成')
        with open('subscriptions.txt', 'r', encoding='utf-8') as f:
            content = f.read()
            print(f'订阅文件大小: {len(content)} 字节')
            print('前500个字符:')
            print(content[:500])
    else:
        print('订阅文件未生成')