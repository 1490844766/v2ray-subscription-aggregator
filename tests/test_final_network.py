import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.search_engine import SearchEngine
from src.scraper import Scraper

if __name__ == '__main__':
    print('=== 最终实际网络爬取测试 ===')
    print('开始测试优化后的爬虫功能...')
    
    # 初始化搜索引擎和爬虫
    search_engine = SearchEngine()
    scraper = Scraper()
    
    # 测试搜索关键词
    keywords = ['vmess订阅']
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
                filename = f'final_subscription_{i}.txt'
                success = scraper.save_subscription_content(content, filename)
                if success:
                    print(f'订阅内容已保存到: {filename}')
                    
                    # 显示文件内容预览
                    print('文件内容预览:')
                    try:
                        with open(filename, 'r', encoding='utf-8') as f:
                            lines = f.readlines()[:3]  # 只显示前3行
                            for line in lines:
                                print(line.strip())
                            if len(lines) >= 3:
                                print('... (更多内容)')
                    except Exception as e:
                        print(f'读取文件时出错: {e}')
            else:
                print('获取订阅内容失败')
    else:
        print('未找到以.txt结尾的标准订阅链接')
        
        # 如果没有找到标准订阅链接，测试一些已知的标准链接
        print('\n测试已知的标准订阅链接:')
        known_links = [
            'https://node.proxygithub.com/uploads/2026/04/0-20260403.txt'
        ]
        
        for link in known_links:
            print(f'\n测试链接: {link}')
            # 测试是否被识别为订阅链接
            is_sub = scraper._is_subscription_link(link)
            print(f'  是否被识别为订阅链接: {is_sub}')
            
            if is_sub:
                # 测试获取订阅内容
                content = scraper.fetch_subscription_content(link)
                if content:
                    print(f'  成功获取订阅内容，长度: {len(content)}')
                    # 保存到文件
                    filename = 'known_subscription.txt'
                    success = scraper.save_subscription_content(content, filename)
                    if success:
                        print(f'  订阅内容已保存到: {filename}')
                else:
                    print('  获取订阅内容失败')
    
    # 保存所有找到的链接到文件
    output_file = 'final_subscription_links.txt'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('找到的订阅链接:\n')
        f.write('=' * 80 + '\n')
        for i, link in enumerate(final_unique_links, 1):
            f.write(f'{i}. {link}\n')
    
    print(f'\n所有链接已保存到文件: {output_file}')
    print('\n=== 测试完成 ===')
    print('请查看 scraper.log 文件了解详细运行情况')