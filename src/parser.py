import base64
import re

class Parser:
    """订阅解析器类，负责处理订阅内容的解析和转换"""
    
    @staticmethod
    def parse_content(content):
        """解析订阅内容
        
        Args:
            content: 订阅内容字符串
            
        Returns:
            解析后的节点列表
        """
        lines = []
        if not content:
            return lines
        
        try:
            # 尝试base64解码
            decoded = base64.b64decode(content).decode('utf-8')
            lines = [line.strip() for line in decoded.split('\n') if line.strip()]
        except:
            # 解码失败时直接按行分割
            lines = [line.strip() for line in content.split('\n') if line.strip()]
        
        # 支持的协议列表
        valid_protocols = ['vmess://', 'vless://', 'ss://', 'ssr://', 'trojan://', 'tuic://', 'hysteria://']
        filtered_lines = []
        # 过滤出有效的节点
        for line in lines:
            if any(line.startswith(protocol) for protocol in valid_protocols):
                filtered_lines.append(line)
        
        return filtered_lines
    
    @staticmethod
    def combine_subscriptions(subscription_list):
        """合并多个订阅内容
        
        Args:
            subscription_list: 订阅内容列表
            
        Returns:
            合并去重后的节点列表
        """
        all_nodes = []
        # 使用集合去重
        seen = set()
        for content in subscription_list:
            if content:
                # 解析每个订阅内容
                nodes = Parser.parse_content(content)
                for node in nodes:
                    if node not in seen:
                        seen.add(node)
                        all_nodes.append(node)
        return all_nodes
    
    @staticmethod
    def to_base64(nodes):
        """将节点列表转换为base64格式
        
        Args:
            nodes: 节点列表
            
        Returns:
            base64编码的订阅内容
        """
        # 将节点列表合并为字符串
        content = '\n'.join(nodes)
        # 编码为base64
        return base64.b64encode(content.encode('utf-8')).decode('utf-8')
    
    @staticmethod
    def to_plain_text(nodes):
        """将节点列表转换为原始文本格式
        
        Args:
            nodes: 节点列表
            
        Returns:
            原始文本格式的订阅内容
        """
        # 将节点列表合并为字符串，每个节点占一行
        return '\n'.join(nodes)
