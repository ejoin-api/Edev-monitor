# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'network_monitor.ui'
##
## Created by: Qt User Interface Compiler version 6.10.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QGridLayout, QGroupBox, QHeaderView,
    QLabel, QMainWindow, QPlainTextEdit, QPushButton,
    QSizePolicy, QSpinBox, QStatusBar, QTabWidget,
    QTableWidget, QTableWidgetItem, QTextEdit, QVBoxLayout,
    QWidget, QFrame, QHBoxLayout)
import sys

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1100, 800)
        MainWindow.setMinimumSize(QSize(1000, 600))
        
        # 设置主窗口样式
        MainWindow.setStyleSheet(u"""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #cccccc;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
            QPushButton {
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QTextEdit, QPlainTextEdit {
                border: 1px solid #cccccc;
                border-radius: 4px;
                padding: 5px;
            }
            QTableWidget {
                alternate-background-color: #f9f9f9;
                gridline-color: #e0e0e0;
            }
            QTableWidget::item {
                padding: 4px;
            }
            QHeaderView::section {
                background-color: #e8e8e8;
                padding: 8px;
                border: 1px solid #d0d0d0;
                font-weight: bold;
            }
        """)
        # 创建中央主部件
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        # 创建主布局
        self.main_layout = QVBoxLayout(self.centralwidget)
        self.main_layout.setObjectName(u"main_layout")
        self.main_layout.setContentsMargins(10, 10, 10, 10)
        self.main_layout.setSpacing(10)
        
        # 标题标签
        self.title_label = QLabel(self.centralwidget)
        self.title_label.setObjectName(u"title_label")
        font = QFont()
        font.setPointSize(16)
        font.setBold(True)
        self.title_label.setFont(font)
        self.title_label.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(self.title_label)
        
        # 添加分割线
        self.line = QFrame(self.centralwidget)
        self.line.setObjectName(u"line")
        self.line.setFrameShape(QFrame.HLine)
        self.line.setFrameShadow(QFrame.Sunken)
        self.line.setLineWidth(1)
        self.main_layout.addWidget(self.line)
        
        # 创建选项卡控件
        self.tabWidget = QTabWidget(self.centralwidget)
        self.tabWidget.setObjectName(u"tabWidget")
        self.tabWidget.setTabPosition(QTabWidget.North)
        self.tabWidget.setTabShape(QTabWidget.Rounded)
        
        # 唯一页：操作面板
        self.operation_tab = QWidget()
        self.operation_tab.setObjectName(u"operation_tab")
        self.operation_layout = QHBoxLayout(self.operation_tab)  #水平主布局
        self.operation_layout.setObjectName(u"operation_layout")
        self.operation_layout.setContentsMargins(10, 10, 10, 10)
        self.operation_layout.setSpacing(10)
        
        # 左侧垂直布局（配置、控制、日志）
        self.left_layout = QVBoxLayout()
        self.left_layout.setContentsMargins(0, 0, 0, 0)
        self.left_layout.setSpacing(10)

        self.network_text = QLabel('EDev default IP address is 192.168.1.67')
        self.network_text.setStyleSheet(u"color: #f44336; font-weight: bold;")
        self.left_layout.addWidget(self.network_text)
        # 配置组
        self.config_group = QGroupBox(self.operation_tab)
        self.config_group.setObjectName(u"config_group")
        self.config_layout = QVBoxLayout(self.config_group)
        self.left_layout.addWidget(self.config_group)  # 所有配置组添加到左边布局组
        
        # 网络段配置
        self.network_layout = QVBoxLayout()
        self.network_label = QLabel(self.config_group)
        self.network_label.setObjectName(u"network_label")
        self.network_layout.addWidget(self.network_label)
        
        self.network_hint = QLabel(self.config_group)
        self.network_hint.setObjectName(u"network_hint")
        font2 = QFont()
        font2.setPointSize(9)
        font2.setItalic(True)
        self.network_hint.setFont(font2)
        self.network_hint.setStyleSheet(u"color: #666666;")
        self.network_layout.addWidget(self.network_hint)
        
        self.network_input = QPlainTextEdit(self.config_group)
        self.network_input.setObjectName(u"network_input")
        self.network_input.setMaximumHeight(80)
        self.network_layout.addWidget(self.network_input)
        
        self.config_layout.addLayout(self.network_layout)
        
        # 参数配置（水平布局）
        self.parameters_layout = QHBoxLayout()
        
        # # 并发级别
        # self.batchsize_layout = QVBoxLayout()
        # self.batchsize_label = QLabel(self.config_group)
        # self.batchsize_label.setObjectName(u"batchsize_label")
        # self.batchsize_layout.addWidget(self.batchsize_label)
        
        # self.batchsize_spinbox = QSpinBox(self.config_group)
        # self.batchsize_spinbox.setObjectName(u"batchsize_spinbox")
        # self.batchsize_spinbox.setMinimum(1)
        # self.batchsize_spinbox.setMaximum(500)
        # self.batchsize_spinbox.setValue(50)
        # self.batchsize_spinbox.setSuffix(" IPs")
        # self.batchsize_layout.addWidget(self.batchsize_spinbox)
        
        # self.parameters_layout.addLayout(self.batchsize_layout)
        
        # # 扫描间隔
        # self.interval_layout = QVBoxLayout()
        # self.interval_label = QLabel(self.config_group)
        # self.interval_label.setObjectName(u"interval_label")
        # self.interval_layout.addWidget(self.interval_label)
        
        # self.interval_spinbox = QSpinBox(self.config_group)
        # self.interval_spinbox.setObjectName(u"interval_spinbox")
        # self.interval_spinbox.setMinimum(10)
        # self.interval_spinbox.setMaximum(3600)
        # self.interval_spinbox.setValue(60)
        # self.interval_spinbox.setSuffix(" seconds")
        # self.interval_layout.addWidget(self.interval_spinbox)
        
        # self.parameters_layout.addLayout(self.interval_layout) 
        # self.config_layout.addLayout(self.parameters_layout)
        
        # self.operation_layout.addWidget(self.config_group)
        
        # 控制按钮组
        self.control_group = QGroupBox(self.operation_tab)
        self.control_group.setObjectName(u"control_group")
        self.control_layout = QHBoxLayout(self.control_group)
        self.left_layout.addWidget(self.control_group)   # 控制按钮添加到左边布局组
        
        self.start_button = QPushButton(self.control_group)
        self.start_button.setObjectName(u"start_button")
        self.start_button.setMinimumSize(QSize(120, 40))
        self.start_button.setStyleSheet(u"""
            QPushButton {
                background-color: #4CAF50;
                color: white;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        self.control_layout.addWidget(self.start_button)
        
        self.stop_button = QPushButton(self.control_group)
        self.stop_button.setObjectName(u"stop_button")
        self.stop_button.setMinimumSize(QSize(120, 40))
        self.stop_button.setEnabled(False)
        self.stop_button.setStyleSheet(u"""
            QPushButton {
                background-color: #f44336;
                color: white;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        self.control_layout.addWidget(self.stop_button)
        
        self.control_layout.addStretch(1)
        
        # self.operation_layout.addWidget(self.control_group)
        
        # 日志输出组
        self.log_group = QGroupBox(self.operation_tab)
        self.log_group.setObjectName(u"log_group")
        self.log_layout = QVBoxLayout(self.log_group)
        self.left_layout.addWidget(self.log_group, 1)  # 日志添加到左边布局组
        
        self.log_label = QLabel(self.log_group)
        self.log_label.setObjectName(u"log_label")
        self.log_layout.addWidget(self.log_label)
        
        self.log_output = QTextEdit(self.log_group)
        self.log_output.setObjectName(u"log_output")
        self.log_output.setReadOnly(True)
        self.log_output.setMinimumHeight(300)
        self.log_output.setStyleSheet(u"""
            QTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                font-family: 'Consolas', 'Monospace';
                font-size: 10pt;
            }
        """)
        self.log_layout.addWidget(self.log_output)

        # self.operation_layout.addWidget(self.log_group, 1)
        
        # 添加operate_tab标签控件
        self.tabWidget.addTab(self.operation_tab, "")
        
        # 右侧垂直布局（设备表格）
        self.right_layout = QVBoxLayout()
        self.right_layout.setContentsMargins(0, 0, 0, 0)
        self.right_layout.setSpacing(10)
        # # 第二标签页：设备列表
        # self.devices_tab = QWidget()
        # self.devices_tab.setObjectName(u"devices_tab")
        # self.devices_layout = QVBoxLayout(self.devices_tab)
        # self.devices_layout.setContentsMargins(10, 10, 10, 10)

        # 第二个标签页的表格组件，父对象移植为现存唯一的标签页operation_tab
        self.devices_group = QGroupBox(self.operation_tab)
        self.devices_group.setObjectName(u"devices_group")
        self.devices_group_layout = QVBoxLayout(self.devices_group)
        
        # 设备统计信息
        self.stats_layout = QHBoxLayout()
        
        self.total_devices_label = QLabel(self.devices_group)
        self.total_devices_label.setObjectName(u"total_devices_label")
        self.total_devices_label.setStyleSheet(u"color: #2196F3; font-weight: bold;")
        self.stats_layout.addWidget(self.total_devices_label)
        
        self.gp_devices_label = QLabel(self.devices_group)
        self.gp_devices_label.setObjectName(u"gp_devices_label")
        self.gp_devices_label.setStyleSheet(u"color: #4CAF50; font-weight: bold;")
        self.stats_layout.addWidget(self.gp_devices_label)
        
        self.sp_devices_label = QLabel(self.devices_group)
        self.sp_devices_label.setObjectName(u"sp_devices_label")
        self.sp_devices_label.setStyleSheet(u"color: #f44336; font-weight: bold;")
        self.stats_layout.addWidget(self.sp_devices_label)
        
        self.stats_layout.addStretch(1)
        
        # self.refresh_button = QPushButton(self.devices_group)
        # self.refresh_button.setObjectName(u"refresh_button")
        # self.refresh_button.setMaximumSize(QSize(100, 30))
        # self.refresh_button.setStyleSheet(u"background: green")
        # self.stats_layout.addWidget(self.refresh_button)
        
        self.devices_group_layout.addLayout(self.stats_layout)
        
        # 设备表格
        self.devices_table = QTableWidget(self.devices_group)
        if (self.devices_table.columnCount() < 4):
            self.devices_table.setColumnCount(4)
        
        # 设置表格列标题
        self.devices_table.setHorizontalHeaderLabels([
            "IP Address", 
            "MAC Address", 
            "Device Type", 
            # "Network segment",
            # "First Seen", 
            "Detection Time",
        ])
        
        self.devices_table.setObjectName(u"devices_table")
        self.devices_table.setAlternatingRowColors(True)
        self.devices_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.devices_table.setSortingEnabled(True)
        # self.devices_table.horizontalHeader().setStretchLastSection(True) # 最后列LastSection根据窗口拉伸
        header = self.devices_table.horizontalHeader()  # 获取水平表头 
        header.setStretchLastSection(False)             # 关闭最后一列单独拉伸
        header.setSectionResizeMode(QHeaderView.Stretch) # 设置所有列均匀拉伸

        self.devices_table.verticalHeader().setVisible(False)
        
        self.devices_group_layout.addWidget(self.devices_table)

        # 将设备组添加到右侧布局
        self.right_layout.addWidget(self.devices_group)
        
        # 将左右布局添加到主水平布局
        self.operation_layout.addLayout(self.left_layout)
        self.operation_layout.addLayout(self.right_layout)
        # 设置拉伸比例（左侧1，右侧2，根据需要调整）
        self.operation_layout.setStretch(0, 1)
        self.operation_layout.setStretch(1, 2)
        
        # 将操作页面添加到标签选项卡
        self.tabWidget.addTab(self.operation_tab, "")
        
        self.main_layout.addWidget(self.tabWidget)

        # 使用了 self.ui来访问 UI 组件，
        # 但在 Ui_MainWindow.setupUi 方法中，缺少了将 centralwidget 设置为主窗口中心部件的关键步骤
        # 需要将 centralwidget 设置为主窗口的中心部件
        MainWindow.setCentralWidget(self.centralwidget)
        
        # 状态栏
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)
        
        # 设置初始状态消息
        self.statusbar.showMessage("Ready to start monitoring...")

        self.retranslateUi(MainWindow)

        # 在状态栏右侧添加版本号
        self.version_label = QLabel("Version:1.1.1")
        self.statusbar.addPermanentWidget(self.version_label)

        self.tabWidget.setCurrentIndex(0)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"EDev Monitor", None))
        self.title_label.setText(QCoreApplication.translate("MainWindow", u"EDev Monitoring System", None))
        
        # Operation Tab
        self.config_group.setTitle(QCoreApplication.translate("MainWindow", u"Configuration Settings", None))
        self.network_label.setText(QCoreApplication.translate("MainWindow", u"Network Segments", None))
        self.network_hint.setText(QCoreApplication.translate("MainWindow", u"Enter network segments (one per line or comma-separated). Example: 192.168.1", None))
        self.network_input.setPlainText(QCoreApplication.translate("MainWindow", u"192.168.1", None))
        # self.batchsize_label.setText(QCoreApplication.translate("MainWindow", u"Concurrency Level", None))
        # self.interval_label.setText(QCoreApplication.translate("MainWindow", u"Scan Interval", None))
        
        self.control_group.setTitle(QCoreApplication.translate("MainWindow", u"Control Panel", None))
        self.start_button.setText(QCoreApplication.translate("MainWindow", u"▶ Start", None))
        self.stop_button.setText(QCoreApplication.translate("MainWindow", u"■ Stop", None))
        
        self.log_group.setTitle(QCoreApplication.translate("MainWindow", u"System Log", None))
        self.log_label.setText(QCoreApplication.translate("MainWindow", u"Real-time monitoring log:", None))
        
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.operation_tab), QCoreApplication.translate("MainWindow", u"Operations", None))
        
        # Devices Tab
        self.devices_group.setTitle(QCoreApplication.translate("MainWindow", u"Discovered Devices", None))
        self.total_devices_label.setText(QCoreApplication.translate("MainWindow", u"Total: 0", None))
        self.gp_devices_label.setText(QCoreApplication.translate("MainWindow", u"GP Devices: 0", None))
        self.sp_devices_label.setText(QCoreApplication.translate("MainWindow", u"SP Devices: 0", None))
        # self.refresh_button.setText(QCoreApplication.translate("MainWindow", u"Refresh", None))
        
        # 设置列宽
        self.devices_table.setColumnWidth(0, 120)  # IP Address
        self.devices_table.setColumnWidth(1, 140)  # MAC Address
        self.devices_table.setColumnWidth(2, 100)  # Device Type
        # self.devices_table.setColumnWidth(3, 100)  # Network
        # self.devices_table.setColumnWidth(4, 150)  # First Seen
        self.devices_table.setColumnWidth(3, 150)  # detection_time
        # self.devices_table.setColumnWidth(6, 80)   # Status
        
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.operation_tab), QCoreApplication.translate("MainWindow", u"Operations", None))
    # retranslateUi

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()  # 创建UI类的实例
        self.ui.setupUi(self)      # 调用setupUi来设置当前窗口的界面
        
        # 现在您可以通过 self.ui 访问所有UI组件
        # 例如：self.ui.start_button.clicked.connect(self.start_monitoring)

if __name__ == "__main__":
    
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())