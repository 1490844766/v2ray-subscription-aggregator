import requests
from bs4 import BeautifulSoup
from config.config import Config

class SearchEngine:
    """搜索引擎类，负责从不同搜索引擎获取搜索结果"""
    
    def __init__(self):
        """初始化搜索引擎实例"""
        # 设置请求超时时间
        self.timeout = Config.REQUEST_TIMEOUT
        # 设置最大搜索结果数量
        self.max_results = Config.MAX_SEARCH_RESULTS
    
    def search(self, keyword, engine):
        """执行搜索操作
        
        Args:
            keyword: 搜索关键词
            engine: 搜索引擎名称 ('bing' 或 'yandex')
            
        Returns:
            搜索结果列表，包含符合条件的URL
        """
        results = []
        # 根据搜索引擎类型执行不同的搜索方法
        if engine == 'bing':
            results.extend(self._search_bing(keyword))
        elif engine == 'yandex':
            results.extend(self._search_yandex(keyword))
        # 限制返回结果数量
        return results[:self.max_results]
    
    def _search_bing(self, keyword):
        """使用Bing搜索引擎执行搜索
        
        Args:
            keyword: 搜索关键词
            
        Returns:
            搜索结果列表
        """
        try:
            # 构建Bing搜索URL
            url = f"https://www.bing.com/search?q={keyword}"
            # 发送请求
            response = requests.get(url, timeout=self.timeout)
            # 解析HTML
            soup = BeautifulSoup(response.text, 'lxml')
            links = []
            # 提取所有链接
            for a in soup.select('a[href]'):
                href = a.get('href')
                # 过滤无效链接和站内链接
                if href and not href.startswith('javascript:') and 'bing.com' not in href and href.startswith('http'):
                    links.append(href)
            return links
        except Exception:
            # 发生异常时返回空列表
            return []
    
    def _search_yandex(self, keyword):
        """使用Yandex搜索引擎执行搜索
        
        Args:
            keyword: 搜索关键词
            
        Returns:
            搜索结果列表
        """
        try:
            # 构建Yandex搜索URL
            url = f"https://yandex.com/search?text={keyword}"
            # 发送请求
            response = requests.get(url, timeout=self.timeout)
            # 解析HTML
            soup = BeautifulSoup(response.text, 'lxml')
            links = []
            # 提取所有链接
            for a in soup.select('a[href]'):
                href = a.get('href')
                # 过滤无效链接和站内链接
                if href and not href.startswith('javascript:') and 'yandex.com' not in href and href.startswith('http'):
                    links.append(href)
            return links
        except Exception:
            # 发生异常时返回空列表
            return []