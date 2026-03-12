import asyncio
import re
import time
import subprocess
import platform
import ipaddress
from datetime import datetime
from typing import Set, Dict, List, Tuple, Optional, Callable
from dataclasses import dataclass
import logging
from collections import defaultdict

@dataclass
class DeviceInfo:
    """设备信息类"""
    ip: str
    mac: str
    device_type: str  
    # first_seen: datetime
    detection_time: datetime
    # network: str  # 设备所属网段

class MultiNetworkARPMonitor:
    """支持多网段的ARP监控类"""
    
    def __init__(self, 
                 network_prefixes: List[str], # 网段列表
                 scan_interval: int = 30,     # 循环间隔
                 excel_file: str = "device_ip_info.xlsx",
                 batch_size: int = 50):  # 异步并发批次大小
        
        self.network_prefixes = network_prefixes
        self.scan_interval = scan_interval
        self.excel_file = excel_file
        self.batch_size = batch_size
        
        # MAC地址前缀
        self.mac_prefixes = {
            '0030f1': 'GP',
            '84bb26': 'SP' 
        }
        
        # 存储发现的设备
        self.discovered_devices: Dict[str, DeviceInfo] = {}
        
        # 回调函数
        self.log_callback: Optional[Callable[[str], None]] = None
        self.device_callback: Optional[Callable[[dict], None]] = None
        
        # 控制标志
        self._stop_requested = False
        
        # 操作系统类型
        self.os_type = platform.system().lower()
        
        # Windows专用的启动信息，用于隐藏子进程窗口
        if self.os_type == 'windows':
           self.startupinfo = subprocess.STARTUPINFO()
           self.startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
           self.startupinfo.wShowWindow = subprocess.SW_HIDE
        else:
            self.startupinfo = None

        # 生成IP列表
        self.ip_groups = self._generate_ip_groups()
    
    def _generate_ip_groups(self) -> Dict[str, List[str]]:
        """根据网段生成IP列表组"""
        ip_groups = {}
        for prefix in self.network_prefixes:
            base_prefix = prefix + '.' if not prefix.endswith('.') else prefix
            ip_list = [f"{base_prefix}{i}" for i in range(1, 255)]
            ip_groups[prefix] = ip_list
        return ip_groups
    
    def _log(self, message: str):
        """记录日志"""
        if self.log_callback:
            self.log_callback(message)
        else:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")
    
    def _notify_device(self, device: DeviceInfo):
        """通知设备发现"""
        if self.device_callback:
            device_info = {
                'ip': device.ip,
                'mac': device.mac,
                'type': device.device_type,
                # 'network': device.network
                # 'first_seen': device.first_seen.strftime('%Y-%m-%d %H:%M:%S'),
                'detection_time': device.detection_time.strftime('%Y-%m-%d %H:%M:%S')
            }
            self.device_callback(device_info)
    
    def _get_arp_table(self) -> Dict[str, str]:
        """获取ARP表"""
        arp_table = {}
        try:
            if self.os_type == 'windows':      
                 # 使用Popen并设置隐藏窗口
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE    

                process = subprocess.Popen(
                    ['arp', '-a'], 
                    # capture_output=True, 
                    # text=True, 
                    # encoding='gbk',
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    startupinfo=startupinfo,
                    creationflags=subprocess.CREATE_NO_WINDOW)
                stdout, stderr = process.communicate()
                lines = stdout.decode('gbk').split('\n')
                for line in lines:
                    match = re.search(r'(\d+\.\d+\.\d+\.\d+)\s+([0-9a-f-]+)', line, re.IGNORECASE)
                    if match:
                        ip = match.group(1)
                        mac = match.group(2).replace('-', '').lower()
                        arp_table[ip] = mac
            else:  # Linux/macOS
                result = subprocess.run(['arp', '-a'], capture_output=True, text=True)
                lines = result.stdout.split('\n')
                for line in lines:
                    match = re.search(r'\((\d+\.\d+\.\d+\.\d+)\)\s+at\s+([0-9a-f:]+)', line, re.IGNORECASE)
                    if match:
                        ip = match.group(1)
                        mac = match.group(2).replace(':', '').lower()
                        arp_table[ip] = mac
        except Exception as e:
            self._log(f"获取ARP表失败: {e}")
        return arp_table
    
    def _check_mac_prefix(self, mac: str) -> Tuple[bool, str]:
        """检查MAC地址前缀"""
        if not mac:
            return False, ""
        for prefix, device_type in self.mac_prefixes.items():
            if mac.startswith(prefix):
                return True, device_type
        return False, ""
    
    def _get_network_for_ip(self, ip: str) -> Optional[str]:
        """获取IP所属网段"""
        for prefix in self.network_prefixes:
            if ip.startswith(prefix):
                return prefix
        return None
    
    async def _ping_ip(self, ip: str) -> bool:
        """Ping IP"""
        try:
            if self.os_type == 'windows':
                # cmd = ['ping', '-n', '1', '-w', '1000', ip]
                
                # process = await asyncio.create_subprocess_exec(
                #     *cmd,
                #     stdout=asyncio.subprocess.DEVNULL,
                #     stderr=asyncio.subprocess.DEVNULL,
                #     creationflags=subprocess.CREATE_NO_WINDOW,  # 关键参数
                # )
                import ctypes
                from ctypes import wintypes
            
                # 定义 Windows 常量
                SW_HIDE = 0
                STARTF_USESHOWWINDOW = 0x00000001
            
                # 创建 STARTUPINFO 结构体
                class STARTUPINFO(ctypes.Structure):
                    _fields_ = [
                        ("cb", wintypes.DWORD),
                        ("lpReserved", wintypes.LPWSTR),
                        ("lpDesktop", wintypes.LPWSTR),
                        ("lpTitle", wintypes.LPWSTR),
                        ("dwX", wintypes.DWORD),
                        ("dwY", wintypes.DWORD),
                        ("dwXSize", wintypes.DWORD),
                        ("dwYSize", wintypes.DWORD),
                        ("dwXCountChars", wintypes.DWORD),
                        ("dwYCountChars", wintypes.DWORD),
                        ("dwFillAttribute", wintypes.DWORD),
                        ("dwFlags", wintypes.DWORD),
                        ("wShowWindow", wintypes.WORD),
                        ("cbReserved2", wintypes.WORD),
                        ("lpReserved2", wintypes.LPBYTE),
                        ("hStdInput", wintypes.HANDLE),
                        ("hStdOutput", wintypes.HANDLE),
                        ("hStdError", wintypes.HANDLE),
                ]
            
                # 设置 STARTUPINFO
                startupinfo = STARTUPINFO()
                startupinfo.cb = ctypes.sizeof(STARTUPINFO)
                startupinfo.dwFlags = STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = SW_HIDE
            
                # 使用 ctypes 调用 CreateProcess
                cmd = f'ping -n 1 -w 1000 {ip}'
            
                process = await asyncio.create_subprocess_exec(
                'cmd.exe', '/c', cmd,
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
            )
            
                # 等待进程完成
                try:
                    await asyncio.wait_for(process.wait(), timeout=2.0)
                    return process.returncode == 0
                except asyncio.TimeoutError:
                    try:
                        process.kill()
                    except:
                        pass
                    return False

            else:
                cmd = ['ping', '-c', '1', '-W', '1', ip]
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL
            )
            await process.wait()
            return process.returncode == 0
        except Exception as e:
            return False
    
    async def _scan_network(self):
        """异步扫描网络"""
        all_ips = []
        for ips in self.ip_groups.values():
            all_ips.extend(ips)
        
        self._log(f"开始扫描网络，共 {len(all_ips)} 个IP")
        
        # 分批扫描
        for i in range(0, len(all_ips), self.batch_size):
            batch = all_ips[i:i + self.batch_size]
            tasks = [self._ping_ip(ip) for ip in batch]
            results = await asyncio.gather(*tasks)
            
            # 统计成功数量
            successful = sum(1 for r in results if r)
            self._log(f"扫描进度: {min(i+self.batch_size, len(all_ips))}/{len(all_ips)}，成功: {successful}")
            
            if self._stop_requested:
                break
        
        await asyncio.sleep(2)  # 等待ARP表更新

        
    def _analyze_arp_table(self):
        """检查Ping成功的IP是否包含设备MAC"""
        arp_table = self._get_arp_table()
        current_time = datetime.now()
        
        new_devices = 0
        for ip, mac in arp_table.items():
            is_target, device_type = self._check_mac_prefix(mac)
            if is_target:
                network = self._get_network_for_ip(ip)
                if not network:
                    continue
                
                device_key = f"{ip}_{mac}_{network}"
                
                if device_key in self.discovered_devices:
                    # 更新现有设备
                    device = self.discovered_devices[device_key]
                    device.detection_time = current_time
                else:
                    # 新设备
                    device = DeviceInfo(
                        ip=ip,
                        mac=mac,
                        device_type=device_type,
                        # first_seen=current_time,
                        detection_time=current_time,
                        # network=network
                    )
                    self.discovered_devices[device_key] = device
                    new_devices += 1
                    self._notify_device(device)
        
        if new_devices > 0:
            self._log(f"发现 {new_devices} 个新设备")
    
    async def monitor_loop(self):
        """监控循环"""
        iteration = 0
        self._log("监控循环开始")
        
        try:
            while not self._stop_requested:
                iteration += 1
                self._log(f"第 {iteration} 轮扫描开始")
                
                # 扫描网络
                await self._scan_network()
                
                # 分析ARP表
                self._analyze_arp_table()
                
                # 显示统计信息
                total_gp = sum(1 for d in self.discovered_devices.values() if d.device_type == 'GP')
                total_sp = sum(1 for d in self.discovered_devices.values() if d.device_type == 'SP')
                
                self._log(f"当前设备: GP={total_gp}, SP={total_sp}, 总计={len(self.discovered_devices)}")
                # print(self.discovered_devices)
                
                # 等待下一轮
                if not self._stop_requested:
                    self._log(f"等待 {self.scan_interval} 秒后继续...")
                    for i in range(self.scan_interval):
                        if self._stop_requested:
                            break
                        await asyncio.sleep(1)
                        
        except Exception as e:
            self._log(f"监控循环错误: {e}")
        
        self._log("监控循环结束")
    
    def stop(self):
        """停止监控"""
        self._stop_requested = True
        self._log("停止请求已发送")