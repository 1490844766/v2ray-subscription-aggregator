import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.search_engine import SearchEngine
from src.scraper import Scraper

if __name__ == '__main__':
    print('=== 实际网络爬取测试 ===')
    print('开始测试优化后的爬虫功能...')
    
    # 初始化搜索引擎和爬虫
    search_engine = SearchEngine()
    scraper = Scraper()
    
    # 测试搜索关键词
    keywords = ['vmess订阅', '免费v2ray节点', 'clash订阅']
    engines = ['bing']  # 只测试bing搜索引擎
    
    # 存储所有找到的订阅链接
    all_subscription_links = []
    
    for keyword in keywords:
        print(f'\n=== 搜索关键词: {keyword} ===')
        print('-' * 60)
        
        for engine in engines:
            print(f'使用 {engine} 搜索引擎...')
            
            # 获取搜索结果
            search_results = search_engine.search(keyword, engine)
            print(f'获取到 {len(search_results)} 个搜索结果')
            
            # 对每个搜索结果进行爬取
            for i, url in enumerate(search_results[:3]):  # 只测试前3个结果
                print(f'\n测试第 {i+1} 个链接: {url}')
                
                # 提取订阅链接，设置最大深度为2
                subscription_links = scraper.extract_subscription_links(url, max_depth=2)
                print(f'  提取到 {len(subscription_links)} 个订阅链接')
                
                # 显示找到的订阅链接
                if subscription_links:
                    print('  找到的订阅链接:')
                    for j, link in enumerate(subscription_links[:5], 1):  # 只显示前5个
                        print(f'  {j}. {link}')
                
                # 添加到总列表
                all_subscription_links.extend(subscription_links)
    
    # 最终去重
    final_unique_links = list(set(all_subscription_links))
    print(f'\n=== 测试结果 ===')
    print(f'总共找到 {len(final_unique_links)} 个唯一的订阅链接')
    
    # 过滤出以.txt结尾的标准订阅链接
    txt_subscription_links = [link for link in final_unique_links if link.lower().endswith('.txt')]
    print(f'其中以.txt结尾的标准订阅链接: {len(txt_subscription_links)} 个')
    
    if txt_subscription_links:
        print('\n标准订阅链接:')
        for i, link in enumerate(txt_subscription_links, 1):
            print(f'{i}. {link}')
        
        # 测试获取和保存前2个标准订阅链接的内容
        for i, test_link in enumerate(txt_subscription_links[:2], 1):
            print(f'\n测试获取第 {i} 个订阅内容: {test_link}')
            content = scraper.fetch_subscription_content(test_link)
            
            if content:
                print(f'成功获取订阅内容，长度: {len(content)}')
                # 保存到文件
                filename = f'subscription_{i}.txt'
                scraper.save_subscription_content(content, filename)
                
                # 显示文件内容预览
                print('文件内容预览:')
                with open(filename, 'r', encoding='utf-8') as f:
                    lines = f.readlines()[:5]  # 只显示前5行
                    for line in lines:
                        print(line.strip())
                    if len(lines) >= 5:
                        print('... (更多内容)')
            else:
                print('获取订阅内容失败')
    else:
        print('未找到以.txt结尾的标准订阅链接')
    
    # 保存所有找到的链接到文件
    output_file = 'subscription_links_real_test.txt'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('找到的订阅链接:\n')
        f.write('=' * 80 + '\n')
        for i, link in enumerate(final_unique_links, 1):
            f.write(f'{i}. {link}\n')
    
    print(f'\n所有链接已保存到文件: {output_file}')
    print('\n=== 测试完成 ===')
    print('请查看 scraper.log 文件了解详细运行情况')