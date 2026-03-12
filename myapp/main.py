from functions import MultiNetworkARPMonitor
from ui_main_window import Ui_MainWindow

import subprocess
import socket
import psutil
import ipaddress
import sys
import asyncio
from datetime import datetime
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QMessageBox, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView, QDialog, QVBoxLayout, QDialogButtonBox
)
from PySide6.QtCore import (
    Qt, QThread, Signal, QObject, 
    QTimer, QDateTime, QUrl
)
from PySide6.QtGui import QColor, QFont, QDesktopServices

class MonitorWorker(QThread):
    """
    实时监控功能集成Pyside6中的多线程类，主窗口为主线程，子线程在后台监控
    """
    # 定义信号值
    log_signal = Signal(str)      # 发送日志消息
    device_signal = Signal(dict)  # 发送设备信息（设备类）
    stats_signal = Signal(dict)   # 发送统计信息
    status_signal = Signal(str)   # 发送状态信息

    def __init__(self, config):
        """
        初始化监控器线程实例，继承QObject
        """
        super().__init__()  

        self.network_prefixes = config.get('network_prefixes', [])
        self.batch_size = config.get('batch_size', 50)
        self.scan_interval = config.get('scan_interval', 60)

        self.monitor = None
    
    def run(self):
        """
        把子线程主函数重写到QThread的run方法中
        """
        try:
            self.status_signal.emit("Start to init ......")

            self.monitor = MultiNetworkARPMonitor(network_prefixes=self.network_prefixes,
                                                  scan_interval=self.scan_interval,
                                                  batch_size=self.batch_size
                                                  )
            # 设置回调函数
            self.monitor.log_callback = lambda msg: self.log_signal.emit(msg)
            self.monitor.device_callback = lambda device: self.device_signal.emit(device)

            self.stats_signal.emit("Start to scan ......")
            
            # 运行异步循环
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            try:
                loop.run_until_complete(self.monitor.monitor_loop())
            finally:
                loop.close()
        except Exception as e:
            self.log_signal.emit("Error: monitor error")
            self.status_signal.emit("Monitor error")

    def stop_monitoring(self):
        """
        停止监控
        """
        if self.monitor:
            self.monitor.stop()
            self.log_signal.emit("Received stop request, stopping monitoring ......")

class BulkAddIPDialog(QDialog):
    def __init__(self, parent, missing_prefixes):
        """
        弹出提示框
        missing_prefixes: 检测到主机未添加的用户输入网段(prefix, suggested_ip, suggested_netmask)
        """
        super().__init__(parent)
        self.setWindowTitle("Add missing Network Segments")
        self.setModal(True) # 模态对话框,在对话框关闭之前，用户不能与同一应用程序的其他窗口进行交互
        self.setMinimumSize(600, 300)
        self.close_by_x = False

        layout = QVBoxLayout(self)

        # 标题
        title = QLabel('The missing network segment information is as follows. You may modify it within the table and add it.')
        title.setStyleSheet(u"color: #f44336; font-weight: bold;")
        layout.addWidget(title)

        # 创建可修改ip表格
        self.table = QTableWidget()
        
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Network Segment", "IPAddress", "Subnet Mask", "Add"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setRowCount(len(missing_prefixes))

        for row, (prefix, ip, mask) in enumerate(missing_prefixes):
            # 网段
            prefix_item = QTableWidgetItem(prefix)
            prefix_item.setFlags(prefix_item.flags() & ~Qt.ItemFlag.ItemIsEditable) # 不可编辑
            self.table.setItem(row, 0, prefix_item)

            # 添加的ip地址
            ip_item = QTableWidgetItem(ip)
            self.table.setItem(row, 1, ip_item)

            # 添加的子网掩码
            mask_item = QTableWidgetItem(mask)
            self.table.setItem(row, 2, mask_item)

            # 确认添加复选框
            check_item = QTableWidgetItem()
            check_item.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled) # 可勾选且可用
            check_item.setCheckState(Qt.CheckState.Checked)
            self.table.setItem(row, 3, check_item)
        
        # 创建表格
        layout.addWidget(self.table)

        # 按钮
        button_box = QDialogButtonBox()
        # 添加按钮
        ok_button = button_box.addButton(QDialogButtonBox.StandardButton.Ok)
        ok_button.setText("OK, now add it")
        ok_button.setToolTip("Confirm and immediately add the network configuration to the host")
        # 取消按钮
        cancel_button = button_box.addButton(QDialogButtonBox.StandardButton.Cancel)
        cancel_button.setText("I'll add it myself later")
        cancel_button.setToolTip("Cancel adding, continue scanning devices")
        # 设置样式
        self.setStyleSheet(u"""
            QDialogButtonBox {
                background-color: #ffffff;
                border-top: 2px solid #e0e0e0;
                padding: 15px;
            }
            
            /* 通用按钮样式 */
            QDialogButtonBox QPushButton {
                min-width: 80px;
                height: 36px;
                font-size: 12px;
                font-weight: bold;
                margin: 0 5px;
            }
            /* 确定按钮 - 绿色 */
            QPushButton[text="OK, now add it"] {
                background-color: #4CAF50;
                color: white;
            }
            
            QPushButton[text="OK, now add it"]:hover {
                background-color: #45a049;
                border-color: #357a38;
            }
            
            QPushButton[text="OK, now add it"]:pressed {
                background-color: #3e8e41;
            }
            
            /* 取消按钮 - 红色 */
            QPushButton[text="I'll add it myself later"] {
                background-color: #f44336;
                color: white;
            }
            
            QPushButton[text="I'll add it myself later"]:hover {
                background-color: #da190b;
                border-color: #b71c1c;
            }
            
            QPushButton[text="I'll add it myself later"]:pressed {
                background-color: #d32f2f;
            }             
            /* 复选框列的单元格 */
            QTableWidget::item {
                /* 通过padding和text-align使内容居中 */
                padding-left: 0px;
                padding-right: 0px;
                text-align: center;
            }          
        """)
        # 连接信号
        button_box.accepted.connect(self.accept) # 按钮确认链接Dialog确认
        button_box.rejected.connect(self.reject) # 按钮取消链接Dialog拒绝
        layout.addWidget(button_box)

    def get_selected_prefixes(self):
        """
        返回要添加的网段列表
        """
        prefixes = []
        for row in range(self.table.rowCount()):
            check_item = self.table.item(row, 3)
            if check_item and check_item.checkState() == Qt.CheckState.Checked:
                prefix = self.table.item(row, 0).text()
                ip = self.table.item(row, 1).text().strip()
                mask = self.table.item(row, 2).text().strip()
                if ip and mask:
                    prefixes.append((prefix, ip, mask))
        
        return prefixes
    def closeEvent(self, event):
        """
        重写关闭事件，获取右上角x点击事件
        """
        if event.spontaneous():
            self.close_by_x = True
            print('用户点击X关闭对话框')
        # 调用父类
        super().closeEvent(event)
    
    @property
    def was_closed_by_x(self):
        return self.close_by_x
    

class EjoinMonitorApp(QMainWindow, Ui_MainWindow):
    """
    App主窗口，继承自QMainWindow和 designer制作的Ui_MainWindow
    """
    def __init__(self):
        super().__init__()

        # 设置UI界面
        self.setupUi(self)
        # 初始化变量
        self.monitor_thread = None  # 监控子线程
        self.device_count = 0       # 监控到的设备计数
        self.gp_count = 0           # gp设备计数
        self.sp_count = 0           # sp设备计数
        
        self.batch_size = 50
        self.scan_interval = 60

        # 初始化Ui
        self.init_ui()

        # 连接信号槽
        self.connect_signals()

        # 设置定时器，定时刷新页面
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_ui_status)
        self.timer.start(1000)

        # 初始化完成的打印
        self.log_message("System prepared successfully", "INFO")
        self.log_message("Configure the parameters on the settings page, then click the button to start ")

    def init_ui(self):
        """
        初始化UI
        """
        self.setWindowTitle("EDev Monitor System")

        # # 初始化参数值
        # self.batchsize_spinbox.setValue(50)
        # self.interval_spinbox.setValue(60)

        # 初始化按钮状态
        self.stop_button.setEnabled(False)

        # 设置log打印区只读
        self.log_output.setReadOnly(True)

        # 设置统计信息
        self.update_stats_display()

    def setup_table(self):
        """
        初始化ip table
        """
        # 设置列宽
        self.devices_table.setColumnWidth(0, 120)  # IP Address
        self.devices_table.setColumnWidth(1, 140)  # MAC Address
        self.devices_table.setColumnWidth(2, 100)  # Device Type
        # self.devices_table.setColumnWidth(3, 100)  # Network segment
        # self.devices_table.setColumnWidth(4, 150)  # First Seen
        self.devices_table.setColumnWidth(3, 150)  # detection_time
        # self.devices_table.setColumnWidth(6, 80)   # Status

        # 设置表头可以点击排序
        self.devices_table.setSortingEnabled(True)
        
        # 设置选择行为：整行选择
        self.devices_table.setSelectionBehavior(self.devices_table.SelectRows)
        
        # 设置交替行颜色
        self.devices_table.setAlternatingRowColors(True)
        
        # 隐藏垂直表头
        self.devices_table.verticalHeader().setVisible(False)
    
    def connect_signals(self):
        """
        链接页面操作信号与槽
        """
        # 链接按钮点击信号
        self.start_button.clicked.connect(self.start_monitoring)
        self.stop_button.clicked.connect(self.stop_monitoring)
        # self.refresh_button.clicked.connect(self.refresh_device_table)

        # 链接ip框的文本变化信号
        self.network_input.textChanged.connect(self.validate_network_input)
        # 链接ip框的点击链接信号
        self.devices_table.cellClicked.connect(self.table_ip_clicked)
    
    def start_monitoring(self):
        """
        点击开始按钮的槽函数
        """
        # 验证网段参数输入
        network_text = self.network_input.toPlainText().strip()
        if not network_text:
            # QMessageBox::information(NULL, "Title", "Content")
            QMessageBox.warning(self, "Input error", "Please enter at least one network segment")
            return
        
        # 解析网段字符串
        network_prefixes = self.parse_network_prefixes(network_text)
        if not network_prefixes:
            QMessageBox.warning(self, "Input error", "Please enter a valid network segment format, such as: 192.168.1")
            return
        
        # 验证网段是否在本机网络中存在
        missing_prefixes = self.check_network_prefixes(network_prefixes)
        if missing_prefixes:
             # 创建缺失列表：网段，IP，子网掩码
            missing_items = [(prefix, f"{prefix}.156", "255.255.255.0") for prefix in missing_prefixes]
            dialog = BulkAddIPDialog(self, missing_items)
            # exec()显示模态对话框，调用一次就是打开一次对话框，捕捉对话框的确认信号
            if dialog.exec() == QDialog.Accepted:  # 注意大写QDialog.Accepted是一个常量
                selected = dialog.get_selected_prefixes()
                for prefix, ip, mask in selected:
                    if not self.is_valid_ip(ip):
                        self.log_message(f"Invalid IP for {prefix}: {ip}, skipped", "WARNING")
                        continue
                    success, result_msg = self.add_ip_to_interface(ip, mask)
                    if success:
                        self.log_message(f"Network configuration added: {ip}/{mask} for segment {prefix}", "SUCCESS")
                    else:
                        self.log_message(f"Failed to add network configuration for {ip}/{mask} :{result_msg}", "ERROR")
            elif dialog.was_closed_by_x:
                 self.log_message("User closed the dialog box, canceled the operation")
                 return
            else:
                 self.log_message("User skipped adding all missing network segments, continue monitoring")
                #  self.log_message("User closed the add dialog")

            
        # 获取其他参数
        batch_size = self.batch_size
        scan_interval = self.scan_interval

        # 创建线程配置字典
        config = {
            'network_prefixes': network_prefixes,
            'batch_size': batch_size,
            'scan_interval': scan_interval
        }

        # 开始日志打印
        self.log_message("=" * 50, "INFO")
        self.log_message("Start EDev monitor", "INFO")
        self.log_message(f"Network prefix: {', '.join(network_prefixes)}", "INFO")
        self.log_message(f"Concurrency Level: {batch_size}", "INFO")
        self.log_message(f"Scan interval: {scan_interval} seconds", "INFO")
        self.log_message("=" * 50, "INFO")

        # 清空设备表格
        self.devices_table.setRowCount(0)  # 显示设置行数为0，清楚行结构
        self.device_count = 0
        self.gp_count = 0
        self.sp_count = 0
        self.update_stats_display()

        # 创建监控线程
        self.monitor_thread = MonitorWorker(config)

        # 链接线程信号到主窗口的槽函数
        self.monitor_thread.log_signal.connect(self.log_message)
        self.monitor_thread.device_signal.connect(self.add_device_to_table)
        self.monitor_thread.stats_signal.connect(self.update_stats_display)
        self.monitor_thread.status_signal.connect(self.update_status_bar)
        self.monitor_thread.finished.connect(self.on_monitor_finished)

        # 启动线程
        self.monitor_thread.start()

        # 启动后UI状态更新
        self.start_button.setEnabled(False)       # 不可再点击
        self.stop_button.setEnabled(True)
        self.network_input.setReadOnly(True)      # 只读
        # self.batchsize_spinbox.setEnabled(False)
        # self.interval_spinbox.setEnabled(False)
        # 初始化完毕打印
        self.update_status_bar("Monitoring has been initiated")

    def stop_monitoring(self):
        """
        点击停止按钮的槽函数
        """
        # 程序运行，才允许停止
        if self.monitor_thread and self.monitor_thread.isRunning():
            self.monitor_thread.stop_monitoring()

            # 请求线程退出
            self.monitor_thread.quit()
            # 等待线程完全结束
            self.monitor_thread.wait()

            self.log_message("Monitoring has been stopped", "INFO")

            # 停止后UI状态更新
            self.start_button.setEnabled(True)
            self.stop_button.setEnabled(False)
            self.network_input.setReadOnly(False)
            # self.batchsize_spinbox.setEnabled(True)
            # self.interval_spinbox.setEnabled(True)

    def on_monitor_finished(self):
        """
        监控线程结束的处理
        """
        self.log_message("The monitoring thread has terminated", "INFO")

        # 清理线程引用
        self.monitor_thread = None
        
        # 再次更新线程停止时的UI
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.network_input.setReadOnly(False)
        # self.batchsize_spinbox.setEnabled(True)
        # self.interval_spinbox.setEnabled(True)


    def parse_network_prefixes(self, network_text):
        """
        解析GUI页面中输入的网段文本(支持逗号或 换行分隔)
        """
        prefix = []  # 脚本所需的网段为列表格式

        # 拆分文本为行 -> 清理每一行
        lines = network_text.split('\n')

        for line in lines:
            line = line.strip()
            # 去除空白行
            if not line:
                continue

            parts = line.split(',')
            for part in parts:
                if part:
                    if self.is_valid_network_prefix(part):
                        prefix.append(part)
                    else:
                        self.log_message(f"Valid network prefix: {part}", "WARNING")

        return list(set(prefix)) # 避免重复
            

    def is_valid_network_prefix(self, prefix):
        """
        验证网段格式
        """
        parts = prefix.split('.')
        if len(parts) != 3:
             return False
        
        for part in parts:
            if not part.isdigit():
                return False
            num = int(part)
            if num < 0 or num > 255:
                return False
        
        return True
    
    def validate_network_input(self):
        """
        实时验证网段输入框内容是否为空
        """
        text = self.network_input.toPlainText()
        if text.strip():
            self.start_button.setEnabled(True)
        else:
            self.start_button.setEnabled(False)
    
    def get_local_network_prefixes(self):
        """
        获取本机所有网络接口的前缀
        """
        prefixes = set()
        for interface_name, interface_addresses in psutil.net_if_addrs().items():
             for addr in interface_addresses:
                  if addr.family == socket.AF_INET:  # IPv4
                       ip = addr.address
                       # 跳过回环、多播、链路本地等特殊地址
                       if (ip.startswith('127') or 
                           ip.startswith('224') or  # 多播
                           ip.startswith('169.254') or  # 链路本地
                           ip == '0.0.0.0'):
                            continue
                       # 直接提取IP地址的前三段
                       parts = ip.split('.')
                       if len(parts) == 4:
                         prefix = '.'.join(parts[:3])
                         prefixes.add(prefix)
        
        return prefixes
    
    def check_network_prefixes(self, user_prefixes):
        """
        检查用户输入网段本机是否已添加
        """
        local_prefixes = self.get_local_network_prefixes()
        missing = []
        for user_prefix in user_prefixes:
             if user_prefix not in local_prefixes:
                  missing.append(user_prefix)
        return missing
    
    def is_valid_ip(self, ip):
        try:
            ipaddress.IPv4Address(ip)
            return True
        except:
            return False
    
    def get_network_interface(self):
        """
        获取本地第一个可用的IPV4的网络接口名称
        """
        try:
             # 返回系统中所有网络接口及其地址信息的字典
             for iface_name, iface_addrs in psutil.net_if_addrs().items():
                    # 遍历当前接口的所有网络地址对象
                    for addr in iface_addrs:
                        # 筛选IPV4地址，排除本地回环
                        if addr.family == socket.AF_INET and not addr.address.startswith('127.'):
                            return iface_name
        except:
            return None

    def add_ip_to_interface(self, ip_address, netmask):
        """
        添加IP到自动检测到的接口（需管理员权限）
        """
        interface = self.get_network_interface()
        if not interface:
            return False, "No suitable network interface found."

        try:
          cmd = f'netsh interface ip add address "{interface}" {ip_address} {netmask}'
          result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
          if result.returncode == 0:
               return True, f"Added {ip_address}/{netmask} to {interface}"
          else:
               return False, result.stderr.strip() 
        except Exception as e:
            return False, str(e)

    def log_message(self, message, msg_type = 'INFO'):
        """
        日志输入框内显示消息
        """
        timestamp =  datetime.now().strftime("%H:%M:%S")

        if msg_type == 'INFO':
            prefix = f"[{timestamp} INFO]: "
            color = "#d4d4d4"  # 白色
        elif msg_type == "WARNING":
            prefix = f"[{timestamp}] WARNING: "
            color = "#ffcc00"  # 黄色
        elif msg_type == "ERROR":
            prefix = f"[{timestamp}] ERROR: "
            color = "#ff6666"  # 红色
        elif msg_type == "SUCCESS":
            prefix = f"[{timestamp}] SUCCESS: "
            color = "#66ff66"  # 绿色
        else:
            prefix = f"[{timestamp}]: "
            color = "#d4d4d4" 
        
        # 创建带颜色的HTML文本
        html_message = f'<span style="color:{color}">{prefix}{message}</span><br>'

        # 将消息输入到日志UI区域
        self.log_output.append(html_message)

        # 日志框自动滚动底部(max)
        self.log_output.verticalScrollBar().setValue(
            self.log_output.verticalScrollBar().maximum()
        )

    def format_mac(self, mac):
        if len(mac) == 12:
            return '-'.join([mac[i:i+2] for i in range(0, 12, 2)])
        
    def add_device_to_table(self, device_info):
        """
        将设备信息添加到UI表格, deviceinfo: dict
        """
        try:
            existing_now = self.find_device_now(device_info['ip'])

            # 设备存在，更新已存在行
            if existing_now is not None:
                self.update_device_row(existing_now, device_info)
            else:
                # 添加行
                row_postion = self.devices_table.rowCount()
                self.devices_table.insertRow(row_postion)

                self.fill_device_now(row_postion, device_info)
                
                self.update_device_counters(device_info)     # 每添加一行计数一次

                self.log_message(f"New device detected: {device_info['ip']} ({device_info['type']})", "SUCCESS")
        except Exception as e:
            self.log_message(f"Failed to add device to table: {str(e)}", "ERROR")

    def find_device_now(self, ip_address):
        """
        在表格中查找已存在的ipaddr
        """
        for row in range(self.devices_table.rowCount()):
            item = self.devices_table.item(row, 0)
            if item and item.text() == ip_address:
                return row
        return None
    
    def table_ip_clicked(self, row, column):
        print(f"DEBUG: Cell clicked at row {row}, column {column}")
        if column == 0:
            item = self.devices_table.item(row, column)
            if item is not None:
                url = item.data(Qt.ItemDataRole.UserRole)
                print(f"DEBUG: URL data = {url}")
                if url:
                    print(f"DEBUG: Attempting to open URL: {url}")
                    QDesktopServices.openUrl(QUrl(url))

    def fill_device_now(self, row, device_info):
        """
        填充设备表格行信息,row行索引 device设备信息字典
        """
        print(device_info)
        # 第一列IP
        ip_item = QTableWidgetItem(device_info['ip'])
        ip_item.setToolTip(f"Click to visit {device_info['ip']}")  # 悬停提示
        ip_item.setFlags(ip_item.flags() | Qt.ItemFlag.ItemIsEnabled)
        ip_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter) # 居中对齐
        # 设置数据角色，存储完整的URL
        ip_item.setData(Qt.ItemDataRole.UserRole, f"http://{device_info['ip']}") 
        # 设置样式蓝色+下划线
        ip_item.setForeground(Qt.blue)
        font = ip_item.font()
        font.setUnderline(True)
        ip_item.setFont(font)
        self.devices_table.setItem(row, 0, ip_item)

        # 第二列MAC
        mac_item = QTableWidgetItem(self.format_mac(device_info['mac']))
        mac_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self.devices_table.setItem(row, 1, mac_item)

        # 第三列设备类型
        type_item = QTableWidgetItem(device_info['type'])
        type_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

        if device_info['type'] == 'GP':
            type_item.setBackground(QColor(220, 255, 220))  # 绿色
        elif device_info['type'] == 'SP':
            type_item.setBackground(QColor(255, 220, 220))  # 红色
        
        self.devices_table.setItem(row, 2, type_item)

        # # 第四列网段
        # network_item = QTableWidgetItem(device_info['network'])
        # network_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        # self.devices_table.setItem(row, 3, network_item)

        # # 第五列首次发现事件
        # first_seen_item = QTableWidgetItem(device_info['first_seen'])
        # first_seen_item.setTextAlignment(Qt.AlignCenter)
        # self.devices_table.setItem(row, 4, first_seen_item)
        
        # 第三列最后发现时间
        last_seen_item = QTableWidgetItem(device_info['detection_time'])
        last_seen_item.setTextAlignment(Qt.AlignCenter)
        self.devices_table.setItem(row, 3, last_seen_item)

        # # 第七列状态
        # status_item = QTableWidgetItem("在线")
        # status_item.setTextAlignment(Qt.AlignCenter)
        # status_item.setBackground(QColor(220, 255, 220))  
        # self.devices_table.setItem(row, 6, status_item)

    def update_device_row(self, row, device_info):
        """
        更新设备已有行，row行索引
        """
        # 更新最后发现时间
        last_seen_item = QTableWidgetItem(device_info['detection_time'])
        last_seen_item.setTextAlignment(Qt.AlignCenter)
        self.devices_table.setItem(row, 3, last_seen_item)
    
    def update_device_counters(self, device_info):
        """
        更新设备计数器
        """
        self.device_count += 1

        if device_info['type'] == 'GP':
            self.gp_count += 1
        elif device_info['type'] == 'SP':
            self.sp_count += 1
        
        # 更新UI显示
        self.update_stats_display()

    def update_stats_display(self):
        """
        更新统计信息UI
        """
        self.total_devices_label.setText(f"Total: {self.device_count}")
        self.gp_devices_label.setText(f"GP Devices: {self.gp_count}")
        self.sp_devices_label.setText(f"SP Devices: {self.sp_count}")
    
    # def refresh_device_table(self):
    #     """
    #     更新设备信息表格事件
    #     """
    #     # 弹窗提醒
    #     if self.monitor_thread and self.monitor_thread.isRunning():
    #         reply = QMessageBox.question(
    #             self, "Confirmation", "Refreshing the table will clear existing data. Continue?",
    #             QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
    #             QMessageBox.StandardButton.No  # 默认No
    #         )

    #         if reply == QMessageBox.StandardButton.No:
    #             return
            
    #         # 清空表格行，保留标题
    #         self.devices_table.setRowCount(0) 

    #         # 清空计数器
    #         self.device_count = 0
    #         self.gp_count = 0
    #         self.sp_count = 0
    #         self.update_stats_display()

    #         self.log_message("Device table has been refreshed")

    def update_status_bar(self, message):
        """
        更新状态栏
        """
        self.statusbar.showMessage(f" Status: {message} ", 5000)
    
    def update_ui_status(self):
        """
        定时更新UI状态
        """
        current_time = QDateTime.currentDateTime().toString("yyyy-MM-dd hh:mm:ss")
        self.statusbar.showMessage(f"Ready | {current_time}", 1000)
    
    def closeEvent(self, event):
        """
        窗口关闭事件槽函数
        正确停止监控和清理资源
        """
        # 线程正在进行时点击关闭，触发弹窗确认是否关闭
        if self.monitor_thread and self.monitor_thread.isRunning():
            reply = QMessageBox.question(
                self, "Confirmation", 
                "Monitoring is in progress. Closing this window will stop monitoring. \nAre you sure you want to close?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.No:
                event.ignore()
                return
            
            # 停止监控
            if self.monitor_thread and self.monitor_thread.isRunning():
                self.stop_monitoring()
            
            # 清理资源
            if self.monitor_thread:
                self.monitor_thread.quit()
                self.monitor_thread.wait()

            self.log_message("System is closing......")
            event.accept()


def main():
    try:
        app = QApplication(sys.argv)
        app.setApplicationName("Monitor")
        app.setOrganizationName("EDev")
        
        window = EjoinMonitorApp()
        window.show()
        
        sys.exit(app.exec())
    except Exception as e:
        print(f"程序启动时发生异常: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()