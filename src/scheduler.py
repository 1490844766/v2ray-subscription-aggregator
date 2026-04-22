from apscheduler.schedulers.background import BackgroundScheduler
from .search_engine import SearchEngine
from .scraper import Scraper
from .parser import Parser
from config.config import Config
import os
import logging
from datetime import datetime

# 配置日志
logger = logging.getLogger(__name__)

# 历史文件保存目录
HISTORY_DIR = 'subscription_history'

class ScheduledTask:
    """定时任务类，负责执行订阅爬取和处理"""
    
    def __init__(self):
        """初始化定时任务实例"""
        # 初始化搜索引擎实例
        self.search_engine = SearchEngine()
        # 初始化网页爬虫实例
        self.scraper = Scraper()
        # 初始化订阅解析器实例
        self.parser = Parser()
    
    def run(self):
        """执行爬取任务的主要方法"""
        logger.info('开始执行爬取任务...')
        # 存储所有订阅内容
        all_subscription_contents = []
        # 存储所有找到的订阅链接
        all_subscription_links = []
        
        logger.info(f'搜索关键词: {Config.SEARCH_KEYWORDS}')
        logger.info(f'搜索引擎: {Config.SEARCH_ENGINES}')
        
        # 存储所有搜索结果
        all_search_results = []
        
        # 遍历所有搜索关键词
        for keyword in Config.SEARCH_KEYWORDS:
            # 遍历所有搜索引擎
            for engine in Config.SEARCH_ENGINES:
                logger.info(f'使用 {engine} 搜索关键词: {keyword}')
                # 获取搜索结果
                search_results = self.search_engine.search(keyword, engine)
                logger.info(f'搜索结果数量: {len(search_results)}')
                all_search_results.extend(search_results)
        
        # 去重
        unique_search_results = list(set(all_search_results))
        logger.info(f'去重后搜索结果数量: {len(unique_search_results)}')
        
        # 使用并发爬取
        if unique_search_results:
            logger.info('开始并发爬取订阅链接...')
            try:
                subscription_links = self.scraper.extract_subscription_links_concurrent(
                    unique_search_results[:10],  # 只处理前10个结果，避免过多请求
                    max_depth=2,
                    max_workers=3,
                    timeout=10  # 设置10秒超时
                )
            except Exception as e:
                logger.error(f'并发爬取时出错: {e}')
                subscription_links = []
            logger.info(f'总共发现订阅链接数量: {len(subscription_links)}')
            
            # 过滤出有效的订阅链接
            valid_subscription_links = []
            for link in subscription_links:
                if self.scraper._is_subscription_link(link):
                    valid_subscription_links.append(link)
            
            logger.info(f'过滤后有效订阅链接数量: {len(valid_subscription_links)}')
            
            # 保存所有找到的链接到文件
            self._save_subscription_links(valid_subscription_links)
            
            # 遍历有效订阅链接
            for sub_url in valid_subscription_links:
                logger.info(f'处理订阅链接: {sub_url}')
                # 获取订阅内容
                content = self.scraper.fetch_subscription_content(sub_url)
                if content:
                    logger.info(f'获取到订阅内容，长度: {len(content)}')
                    all_subscription_contents.append(content)
        
        logger.info(f'总共获取到订阅内容数量: {len(all_subscription_contents)}')
        
        # 处理获取到的订阅内容
        if all_subscription_contents:
            # 合并订阅内容
            combined_nodes = self.parser.combine_subscriptions(all_subscription_contents)
            logger.info(f'合并后节点数量: {len(combined_nodes)}')
            if combined_nodes:
                # 转换为原始文本格式
                output_content = self.parser.to_plain_text(combined_nodes)
                logger.info(f'生成的订阅文件内容长度: {len(output_content)}')
                
                # 创建历史文件保存目录
                os.makedirs(HISTORY_DIR, exist_ok=True)
                
                # 生成时间戳文件名
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                history_file = os.path.join(HISTORY_DIR, f'subscriptions_{timestamp}.txt')
                
                # 保存历史文件
                with open(history_file, 'w', encoding='utf-8') as f:
                    f.write(output_content)
                logger.info(f'成功保存历史订阅文件: {history_file}')
                
                # 同时更新最新的订阅文件
                output_dir = os.path.dirname(Config.OUTPUT_FILE)
                if output_dir:
                    os.makedirs(output_dir, exist_ok=True)
                with open(Config.OUTPUT_FILE, 'w', encoding='utf-8') as f:
                    f.write(output_content)
                logger.info(f'成功更新订阅文件，共 {len(combined_nodes)} 个节点')
            else:
                logger.warning('未找到有效的节点')
        else:
            logger.warning('未获取到任何订阅内容')
    
    def _save_subscription_links(self, links):
        """保存订阅链接到文件
        
        Args:
            links: 订阅链接列表
        """
        output_file = 'final_subscription_links.txt'
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write('找到的订阅链接:\n')
            f.write('=' * 80 + '\n')
            for i, link in enumerate(links, 1):
                f.write(f'{i}. {link}\n')
        logger.info(f'所有链接已保存到文件: {output_file}')
    
    @staticmethod
    def get_history_files():
        """获取历史文件列表
        
        Returns:
            list: 历史文件列表，按时间倒序排列
        """
        if not os.path.exists(HISTORY_DIR):
            return []
        
        files = []
        for filename in os.listdir(HISTORY_DIR):
            if filename.endswith('.txt'):
                filepath = os.path.join(HISTORY_DIR, filename)
                file_stat = os.stat(filepath)
                files.append({
                    'name': filename,
                    'path': filepath,
                    'size': file_stat.st_size,
                    'created_time': datetime.fromtimestamp(file_stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S'),
                    'modified_time': datetime.fromtimestamp(file_stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
                })
        
        # 按修改时间倒序排列
        files.sort(key=lambda x: x['modified_time'], reverse=True)
        return files
    
    @staticmethod
    def get_latest_file():
        """获取最新的订阅文件
        
        Returns:
            str: 最新订阅文件的路径，如果没有则返回None
        """
        files = ScheduledTask.get_history_files()
        if files:
            return files[0]['path']
        return Config.OUTPUT_FILE if os.path.exists(Config.OUTPUT_FILE) else None

def start_scheduler():
    """启动定时任务调度器"""
    # 创建后台调度器
    scheduler = BackgroundScheduler()
    # 创建定时任务实例
    task = ScheduledTask()
    
    # 解析定时执行时间
    hour, minute = map(int, Config.SCHEDULE_TIME.split(':'))
    # 添加定时任务，每天指定时间执行
    scheduler.add_job(task.run, 'cron', hour=hour, minute=minute)
    # 启动调度器
    scheduler.start()
    
    logger.info(f'定时任务已启动，每天 {Config.SCHEDULE_TIME} 执行')
    return scheduler
