# 京东商城商品信息获取系统设计

## 《网络爬虫技术实战》课程设计

---

## 摘要

本报告概述了一款专为京东商品数据爬取设计的 Python 工具，该工具集成了 DrissionPage 库进行网页交互，利用 threading 库实现多线程并行处理，大幅提升了数据抓取的效率。

该工具能够自动化地采集京东网站上的商品信息，包括商品标题、价格、评论数量、店铺名称及折扣情况，并将这些信息高效地保存为 Excel 或 CSV 格式，便于用户进行数据挖掘和分析。

工具的特色在于其用户友好的图形界面，用户可轻松输入搜索关键字、设定爬取页数和文件名，实时监控爬取进度，极大提升了用户体验。同时，工具在错误处理方面表现出色，当爬取过程中遇到问题时，会及时通过弹窗提示用户进行刷新等操作，确保了爬取过程的连续性和稳定性。

综上所述，本工具有效解决了京东商品信息自动化获取的难题，其高效率、易用性和稳定性使其在电商数据爬取领域具有较高的应用价值，为市场分析、价格监控等商业活动提供了强有力的数据支持。

---

## 设计原理以及核心代码

### 各模块之间联系过程

这个设计是一个集成了图形界面的数据爬取工具，它允许用户输入想要搜索的商品关键词、指定抓取的页数以及设定保存文件的名称。此外，用户还可以选择将数据保存为 Excel 或 CSV 格式；程序用 DrissionPage 库进行网页的请求和操作，该库结合了 requests 和 selenium 的功能，能够高效地模拟浏览器访问京东网站；在抓取过程中，程序使用 CSS 选择器精准定位网页元素，并提取商品列表中的关键信息，如商品名称、价格、评论数、店铺名和折扣信息；为了更快地处理数据，程序为每个商品开了一个新的线程来干活；最后，程序会把抓到的信息按照用户选择的格式保存到文件里；如果过程中遇到问题，比如网络出状况或者网页格式变了，程序会弹出提示告诉用户；还有一个刷新按钮，用户可以随时停止抓取并清空已抓取的数据。

---

## 设计原理

### 2.1 用户界面设计

`slow_print` 函数用于在 GUI 的文本输出框 `text_output` 中缓慢地逐行打印文本，内部函数 `print_line` 可以实现文本的插入和滚动，对于文本中的每一行，会有一个全局变量 `running` 来控制能否输出，如果 `running` 为真，它将使用 `root.after` 方法来安排一个延迟调用 `print_line`，从而实现逐行缓慢打印的效果，延迟时间由 `delay` 参数控制，默认为 500 毫秒。这个函数可以使工具爬取的数据有规律的出现在界面窗口显示，提升用户体验。

`refresh_crawl` 函数是一个回调函数，用于响应刷新按钮的点击事件。它首先将一个全局变量 `running` 设置为 False，以停止任何正在进行的操作。之后它清除了工作表中除了第一行的所有数据，清空了文本输出框中的内容，并重置了状态标签，显示操作的总等待时间为 0 秒。这个函数的作用是重置界面，为新的数据抓取操作做准备。

`start_crawl` 函数用于启动爬虫程序，它首先从用户界面获取关键字、文件名、保存格式和页数。之后它检查页数是否在 1-100 的有效范围内。如果页数有效，函数将创建并启动一个新线程来执行爬虫任务，传递所有必要的参数。如果页数无效，将弹出一个错误消息框，提示用户输入正确的页数，因为京东商品信息页数最大为 100 页。这个函数的核心是确保用户输入有效，并且爬虫操作在后台线程中异步执行，不会冻结用户界面。

### 2.2 数据处理流程

`process_product` 是处理单个商品的函数，单独封装出来，用来分配到不同线程下，当还需要爬取其他商品信息时，也可以直接在里面更改或者添加，这样就不用修改其他代码了，比较方便。

`thread_crawl` 函数是爬虫的核心部分，它在一个单独的线程中运行。函数首先设置爬虫为运行状态，然后使用 `ChromiumPage` 对象模拟浏览器操作，访问京东网站并搜索关键词。接着它遍历用户指定的页数，抓取每页的商品信息，并为每个商品创建一个线程来处理详细信息。如果遇到无法点击下一页的情况，它会显示提示信息并停止爬取。

最后如果爬虫成功运行完毕，它会将抓取的数据保存到指定的文件格式。这个函数通过多线程提高了数据抓取的效率，并通过状态更新和错误处理增强了用户体验。

### 2.3 数据保存

`save_data` 函数根据用户选择的保存格式将爬取的数据保存到文件中。如果用户选择 'Excel' 格式，函数将工作簿保存为 '.xlsx' 文件；如果用户选择 'CSV' 格式，函数将遍历工作表中的所有行，并将它们写入一个 '.csv' 文件。无论哪种格式，函数都会在保存完成后弹出一个信息框，通知用户文件已成功保存，并提供保存路径。这个函数确保了用户能够轻松地获取并保存他们所需的数据。

---

## 遇到的问题和解决方法

1. **被反爬机制检测到，或者页面未加载成功无法找到元素等问题**

   我在代码中多次用到模拟人的滚动以及等待时的操作。

2. **运行时一直需要用户登录以及验证码滑块验证等验证问题**

   我用了 DrissionPage 库而不是 selenium，因为 DrissionPage 可以保持登录，直接访问。

3. **运行时爬取商品信息会很慢，因为设置了等待时间，防止被反爬机制检测到，以及代码本身循环运行的时间久**

   因此我用了多线程处理，我在开始爬取函数中创建了一个线程，然后连接按钮调用，提高了京东商品数据爬取的效率。每个线程负责处理单个商品的信息，如标题、价格等，并将结果保存到 Excel 或 CSV 文件中。主线程负责界面交互，用户可以通过 GUI 输入参数并启动爬取，同时可以监控爬取状态。通过线程同步确保数据完整性，并提供刷新功能以重新开始爬取。整体实现了高效、用户友好的多线程爬虫程序。

---

## 结果展示

- 对农夫山泉商品信息 100 页的信息爬取的 excel 表格数据
- 窗口展示

---

## 参考文献

1. liaoqingjian，使用 DrissionPage 库进行网页自动化操作和数据提取，https://blog.csdn.net/liaoqingjian/article/details/143858615，2023-12-12
2. AJSpade，tkinter窗口中组件（label、text等）自动更新、动态刷新、实时更新功能实现, https://blog.csdn.net/weixin_46185085/article/details/106817073, 2020-06-17
3. python编程学习教程，24年最新京东商品数据批量获取教程.BV1FM4m1S7p4, 2024-6-14
4. 小馒头学python, Python实战：用多线程和多进程打造高效爬虫, https://blog.csdn.net/null18/article/details/133121344, 2024-11-21

---

## 附录（代码）

完整代码请查看 [京东商品数据爬取工具.py](京东商品数据爬取工具.py)

```python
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
```

---

## 使用说明

1. **安装依赖**

   ```bash
   pip install DrissionPage openpyxl
   ```

2. **运行程序**

   ```bash
   python 京东商品数据爬取工具.py
   ```

3. **操作步骤**
   - 在搜索关键字输入框中输入想要搜索的商品关键词
   - 在读取页数输入框中输入想要抓取的页数（1-100）
   - 在文件名输入框中输入保存文件的名称（无需后缀）
   - 选择保存格式（Excel 或 CSV）
   - 点击"开始爬取"按钮启动爬虫
   - 如需重新开始，点击"刷新"按钮
