from DFRobot_ADS1115 import ADS1115

# 定义增益常量
ADS1115_REG_CONFIG_PGA_6_144V = 0x00  # 6.144V range = Gain 2/3
ADS1115_REG_CONFIG_PGA_4_096V = 0x02  # 4.096V range = Gain 1
ADS1115_REG_CONFIG_PGA_2_048V = 0x04  # 2.048V range = Gain 2 (default)
ADS1115_REG_CONFIG_PGA_1_024V = 0x06  # 1.024V range = Gain 4
ADS1115_REG_CONFIG_PGA_0_512V = 0x08  # 0.512V range = Gain 8
ADS1115_REG_CONFIG_PGA_0_256V = 0x0A  # 0.256V range = Gain 16

# 创建ADS1115实例
ads1115 = ADS1115()

def read_voltage(addr):
    # 设置I2C地址
    ads1115.set_addr_ADS1115(addr)
    # 设置增益和输入电压范围
    ads1115.set_gain(ADS1115_REG_CONFIG_PGA_6_144V)
    # 获取通道的电压值
    adc0 = ads1115.read_voltage(0)
    adc1 = ads1115.read_voltage(1)
    adc2 = ads1115.read_voltage(2)
    adc3 = ads1115.read_voltage(3)
    Vol_list = [adc0['r'], adc1['r'], adc2['r'], adc3['r']]
    return Vol_list


if __name__ == '__main__':
    # 初始化ADS1115对象
    address = {0x48:1500, 0x49:1501, 0x4A:1502, 0x4B:1503}  # CANID:Desimal
    
    while True:
        for add in address.keys():
            Vol_list = read_voltage(add)
            print(Vol_list)
