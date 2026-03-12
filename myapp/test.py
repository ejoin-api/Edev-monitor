import ipaddress
import psutil
import socket
import platform
import subprocess

def get_local_network_prefixes():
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
                       parts = str(ip).split('.')
                       if len(parts) == 4:
                         prefix = '.'.join(parts[:3])
                         prefixes.add(prefix)
        
        return prefixes

def check_network_prefixes(user_prefixes):
        """
        检查用户输入网段是否与本机连通
        """
        local_prefixes = get_local_network_prefixes()
        print(f"local prefixes: {local_prefixes}")
        missing = []
        for user_prefix in user_prefixes:
             if user_prefix not in local_prefixes:
                  missing.append(user_prefix)
        return missing

def get_network_interface():
        """
        自动获取合适的网络接口名称
        """
        try:
             for iface_name, iface_addrs in psutil.net_if_addrs().items():
                    for addr in iface_addrs:
                        if addr.family == socket.AF_INET and not addr.address.startswith('127.'):
                            return iface_name, iface_addrs
        except:
            return None

def add_ip_to_interface(ip_address, netmask):
        """
        添加IP到自动检测到的接口（需管理员权限）
        """
        interface = get_network_interface()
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
        
def format_mac(mac):
        if len(mac) == 8:
            return '-'.join([mac[i:i+2] for i in range(0, 8, 2)])

# print(get_local_network_prefixes())
test = ['192.168.1', '192.168.2']
# test.append()
# check_network_prefixes(test)
print(check_network_prefixes(test))
# print(get_network_interface())
print(format_mac('11223344'))
print(len('1'))
# add_ip_to_interface('192.168.40.156', '255.255.252.0')

