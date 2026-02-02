import requests
from bs4 import BeautifulSoup
import pyotp
import re
import os
import sys
import tkinter as tk
from tkinter import messagebox
import urllib3
import json
from pathlib import Path
import datetime  # 使用import datetime，而不是from datetime import datetime

# ================ Windows环境初始化 ================
def windows_init():
    """Windows环境设置 - 隐藏控制台窗口"""
    if sys.platform == 'win32':
        try:
            import ctypes
            if not sys.stdin.isatty():  # 不是从命令行启动
                ctypes.windll.user32.ShowWindow(
                    ctypes.windll.kernel32.GetConsoleWindow(), 0
                )
        except:
            pass

# ================ 禁用SSL警告 ================
# 禁用urllib3的SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ================ 配置文件处理 ================
CONFIG_FILE = 'qrz_config.json'

def load_config():
    """加载配置文件"""
    config_path = Path(CONFIG_FILE)
    if config_path.exists():
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                # 确保所有必需的键都存在
                required_keys = ['USERNAME', 'PASSWORD', 'SECRET', 'BID', 'LOTW_PW']
                for key in required_keys:
                    if key not in config:
                        config[key] = ''
                return config
        except Exception as e:
            print(f"读取配置文件失败: {e}")
    return {
        'USERNAME': '',
        'PASSWORD': '', 
        'SECRET': '',
        'BID': '',
        'LOTW_PW': ''
    }

def save_config(config):
    """保存配置文件"""
    try:
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"保存配置文件失败: {e}")
        return False

# ================ GUI配置界面 ================
def create_config_gui():
    """创建配置界面"""
    def save_and_exit():
        """保存配置并退出"""
        config = {
            'USERNAME': entry_username.get(),
            'PASSWORD': entry_password.get(),
            'SECRET': entry_secret.get(),
            'BID': entry_bid.get(),
            'LOTW_PW': entry_lotw_pw.get()
        }
        
        # 验证必填项
        if not all([config['USERNAME'], config['PASSWORD'], config['SECRET'], 
                   config['BID'], config['LOTW_PW']]):
            messagebox.showwarning("警告", "请填写所有配置项！")
            return
        
        if save_config(config):
            root.destroy()
            # 启动主程序
            main(config)
        else:
            messagebox.showerror("错误", "保存配置失败！")
    
    def load_existing_config():
        """加载现有配置"""
        config = load_config()
        entry_username.delete(0, tk.END)
        entry_username.insert(0, config.get('USERNAME', ''))
        entry_password.delete(0, tk.END)
        entry_password.insert(0, config.get('PASSWORD', ''))
        entry_secret.delete(0, tk.END)
        entry_secret.insert(0, config.get('SECRET', ''))
        entry_bid.delete(0, tk.END)
        entry_bid.insert(0, config.get('BID', ''))
        entry_lotw_pw.delete(0, tk.END)
        entry_lotw_pw.insert(0, config.get('LOTW_PW', ''))
    
    root = tk.Tk()
    root.title("QRZ/LOTW同步工具 - 配置")
    root.geometry("500x350")
    
    # 设置窗口居中
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    # 创建标签和输入框
    tk.Label(root, text="QRZ用户名:").grid(row=0, column=0, padx=10, pady=5, sticky='w')
    entry_username = tk.Entry(root, width=40)
    entry_username.grid(row=0, column=1, padx=10, pady=5)
    
    tk.Label(root, text="QRZ密码:").grid(row=1, column=0, padx=10, pady=5, sticky='w')
    entry_password = tk.Entry(root, width=40, show="*")
    entry_password.grid(row=1, column=1, padx=10, pady=5)
    
    tk.Label(root, text="TOTP密钥:").grid(row=2, column=0, padx=10, pady=5, sticky='w')
    entry_secret = tk.Entry(root, width=40)
    entry_secret.grid(row=2, column=1, padx=10, pady=5)
    
    tk.Label(root, text="日志薄ID (BID):").grid(row=3, column=0, padx=10, pady=5, sticky='w')
    entry_bid = tk.Entry(root, width=40)
    entry_bid.grid(row=3, column=1, padx=10, pady=5)
    
    tk.Label(root, text="LOTW密码:").grid(row=4, column=0, padx=10, pady=5, sticky='w')
    entry_lotw_pw = tk.Entry(root, width=40, show="*")
    entry_lotw_pw.grid(row=4, column=1, padx=10, pady=5)
    
    # 按钮框架
    button_frame = tk.Frame(root)
    button_frame.grid(row=5, column=0, columnspan=2, pady=20)
    
    tk.Button(button_frame, text="加载配置", command=load_existing_config, width=15).pack(side=tk.LEFT, padx=5)
    tk.Button(button_frame, text="保存并运行", command=save_and_exit, width=15, bg='lightblue').pack(side=tk.LEFT, padx=5)
    tk.Button(button_frame, text="退出", command=root.quit, width=15).pack(side=tk.LEFT, padx=5)
    
    # 加载现有配置
    load_existing_config()
    
    # 绑定回车键
    root.bind('<Return>', lambda event: save_and_exit())
    
    root.mainloop()

# ================ 主程序逻辑 ================
def main(config=None):
    """主程序"""
    if config is None:
        config = load_config()
    
    # 获取配置参数
    USERNAME = config.get('USERNAME')
    PASSWORD = config.get('PASSWORD')
    SECRET = config.get('SECRET')
    BID = config.get('BID')
    LOTW_PW = config.get('LOTW_PW')
    
    # 验证配置
    if not all([USERNAME, PASSWORD, SECRET, BID, LOTW_PW]):
        messagebox.showerror("错误", "配置不完整！请重新配置。")
        create_config_gui()
        return
    
    try:
        # 显示进度窗口
        progress_root = tk.Tk()
        progress_root.withdraw()  # 隐藏主窗口
        
        progress_window = tk.Toplevel(progress_root)
        progress_window.title("QRZ/LOTW同步中...")
        progress_window.geometry("400x150")
        
        # 居中显示
        progress_window.update_idletasks()
        width = progress_window.winfo_width()
        height = progress_window.winfo_height()
        x = (progress_window.winfo_screenwidth() // 2) - (width // 2)
        y = (progress_window.winfo_screenheight() // 2) - (height // 2)
        progress_window.geometry(f'{width}x{height}+{x}+{y}')
        
        status_label = tk.Label(progress_window, text="正在初始化...", font=('微软雅黑', 10))
        status_label.pack(pady=20)
        
        progress_bar = tk.Frame(progress_window, height=4, bg='lightgray')
        progress_bar.pack(fill=tk.X, padx=50, pady=10)
        
        progress_fill = tk.Frame(progress_bar, height=4, bg='blue', width=0)
        progress_fill.pack(anchor='w')
        
        progress_window.update()
        
        # ================ 你的原有代码（添加了verify=False） ================
        UserAgent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        login_headers = {
            "User-Agent": UserAgent,
            "Accept": "application/json, text/javascript, */*; q=0.01",
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Requested-With": "XMLHttpRequest",
        }

        # 初始化会话 - 添加verify=False禁用SSL验证
        status_label.config(text="正在连接QRZ网站...")
        progress_fill.config(width=20)
        progress_window.update()
        
        session = requests.Session()
        response = session.get("https://www.qrz.com/login", verify=False)  # 禁用SSL验证
        
        status_label.config(text="解析登录页面...")
        progress_fill.config(width=40)
        progress_window.update()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        script_text = ''.join(script.text for script in soup.find_all('script') if 'loginTicket' in script.text)
        match = re.search(r"loginTicket': '([a-zA-Z0-9]+)'", script_text)
        login_ticket = match.group(1) if match else None
        
        if not login_ticket:
            raise Exception("无法获取登录票据")
        
        # 第一步：提交用户名
        status_label.config(text="提交用户名...")
        progress_fill.config(width=60)
        progress_window.update()
        
        step1_data = {
            'loginTicket': login_ticket,
            'username': USERNAME,
            'step': 1
        }
        response_step1 = session.post('https://www.qrz.com/login-handshake', 
                                     headers=login_headers, 
                                     data=step1_data,
                                     verify=False)  # 禁用SSL验证
        response_step1_data = response_step1.json()

        # 第二步：提交密码
        status_label.config(text="提交密码...")
        progress_fill.config(width=80)
        progress_window.update()
        
        step2_data = {
            'loginTicket': login_ticket,
            'username': USERNAME,
            'password': PASSWORD,
            'step': 2
        }
        response_step2 = session.post('https://www.qrz.com/login-handshake', 
                                     headers=login_headers, 
                                     data=step2_data,
                                     verify=False)  # 禁用SSL验证
        response_step2_data = response_step2.json()

        # 二次验证
        status_label.config(text="进行二次验证...")
        progress_fill.config(width=100)
        progress_window.update()
        
        totp = pyotp.TOTP(SECRET)
        otp_code = totp.now()
        two_factor_data = {
            "login_ref": "https://www.qrz.com/",
            "username": USERNAME,
            "password": PASSWORD,
            "2fcode": otp_code,
            "target": "/",
            "flush": "1"
        }
        response_step3 = session.post("https://www.qrz.com/login", 
                                     headers=login_headers, 
                                     data=two_factor_data,
                                     verify=False)  # 禁用SSL验证
        
        # 下载LOTW数据
        status_label.config(text="下载LOTW数据...")
        progress_fill.config(width=120)
        progress_window.update()
        
        url = f"https://logbook.qrz.com?op=lotw_get_all&bid={BID}&lotw_pw={LOTW_PW}&sbook=0&lotw_dl_type=new"
        lotw_response = session.get(url, headers=login_headers, verify=False)  # 禁用SSL验证
        
        # 保存结果
        status_label.config(text="保存数据...")
        progress_fill.config(width=150)
        progress_window.update()
        
        # 使用datetime模块 - 注意这里使用的是datetime.datetime.now()
        current_time = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        output_filename = f"LOTW_{USERNAME}_{BID}_{current_time}.txt"
        with open(output_filename, 'w', encoding='utf-8') as f:
            f.write(lotw_response.text)
        
        # 关闭进度窗口
        progress_window.destroy()
        progress_root.destroy()
        
        # 显示结果
        current_time_display = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        result_text = f"""
✅ QRZ/LOTW同步完成！

📋 同步信息：
• 用户名: {USERNAME}
• 日志薄ID: {BID}
• 同步时间: {current_time_display}
• 文件大小: {len(lotw_response.text)} 字节
• 保存位置: {output_filename}

✅ 数据已成功下载并保存。
"""
        
        # 创建结果窗口
        result_root = tk.Tk()
        result_root.title("同步完成")
        result_root.geometry("500x300")
        
        # 居中显示
        result_root.update_idletasks()
        width = result_root.winfo_width()
        height = result_root.winfo_height()
        x = (result_root.winfo_screenwidth() // 2) - (width // 2)
        y = (result_root.winfo_screenheight() // 2) - (height // 2)
        result_root.geometry(f'{width}x{height}+{x}+{y}')
        
        tk.Label(result_root, text="✅ 同步完成", font=('微软雅黑', 14, 'bold'), 
                fg='green').pack(pady=10)
        
        text_widget = tk.Text(result_root, height=10, width=60)
        text_widget.pack(padx=10, pady=10)
        text_widget.insert(tk.END, result_text)
        text_widget.config(state=tk.DISABLED)
        
        def open_file():
            try:
                os.startfile(output_filename)
            except:
                messagebox.showinfo("打开文件", f"文件位置:\n{os.path.abspath(output_filename)}")
        
        def close_app():
            result_root.destroy()
        
        button_frame = tk.Frame(result_root)
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="打开文件", command=open_file, width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="关闭", command=close_app, width=15).pack(side=tk.LEFT, padx=5)
        # 只保留打开文件按钮
        tk.Button(button_frame, text="打开文件", command=open_file, width=15).pack(side=tk.LEFT, padx=5)

        # 禁用窗口的关闭按钮（右上角的X按钮）
        result_root.protocol("WM_DELETE_WINDOW", lambda: None)

        # 添加5秒后自动关闭的定时器
        result_root.after(5000, close_app)

        # 可选：添加显示倒计时的标签
        countdown_label = tk.Label(result_root, text="窗口将在 5 秒后自动关闭...", font=('微软雅黑', 10))
        countdown_label.pack(pady=5)

        # 更新倒计时显示
        def update_countdown(seconds_left):
            if seconds_left > 0:
                countdown_label.config(text=f"窗口将在 {seconds_left} 秒后自动关闭...")
                result_root.after(1000, update_countdown, seconds_left - 1)
            else:
                countdown_label.config(text="正在关闭...")

        # 启动倒计时
        result_root.after(100, update_countdown, 4)  # 延迟100ms开始，显示4秒倒计时（第5秒关闭）
        result_root.mainloop()
        
        
        
        
        
        
        
        
        
        
        result_root.mainloop()
        
    except Exception as e:
        # 错误处理
        try:
            progress_window.destroy()
            progress_root.destroy()
        except:
            pass
        
        error_msg = f"""
❌ 同步失败！

错误信息: {str(e)}

可能的原因：
1. 网络连接问题
2. QRZ网站暂时不可用
3. 用户名/密码错误
4. TOTP密钥不正确
5. 网络防火墙阻挡

请检查：
• 网络连接是否正常
• 用户名、密码、TOTP密钥是否正确
• 是否可以访问 https://www.qrz.com
"""
        
        error_root = tk.Tk()
        error_root.withdraw()
        messagebox.showerror("同步失败", error_msg)
        error_root.destroy()

# ================ 主入口 ================
if __name__ == "__main__":
    # Windows环境初始化
    windows_init()
    
    # 检查是否有有效配置
    config = load_config()
    has_valid_config = all([config.get('USERNAME'), config.get('PASSWORD'), 
                           config.get('SECRET'), config.get('BID'), config.get('LOTW_PW')])
    
    if not has_valid_config:
        # 显示配置界面
        create_config_gui()
    else:
        # 直接运行主程序
        main(config)