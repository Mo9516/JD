# -*- coding: utf-8 -*-
"""
Created on Sat Nov 30 18:07:57 2024

@author: ThinkPad
"""
import csv
import threading
import tkinter as tk
from tkinter import messagebox
from DrissionPage import ChromiumPage
import time
from openpyxl import Workbook

# 创建一个Excel工作簿
wb = Workbook()
ws = wb.active
# 设置表头
ws.append(['商品标题', '商品价格', '评论信息', '店铺名字', '折扣信息'])

# 爬虫运行状态标志  全局变量
running = True

# 缓慢打印文本的函数
def slow_print(text, text_output, delay=500):
    def print_line(line, text_output):
        text_output.insert(tk.END, line)
        text_output.see(tk.END)
        root.update_idletasks()

    for line in text.split('\n'):
        if running:  # 只有在爬虫运行时才打印
            root.after(delay, print_line, line, text_output)

# 处理单个商品的函数
def process_product(li, ws, text_output):
    global running
    if not running:
        return
    try:
        title = li.ele('css:.p-name a em').text
        price = li.ele('css:.p-price strong i').text
        pl = li.ele('css:.p-commit strong').text
        dname = li.ele('css:.p-shop span').text.strip() or '无店铺'
        zk = li.ele('css:.p-icons i').text.strip() or '无折扣'
    except Exception:
        dname = '无店铺'
        zk = '无折扣'
    data = [title, price, pl, dname, zk]
    ws.append(data)
    data_str = str(data) + '\n'
    slow_print(data_str, text_output)

# 线程的目标函数
def thread_crawl(keyword, page_count, filename, status_label, save_format, text_output):
    global running
    running = True
    dp = ChromiumPage()
    dp.get('https://www.jd.com/')
    time.sleep(6)
    dp.ele('css:#key').input(keyword)
    dp.ele('css:.button').click()
    
    base_wait_time = 37
    threads = []
    for page in range(1, page_count + 1):
        if not running:
            break
        wait_time = base_wait_time + (page - 1) * 25
        status_label.config(text=f"页数: {page}/{page_count}, 总等待时间: {wait_time}秒")
        root.update()
        
        dp.scroll.to_bottom()
        lis = dp.eles('css:.gl-item')
        time.sleep(7)
        
        for li in lis:
            thread = threading.Thread(target=process_product, args=(li, ws, text_output))
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()
        
        try:
            dp.ele('css:.pn-next').click()
        except Exception as e:
            print(f"无法点击下一页: {e}")
            messagebox.showinfo("提示", "网络较差，请刷新读取！")
            break

    if running:
        save_data(filename, save_format)

# 保存数据的函数
def save_data(filename, save_format):
    if save_format == 'Excel':
        save_path = f"{filename}.xlsx"
        wb.save(save_path)
        messagebox.showinfo("完成", f"爬取完成，文件已保存为 {save_path}")
    elif save_format == 'CSV':
        save_path = f"{filename}.csv"
        with open(save_path, 'w', newline='', encoding='utf-8-sig') as file:
            writer = csv.writer(file)
            for row in ws.iter_rows(values_only=True):
                writer.writerow(row)
        messagebox.showinfo("完成", f"爬取完成，文件已保存为 {save_path}")

# 刷新按钮的回调函数
def refresh_crawl():
    global running
    running = False
    ws.delete_rows(2, ws.max_row)
    text_output.delete('1.0', tk.END)
    status_label.config(text="总等待时间: 0秒")

# GUI部分
root = tk.Tk()
root.title("京东商品数据爬取工具")

# 搜索框
label_keyword = tk.Label(root, text="搜索关键字：")
label_keyword.pack()
entry_keyword = tk.Entry(root)
entry_keyword.pack()

# 页数输入框
label_page = tk.Label(root, text="读取页数（1-100）：")
label_page.pack()
entry_page = tk.Entry(root)
entry_page.pack()

# 文件名输入框
label_filename = tk.Label(root, text="文件名（无需后缀）：")
label_filename.pack()
entry_filename = tk.Entry(root)
entry_filename.pack()

# 输出文本框
text_output = tk.Text(root, height=10)
text_output.pack()

# 状态标签
status_label = tk.Label(root, text="总等待时间: 0秒")
status_label.pack(side=tk.RIGHT)

# 保存格式选择
label_format = tk.Label(root, text="保存格式：")
label_format.pack(side=tk.LEFT)
save_format_var = tk.StringVar(value='Excel')  # 默认选择Excel
radio_excel = tk.Radiobutton(root, text="Excel", variable=save_format_var, value='Excel')
radio_excel.pack(side=tk.LEFT)
radio_csv = tk.Radiobutton(root, text="CSV", variable=save_format_var, value='CSV')
radio_csv.pack(side=tk.LEFT)

def start_crawl():
    keyword = entry_keyword.get()
    filename = entry_filename.get()
    save_format = save_format_var.get()  # 获取用户选择的保存格式
    try:
        page_count = int(entry_page.get())
        if not 1 <= page_count <= 100:
            raise ValueError
        # 创建并启动线程，确保传递了所有必需的参数
        threading.Thread(target=thread_crawl, args=(keyword, page_count, filename, status_label, save_format, text_output)).start()
    except ValueError:
        messagebox.showerror("错误", "请正确输入页数！")

crawl_button = tk.Button(root, text="开始爬取", command=start_crawl)
crawl_button.pack()
                   
# 刷新按钮
refresh_button = tk.Button(root, text="刷新", command=refresh_crawl)
refresh_button.pack()

# 主事件循环
root.mainloop()
