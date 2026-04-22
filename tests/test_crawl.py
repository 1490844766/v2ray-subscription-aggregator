import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.search_engine import SearchEngine
from src.scraper import Scraper

if __name__ == '__main__':
    print('测试搜索功能...')
    search_engine = SearchEngine()
    
    # 测试搜索功能
    keyword = 'vmess订阅'
    engine = 'bing'
    print(f'搜索关键词: {keyword}')
    search_results = search_engine.search(keyword, engine)
    print(f'搜索结果数量: {len(search_results)}')
    
    if search_results:
        print('前5个搜索结果:')
        for i, url in enumerate(search_results[:5]):
            print(f'{i+1}. {url}')
        
        # 测试爬取功能
        print('\n测试爬取功能...')
        scraper = Scraper()
        test_url = search_results[0]
        print(f'测试爬取 URL: {test_url}')
        
        try:
            sub_links = scraper.extract_subscription_links(test_url)
            print(f'发现订阅链接数量: {len(sub_links)}')
            
            if sub_links:
                print('发现的订阅链接:')
                for link in sub_links:
                    print(f'- {link}')
                    
                # 测试获取订阅内容
                print('\n测试获取订阅内容...')
                try:
                    content = scraper.fetch_subscription_content(sub_links[0])
                    if content:
                        print(f'获取到订阅内容，长度: {len(content)}')
                        print('前200个字符:')
                        print(content[:200])
                    else:
                        print('未获取到订阅内容')
                except Exception as e:
                    print(f'获取订阅内容时出错: {e}')
            else:
                print('未发现订阅链接')
        except Exception as e:
            print(f'爬取时出错: {e}')
    else:
        print('未获取到搜索结果')
    
    print('测试完成')