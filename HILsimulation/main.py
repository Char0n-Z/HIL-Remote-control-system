import save
import ADS1115_read
import packer
import time

address = {0x48:1500, 0x49:1501, 0x4A:1502, 0x4B:1503}  # CANID:Desimal

# 主循环
while True:
    for add in address.keys():
        voltage = ADS1115_read.read_voltage(add)
        print(f"I2C Address: {hex(add)}")
        print(voltage)

        # 记录CSV日志
        save.save.HIL(voltage)
        
        # 构建CAN报文
        packer.pack(add, address, voltage)
        
    # 暂停0.2秒
    time.sleep(0.2)
