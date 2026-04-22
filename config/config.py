import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """配置类，存储项目的所有配置项"""
    # 服务器端口
    PORT = os.getenv('PORT', 5000)
    # 服务器主机
    HOST = os.getenv('HOST', '0.0.0.0')
    # 搜索引擎列表
    SEARCH_ENGINES = os.getenv('SEARCH_ENGINES', 'bing,yandex').split(',')
    # 搜索关键词列表
    SEARCH_KEYWORDS = os.getenv('SEARCH_KEYWORDS', 'vmess订阅,v2ray订阅,免费节点订阅').split(',')
    # 定时执行时间
    SCHEDULE_TIME = os.getenv('SCHEDULE_TIME', '08:00')
    # 订阅文件输出路径
    OUTPUT_FILE = os.getenv('OUTPUT_FILE', 'subscriptions.txt')
    # 请求超时时间（秒）
    REQUEST_TIMEOUT = int(os.getenv('REQUEST_TIMEOUT', 30))
    # 最大搜索结果数量
    MAX_SEARCH_RESULTS = int(os.getenv('MAX_SEARCH_RESULTS', 10))
    # 用户代理字符串
    USER_AGENT = os.getenv('USER_AGENT', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')