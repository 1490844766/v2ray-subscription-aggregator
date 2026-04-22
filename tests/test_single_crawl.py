import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.scraper import Scraper
from src.parser import Parser
from config.config import Config

if __name__ == '__main__':
    print('测试单个页面爬取...')
    
    # 测试URL
    test_url = 'https://freev2ray.cc/free-node/2026-4-21-v2ray-node.htm'
    
    # 初始化scraper和parser
    scraper = Scraper()
    parser = Parser()
    
    # 提取订阅链接
    print(f'爬取页面: {test_url}')
    sub_links = scraper.extract_subscription_links(test_url)
    print(f'发现订阅链接数量: {len(sub_links)}')
    
    if sub_links:
        print('发现的订阅链接:')
        for link in sub_links:
            print(f'- {link}')
        
        # 获取订阅内容
        print('\n获取订阅内容...')
        all_subscription_contents = []
        for sub_url in sub_links:
            content = scraper.fetch_subscription_content(sub_url)
            if content:
                print(f'获取到订阅内容，长度: {len(content)}')
                all_subscription_contents.append(content)
        
        # 处理订阅内容
        if all_subscription_contents:
            print('\n处理订阅内容...')
            combined_nodes = parser.combine_subscriptions(all_subscription_contents)
            print(f'合并后节点数量: {len(combined_nodes)}')
            
            if combined_nodes:
                print('生成订阅文件...')
                output_content = parser.to_base64(combined_nodes)
                print(f'生成的订阅文件内容长度: {len(output_content)}')
                
                # 写入文件
                with open(Config.OUTPUT_FILE, 'w', encoding='utf-8') as f:
                    f.write(output_content)
                print(f'成功生成订阅文件: {Config.OUTPUT_FILE}')
            else:
                print('未找到有效的节点')
        else:
            print('未获取到任何订阅内容')
    else:
        print('未发现订阅链接')
    
    print('测试完成')