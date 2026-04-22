import requests
import logging
import time
import random
from concurrent.futures import ThreadPoolExecutor, as_completed
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin
from config.config import Config

# 配置日志
# 修复Windows终端编码问题
import sys
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class Scraper:
    """网页爬虫类，负责从网页中提取订阅链接和获取订阅内容"""
    
    def __init__(self):
        """初始化爬虫实例"""
        # 用户代理列表，用于轮换
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.212 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/89.0.4389.114 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        ]
        # 初始化请求头
        self.headers = {
            'User-Agent': random.choice(self.user_agents)
        }
    
    def extract_subscription_links(self, url, max_depth=2, current_depth=0):
        """从网页中提取订阅链接，支持深度爬取
        
        Args:
            url: 要爬取的网页URL
            max_depth: 最大爬取深度
            current_depth: 当前爬取深度
            
        Returns:
            订阅链接列表
        """
        # 检查深度限制
        if current_depth >= max_depth:
            return []
        
        links = []
        try:
            # 轮换用户代理
            self.headers['User-Agent'] = random.choice(self.user_agents)
            
            # 记录爬取开始
            logger.info(f'开始爬取: {url} (深度: {current_depth})')
            
            # 发送请求
            response = requests.get(url, headers=self.headers, timeout=Config.REQUEST_TIMEOUT)
            # 检查响应状态
            response.raise_for_status()
            
            # 解析HTML
            soup = BeautifulSoup(response.text, 'lxml')
            
            # 1. 优先处理：查找包含"订阅链接"文字后有txt文本的订阅链接
            subscription_links = self._extract_links_from_subscription_section(soup, url)
            if subscription_links:
                links.extend(subscription_links)
                logger.info(f'从"订阅链接"区域找到 {len(subscription_links)} 个订阅链接')
                # 如果找到符合要求的链接，直接返回
                return links
            
            # 2. 如果没有找到，从<a>标签中提取链接
            page_links = []
            for a_tag in soup.find_all('a', href=True):
                href = a_tag['href']
                # 将相对路径转换为完整的 URL
                full_url = urljoin(url, href)
                
                # 检查是否为订阅链接
                if self._is_subscription_link(full_url):
                    if full_url not in links:
                        links.append(full_url)
                        logger.info(f'找到订阅链接: {full_url}')
                else:
                    # 收集页面链接，用于后续深度爬取
                    if full_url not in page_links and self._is_relevant_link(full_url):
                        page_links.append(full_url)
            
            # 3. 从文本内容中提取链接
            text_content = soup.get_text()
            url_pattern = re.compile(r'https?://[^<>"\']+')
            for match in url_pattern.findall(text_content):
                if self._is_subscription_link(match) and match not in links:
                    links.append(match)
                    logger.info(f'找到订阅链接: {match}')
            
            # 4. 如果没有找到订阅链接，进行深度爬取
            if not links and current_depth < max_depth:
                logger.info(f'未在 {url} 找到订阅链接，开始深度爬取...')
                # 限制深度爬取的链接数量
                for page_url in page_links[:5]:
                    logger.info(f'正在深度爬取: {page_url}')
                    # 添加随机延迟，模拟真实用户行为
                    time.sleep(random.uniform(1, 3))
                    deep_links = self.extract_subscription_links(page_url, max_depth, current_depth + 1)
                    for link in deep_links:
                        if link not in links:
                            links.append(link)
                    if links:  # 如果找到链接，停止深度爬取
                        logger.info(f'在深度爬取中找到 {len(links)} 个订阅链接，停止深度爬取')
                        break
            
            # 记录爬取结果
            logger.info(f'爬取 {url} 完成，找到 {len(links)} 个订阅链接')
            
        except Exception as e:
            logger.error(f'爬取 {url} 时出错: {e}')
        
        # 添加随机延迟，避免过快请求
        time.sleep(random.uniform(0.5, 1.5))
        return links
    
    def _extract_links_from_subscription_section(self, soup, base_url):
        """从包含"订阅链接"文字的区域提取订阅链接
        
        Args:
            soup: BeautifulSoup对象
            base_url: 基础URL
            
        Returns:
            订阅链接列表
        """
        links = []
        
        # 查找包含"订阅链接"的所有元素
        subscription_elements = soup.find_all(text=re.compile(r'订阅链接|Subscribe|subscription'))
        
        for element in subscription_elements:
            # 获取包含这个文本的父元素
            parent = element.parent
            
            # 查找父元素及其子元素中的所有链接
            if parent:
                # 查找所有<a>标签
                for a_tag in parent.find_all('a', href=True):
                    href = a_tag['href']
                    full_url = urljoin(base_url, href)
                    # 检查是否为有效的订阅链接（以.txt结尾）
                    if full_url.lower().endswith('.txt'):
                        if full_url not in links:
                            links.append(full_url)
                            logger.info(f'从"订阅链接"区域找到链接: {full_url}')
                
                # 从文本中提取链接（如果链接不是在<a>标签中）
                text = parent.get_text()
                url_pattern = re.compile(r'https?://[^\s<>"\']+')
                for match in url_pattern.findall(text):
                    if match.lower().endswith('.txt'):
                        if match not in links:
                            links.append(match)
                            logger.info(f'从"订阅链接"区域文本中找到链接: {match}')
        
        return links
    
    def _is_subscription_link(self, url):
        """判断是否为订阅链接
        
        Args:
            url: 要判断的URL
            
        Returns:
            bool: 是否为订阅链接
        """
        # 订阅链接关键词列表
        keywords = ['subscribe', 'subscription', '订阅', 'sub', 'vmess', 'v2ray', 'ssr', 'trojan', 'clash', 'sing-box']
        
        # 订阅链接文件扩展名
        extensions = ['.txt', '.yaml', '.yml', '.json']
        
        # 检查URL中是否包含任何关键词或扩展名
        url_lower = url.lower()
        
        # 优先检查文件扩展名，特别是.txt结尾的链接
        if any(url_lower.endswith(ext) for ext in extensions):
            return True
        
        # 然后检查关键词
        return any(keyword in url_lower for keyword in keywords)
    
    def _is_relevant_link(self, url):
        """判断链接是否与订阅相关
        
        Args:
            url: 要判断的URL
            
        Returns:
            bool: 是否为相关链接
        """
        # 相关关键词
        relevant_keywords = ['free', 'node', 'subscribe', 'subscription', '订阅', 'vmess', 'v2ray', 'ssr', 'trojan', 'clash']
        
        # 排除的链接
        excluded_patterns = ['javascript:', 'mailto:', '.pdf', '.jpg', '.png', '.gif']
        
        url_lower = url.lower()
        
        # 检查是否包含相关关键词
        has_relevant = any(keyword in url_lower for keyword in relevant_keywords)
        
        # 检查是否包含排除的模式
        has_excluded = any(pattern in url_lower for pattern in excluded_patterns)
        
        return has_relevant and not has_excluded
    
    def fetch_subscription_content(self, url):
        """获取订阅内容
        
        Args:
            url: 订阅链接URL
            
        Returns:
            str: 订阅内容，失败时返回None
        """
        try:
            # 轮换用户代理
            self.headers['User-Agent'] = random.choice(self.user_agents)
            
            logger.info(f'开始获取订阅内容: {url}')
            
            # 发送请求
            response = requests.get(url, headers=self.headers, timeout=Config.REQUEST_TIMEOUT)
            # 检查响应状态
            response.raise_for_status()
            
            # 验证响应内容是否为订阅内容
            content = response.text
            if self._is_valid_subscription_content(content):
                logger.info(f'成功获取订阅内容，长度: {len(content)}')
                return content
            else:
                logger.warning(f'获取的内容可能不是有效的订阅内容: {url}')
                return None
        except Exception as e:
            logger.error(f'获取订阅内容 {url} 时出错: {e}')
            return None
    
    def _is_valid_subscription_content(self, content):
        """验证订阅内容是否有效
        
        Args:
            content: 订阅内容
            
        Returns:
            bool: 是否为有效的订阅内容
        """
        if not content:
            return False
        
        # 检查是否包含常见的节点格式
        common_patterns = [
            r'vmess://',
            r'ss://',
            r'trojan://',
            r'vless://',
            r'clash://'
        ]
        
        # 检查是否包含至少一个节点格式
        for pattern in common_patterns:
            if re.search(pattern, content):
                return True
        
        # 检查是否为base64编码的内容
        try:
            import base64
            # 尝试解码base64内容
            decoded = base64.b64decode(content.strip())
            return True
        except:
            pass
        
        return False
    
    def save_subscription_content(self, content, file_path):
        """保存订阅内容到文件
        
        Args:
            content: 订阅内容
            file_path: 保存文件路径
            
        Returns:
            bool: 保存是否成功
        """
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            logger.info(f'订阅内容已保存到: {file_path}')
            return True
        except Exception as e:
            logger.error(f'保存订阅内容到 {file_path} 时出错: {e}')
            return False
    
    def extract_subscription_links_concurrent(self, urls, max_depth=2, max_workers=5, timeout=10):
        """并发提取多个URL的订阅链接
        
        Args:
            urls: URL列表
            max_depth: 最大爬取深度
            max_workers: 最大工作线程数
            timeout: 超时时间（秒）
            
        Returns:
            订阅链接列表
        """
        all_links = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # 提交所有任务
            future_to_url = {executor.submit(self.extract_subscription_links, url, max_depth): url for url in urls}
            
            # 处理完成的任务，设置超时
            try:
                for future in as_completed(future_to_url, timeout=timeout):
                    url = future_to_url[future]
                    try:
                        links = future.result()
                        all_links.extend(links)
                        logger.info(f'并发爬取 {url} 完成，找到 {len(links)} 个订阅链接')
                    except Exception as e:
                        logger.error(f'并发爬取 {url} 时出错: {e}')
            except TimeoutError:
                logger.warning(f'并发爬取超时（{timeout}秒），部分任务可能未完成')
        
        # 去重
        unique_links = list(set(all_links))
        logger.info(f'并发爬取完成，总共找到 {len(unique_links)} 个唯一的订阅链接')
        return unique_links
