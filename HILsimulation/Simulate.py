#import save
#import packer
import time
from UI import IntegerDataEditor  # 假设之前的类保存在这个文件中

# 初始化地址列表
address = [0x48, 0x49, 0x4A, 0x4B]  # CAN ID列表

# 创建数据编辑器实例
editor = IntegerDataEditor(
    initial_data=[
        [0, 0, 0, 0],  # 0x48组初始数据
        [0, 0, 0, 0],  # 0x49组初始数据
        [0, 0, 0, 0],  # 0x4A组初始数据
        [0, 0, 0, 0]   # 0x4B组初始数据
    ],
    send_interval=0.1
)

def data_updated(data: dict[int, list[int]]):
    """数据更新回调函数"""
    print("数据更新通知:", data)

# 设置回调函数
editor.update_callback = data_updated

# 主循环
while True:
    try:
        # 从编辑器获取最新数据
        current_data = editor.get_next_data()
        
        for can_id in address:
            if can_id in current_data:
                voltage_data = current_data[can_id]
                print(voltage_data)
                # 记录CSV日志
                #save.save.HIL(voltage_data)
                
                # 构建CAN报文
                #packer.pack(can_id, address, voltage_data)
            else:
                print(f"警告: 未找到CAN ID {hex(can_id)} 对应的数据")
        
        # 暂停0.2秒
        time.sleep(1)
        
    except KeyboardInterrupt:
        print("正在停止程序...")
        editor.stop()
        break
    except Exception as e:
        print(f"发生错误: {str(e)}")
        time.sleep(1)  # 错误后暂停1秒再继续

print("程序已停止")
