from flask import Flask, send_file, jsonify, render_template_string
import os
from config.config import Config
from src.scheduler import ScheduledTask

app = Flask(__name__)

@app.route('/')
def index():
    # 检查订阅文件是否存在
    file_exists = os.path.exists(Config.OUTPUT_FILE)
    file_size = 0
    if file_exists:
        file_size = os.path.getsize(Config.OUTPUT_FILE)
    
    # 获取历史文件列表
    history_files = ScheduledTask.get_history_files()
    
    return render_template_string('''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>V2Ray订阅聚合服务</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            body {
                font-family: Arial, sans-serif;
                background-color: #f5f5f5;
                min-height: 100vh;
            }
            .layout {
                display: flex;
                min-height: 100vh;
            }
            .sidebar {
                width: 300px;
                background: white;
                border-right: 1px solid #dee2e6;
                padding: 20px;
                overflow-y: auto;
            }
            .main {
                flex: 1;
                padding: 40px;
                display: flex;
                flex-direction: column;
                align-items: center;
            }
            .sidebar h2 {
                color: #333;
                font-size: 18px;
                margin-bottom: 20px;
                padding-bottom: 10px;
                border-bottom: 2px solid #007bff;
            }
            .history-list {
                list-style: none;
            }
            .history-item {
                padding: 12px 15px;
                margin-bottom: 10px;
                background-color: #f8f9fa;
                border-radius: 5px;
                border-left: 3px solid #007bff;
                cursor: pointer;
                transition: all 0.2s;
            }
            .history-item:hover {
                background-color: #e9ecef;
                transform: translateX(5px);
            }
            .history-item.active {
                border-left-color: #28a745;
                background-color: #d4edda;
            }
            .history-item .filename {
                font-weight: bold;
                color: #333;
                font-size: 14px;
                margin-bottom: 5px;
            }
            .history-item .filetime {
                font-size: 12px;
                color: #666;
            }
            .history-item .filesize {
                font-size: 11px;
                color: #999;
                margin-top: 3px;
            }
            .container {
                background: white;
                padding: 40px;
                border-radius: 10px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                max-width: 700px;
                width: 100%;
            }
            h1 {
                color: #333;
                text-align: center;
                margin-bottom: 30px;
            }
            h2 {
                color: #555;
                margin-top: 30px;
                font-size: 18px;
            }
            .btn {
                display: block;
                width: 200px;
                margin: 20px auto;
                padding: 15px 30px;
                color: white;
                text-align: center;
                text-decoration: none;
                border-radius: 5px;
                font-size: 18px;
                cursor: pointer;
                border: none;
            }
            .download-btn {
                background-color: #007bff;
            }
            .download-btn:hover {
                background-color: #0056b3;
            }
            .crawl-btn {
                background-color: #28a745;
            }
            .crawl-btn:hover {
                background-color: #218838;
            }
            .crawl-btn:disabled {
                background-color: #6c757d;
                cursor: not-allowed;
            }
            .info {
                text-align: center;
                color: #666;
                margin-top: 20px;
            }
            .status {
                text-align: center;
                margin: 20px 0;
                padding: 10px;
                border-radius: 5px;
            }
            .status.success {
                background-color: #d4edda;
                color: #155724;
                border: 1px solid #c3e6cb;
            }
            .status.error {
                background-color: #f8d7da;
                color: #721c24;
                border: 1px solid #f5c6cb;
            }
            .file-info {
                text-align: center;
                margin: 20px 0;
                padding: 15px;
                background-color: #f8f9fa;
                border-radius: 5px;
                border: 1px solid #dee2e6;
            }
            .log-container {
                margin-top: 30px;
                padding: 20px;
                background-color: #f8f9fa;
                border-radius: 5px;
                border: 1px solid #dee2e6;
                max-height: 300px;
                overflow-y: auto;
            }
            .log-container h3 {
                margin-top: 0;
                color: #555;
            }
            .log-entry {
                font-family: monospace;
                font-size: 12px;
                line-height: 1.4;
                margin: 5px 0;
            }
            .log-error {
                color: #dc3545;
            }
            .log-warning {
                color: #ffc107;
            }
            .log-info {
                color: #17a2b8;
            }
            .empty-history {
                text-align: center;
                color: #999;
                padding: 20px;
                font-size: 14px;
            }
            .no-sidebar {
                width: 100%;
            }
        </style>
    </head>
    <body>
        <div class="layout">
            <div class="sidebar" id="sidebar" style="display: none;">
                <h2>历史爬取文件</h2>
                <ul class="history-list" id="historyList">
                    <li class="empty-history">加载中...</li>
                </ul>
            </div>
            <div class="main">
                <div class="container">
                    <h1>V2Ray订阅聚合服务</h1>
                    
                    <div class="file-info">
                        <h2>订阅文件状态</h2>
                        {% if file_exists %}
                        <p>订阅文件已生成</p>
                        <p>文件大小: {{ file_size }} bytes</p>
                        {% else %}
                        <p>订阅文件暂未生成</p>
                        {% endif %}
                    </div>
                    
                    <p class="info">点击下方按钮下载聚合后的订阅内容</p>
                    <a href="/subscribe" class="btn download-btn" id="downloadBtn">下载订阅</a>
                    <button class="btn crawl-btn" id="crawlBtn">立即爬取</button>
                    <div id="status" class="status" style="display: none;"></div>
                    
                    <div class="log-container">
                        <h3>最近日志</h3>
                        <div id="log-content">加载中...</div>
                    </div>
                    
                    <p class="info">订阅内容每日自动更新</p>
                </div>
            </div>
        </div>
        <script>
            // 当前选中的文件
            let selectedFile = null;
            
            // 加载历史文件列表
            function loadHistory() {
                fetch('/api/history')
                    .then(response => response.json())
                    .then(data => {
                        const historyList = document.getElementById('historyList');
                        const sidebar = document.getElementById('sidebar');
                        
                        if (data.files && data.files.length > 0) {
                            sidebar.style.display = 'block';
                            let html = '';
                            data.files.forEach((file, index) => {
                                const isActive = index === 0 ? 'active' : '';
                                html += `<li class="history-item ${isActive}" onclick="selectFile('${file.path}', '${file.name}', this)">
                                    <div class="filename">${file.name}</div>
                                    <div class="filetime">${file.modified_time}</div>
                                    <div class="filesize">${formatSize(file.size)}</div>
                                </li>`;
                            });
                            historyList.innerHTML = html;
                            // 默认选中第一个文件
                            if (data.files.length > 0) {
                                selectedFile = {path: data.files[0].path, name: data.files[0].name};
                            }
                        } else {
                            sidebar.style.display = 'none';
                            historyList.innerHTML = '<li class="empty-history">暂无历史文件</li>';
                        }
                    })
                    .catch(error => {
                        console.error('加载历史文件失败:', error);
                        document.getElementById('sidebar').style.display = 'none';
                    });
            }
            
            // 格式化文件大小
            function formatSize(bytes) {
                if (bytes < 1024) return bytes + ' B';
                if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
                return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
            }
            
            // 选择历史文件
            function selectFile(path, name, element) {
                // 移除其他选中状态
                document.querySelectorAll('.history-item').forEach(item => {
                    item.classList.remove('active');
                });
                // 添加选中状态
                element.classList.add('active');
                // 更新下载按钮
                document.getElementById('downloadBtn').href = '/download/' + encodeURIComponent(path);
                document.getElementById('downloadBtn').textContent = '下载: ' + name;
                selectedFile = {path: path, name: name};
            }
            
            // 加载日志
            function loadLog() {
                fetch('/api/log')
                    .then(response => response.json())
                    .then(data => {
                        const logContent = document.getElementById('log-content');
                        if (data.logs && data.logs.length > 0) {
                            let html = '';
                            data.logs.forEach(log => {
                                let className = 'log-info';
                                if (log.includes('ERROR')) {
                                    className = 'log-error';
                                } else if (log.includes('WARNING')) {
                                    className = 'log-warning';
                                }
                                html += `<div class="log-entry ${className}">${log}</div>`;
                            });
                            logContent.innerHTML = html;
                        } else {
                            logContent.innerHTML = '暂无日志';
                        }
                    })
                    .catch(error => {
                        document.getElementById('log-content').innerHTML = '加载日志失败';
                    });
            }
            
            // 页面加载时加载历史文件和日志
            window.onload = function() {
                loadHistory();
                loadLog();
            };
            
            // 点击爬取按钮
            document.getElementById('crawlBtn').addEventListener('click', function() {
                const btn = this;
                const statusDiv = document.getElementById('status');
                
                btn.disabled = true;
                btn.textContent = '爬取中...';
                statusDiv.style.display = 'block';
                statusDiv.className = 'status';
                statusDiv.textContent = '正在执行爬取任务，请稍候...';
                
                fetch('/api/crawl')
                    .then(response => response.json())
                    .then(data => {
                        if (data.status === 'success') {
                            statusDiv.className = 'status success';
                            statusDiv.textContent = data.message;
                            // 重新加载历史文件
                            loadHistory();
                        } else {
                            statusDiv.className = 'status error';
                            statusDiv.textContent = data.message;
                        }
                        // 重新加载日志
                        loadLog();
                    })
                    .catch(error => {
                        statusDiv.className = 'status error';
                        statusDiv.textContent = '爬取任务执行失败，请检查网络连接';
                    })
                    .finally(() => {
                        setTimeout(() => {
                            btn.disabled = false;
                            btn.textContent = '立即爬取';
                        }, 2000);
                    });
            });
        </script>
    </body>
    </html>
    ''', file_exists=file_exists, file_size=file_size)

@app.route('/subscribe')
def subscribe():
    latest_file = ScheduledTask.get_latest_file()
    if latest_file and os.path.exists(latest_file):
        return send_file(latest_file, as_attachment=True, mimetype='text/plain', download_name='subscriptions.txt')
    elif os.path.exists(Config.OUTPUT_FILE):
        return send_file(Config.OUTPUT_FILE, as_attachment=True, mimetype='text/plain', download_name='subscriptions.txt')
    else:
        return '订阅文件暂未生成，请稍后再试', 404

@app.route('/download/<path:filename>')
def download_file(filename):
    if os.path.exists(filename):
        filename_only = os.path.basename(filename)
        return send_file(filename, as_attachment=True, mimetype='text/plain', download_name=filename_only)
    else:
        return '文件不存在', 404

@app.route('/api/status')
def status():
    exists = os.path.exists(Config.OUTPUT_FILE)
    return jsonify({
        'status': 'ready' if exists else 'not_ready',
        'file_exists': exists,
        'file_path': Config.OUTPUT_FILE
    })

@app.route('/api/crawl')
def crawl():
    try:
        task = ScheduledTask()
        task.run()
        return jsonify({
            'status': 'success',
            'message': '爬取任务已开始执行'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'爬取任务执行失败: {str(e)}'
        }), 500

@app.route('/api/log')
def get_log():
    try:
        log_file = 'scraper.log'
        if os.path.exists(log_file):
            with open(log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                # 只返回最近的50行日志
                recent_logs = lines[-50:]
                # 去除换行符
                recent_logs = [line.strip() for line in recent_logs]
            return jsonify({
                'status': 'success',
                'logs': recent_logs
            })
        else:
            return jsonify({
                'status': 'success',
                'logs': []
            })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'获取日志失败: {str(e)}'
        }), 500

@app.route('/api/history')
def get_history():
    try:
        files = ScheduledTask.get_history_files()
        return jsonify({
            'status': 'success',
            'files': files
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'获取历史文件失败: {str(e)}'
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
