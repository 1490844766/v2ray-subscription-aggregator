import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.search_engine import SearchEngine
from src.scraper import Scraper

if __name__ == '__main__':
    print('在现实网络上测试爬虫功能...')
    print('=' * 80)
    
    # 初始化搜索引擎和爬虫
    search_engine = SearchEngine()
    scraper = Scraper()
    
    # 测试搜索关键词
    keywords = ['vmess订阅', '免费v2ray节点', 'clash订阅']
    engines = ['bing']  # 只测试bing搜索引擎
    
    # 存储所有找到的订阅链接
    all_subscription_links = []
    
    for keyword in keywords:
        print(f'\n搜索关键词: {keyword}')
        print('-' * 60)
        
        for engine in engines:
            print(f'使用 {engine} 搜索引擎...')
            
            # 获取搜索结果
            search_results = search_engine.search(keyword, engine)
            print(f'获取到 {len(search_results)} 个搜索结果')
            
            # 对每个搜索结果进行爬取
            total_subscription_links = []
            
            for i, url in enumerate(search_results[:3]):  # 只测试前3个结果
                print(f'\n测试第 {i+1} 个链接: {url}')
                
                # 提取订阅链接，设置最大深度为2
                subscription_links = scraper.extract_subscription_links(url, max_depth=2)
                print(f'  提取到 {len(subscription_links)} 个订阅链接')
                
                if subscription_links:
                    for j, link in enumerate(subscription_links[:2]):  # 只显示前2个订阅链接
                        try:
                            print(f'  {j+1}. {link}')
                        except UnicodeEncodeError:
                            # 处理编码错误
                            link_str = str(link.encode('utf-8', 'replace'), 'utf-8')
                            print(f'  {j+1}. {link_str}')
                        
                        # 测试获取订阅内容
                        content = scraper.fetch_subscription_content(link)
                        if content:
                            try:
                                print(f'     [成功] 成功获取订阅内容，长度: {len(content)}')
                            except UnicodeEncodeError:
                                print('     [成功] 成功获取订阅内容')
                        else:
                            print(f'     [失败] 获取订阅内容失败')
                
                total_subscription_links.extend(subscription_links)
            
            # 去重
            unique_links = list(set(total_subscription_links))
            print(f'\n总共找到 {len(unique_links)} 个唯一的订阅链接')
            
            # 添加到总列表
            all_subscription_links.extend(unique_links)
    
    # 最终去重
    final_unique_links = list(set(all_subscription_links))
    print(f'\n' + '=' * 80)
    print(f'所有关键词总共找到 {len(final_unique_links)} 个唯一的订阅链接')
    
    # 保存链接到文件
    output_file = 'subscription_links.txt'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('找到的订阅链接:\n')
        f.write('=' * 80 + '\n')
        for i, link in enumerate(final_unique_links, 1):
            f.write(f'{i}. {link}\n')
    
    print(f'\n链接已保存到文件: {output_file}')
    print('测试完成')