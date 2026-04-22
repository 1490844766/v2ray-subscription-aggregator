import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.search_engine import SearchEngine
from src.scraper import Scraper

if __name__ == '__main__':
    print('测试优化后的爬虫功能...')
    
    # 初始化搜索引擎和爬虫
    search_engine = SearchEngine()
    scraper = Scraper()
    
    # 1. 搜索测试
    print('\n1. 搜索测试:')
    print('-' * 60)
    
    keywords = ['vmess订阅']
    engines = ['bing']
    
    search_results = []
    for keyword in keywords:
        for engine in engines:
            print(f'搜索关键词: {keyword}')
            results = search_engine.search(keyword, engine)
            search_results.extend(results)
            print(f'获取到 {len(results)} 个搜索结果')
    
    # 去重
    search_results = list(set(search_results))
    print(f'去重后共有 {len(search_results)} 个搜索结果')
    
    # 2. 并发爬取测试
    print('\n2. 并发爬取测试:')
    print('-' * 60)
    
    if search_results:
        # 只测试前3个结果
        test_urls = search_results[:3]
        print(f'测试URL: {test_urls}')
        
        # 并发爬取
        subscription_links = scraper.extract_subscription_links_concurrent(test_urls, max_depth=2, max_workers=3)
        print(f'并发爬取找到 {len(subscription_links)} 个订阅链接')
        
        # 显示找到的订阅链接
        if subscription_links:
            print('\n找到的订阅链接:')
            for i, link in enumerate(subscription_links[:10], 1):  # 只显示前10个
                print(f'{i}. {link}')
            
            # 测试获取订阅内容
            print('\n3. 测试获取订阅内容:')
            print('-' * 60)
            
            for link in subscription_links[:2]:  # 只测试前2个
                print(f'测试链接: {link}')
                content = scraper.fetch_subscription_content(link)
                if content:
                    print(f'成功获取订阅内容，长度: {len(content)}')
                    # 保存到文件
                    filename = link.split('/')[-1] if '/' in link else 'subscription'
                    if not filename.endswith('.txt'):
                        filename += '.txt'
                    save_path = f'test_{filename}'
                    scraper.save_subscription_content(content, save_path)
                else:
                    print('获取订阅内容失败')
    
    print('\n测试完成，请查看 scraper.log 文件了解详细运行情况')