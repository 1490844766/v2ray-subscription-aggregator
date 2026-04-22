import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.search_engine import SearchEngine
from src.scraper import Scraper

if __name__ == '__main__':
    print('在现实网络上测试爬虫功能...')
    
    # 初始化搜索引擎和爬虫
    search_engine = SearchEngine()
    scraper = Scraper()
    
    # 测试搜索关键词
    keywords = ['vmess订阅']
    engines = ['bing']  # 只测试bing搜索引擎
    
    # 存储所有找到的订阅链接
    all_subscription_links = []
    
    for keyword in keywords:
        print(f'搜索关键词: {keyword}')
        
        for engine in engines:
            print(f'使用 {engine} 搜索引擎...')
            
            # 获取搜索结果
            search_results = search_engine.search(keyword, engine)
            print(f'获取到 {len(search_results)} 个搜索结果')
            
            # 对每个搜索结果进行爬取
            for i, url in enumerate(search_results[:2]):  # 只测试前2个结果
                print(f'测试第 {i+1} 个链接: {url}')
                
                # 提取订阅链接，设置最大深度为1
                subscription_links = scraper.extract_subscription_links(url, max_depth=1)
                print(f'  提取到 {len(subscription_links)} 个订阅链接')
                
                # 添加到总列表
                all_subscription_links.extend(subscription_links)
    
    # 最终去重
    final_unique_links = list(set(all_subscription_links))
    print(f'总共找到 {len(final_unique_links)} 个唯一的订阅链接')
    
    # 保存链接到文件
    output_file = 'subscription_links.txt'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('找到的订阅链接:\n')
        f.write('=' * 80 + '\n')
        for i, link in enumerate(final_unique_links, 1):
            f.write(f'{i}. {link}\n')
    
    print(f'链接已保存到文件: {output_file}')
    print('测试完成')