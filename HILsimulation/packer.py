import rise_ttl
import serial

ser_send = serial.Serial(port="/dev/serial0",              #/dev/ttyUSB0
                    baudrate=9600,
                    bytesize=serial.EIGHTBITS,
                    parity=serial.PARITY_NONE,
                    stopbits=serial.STOPBITS_ONE,
                    ) 

def pack(add, address, can_data):
    can_id = address[add]  # 示例CAN ID
    can_frame = rise_ttl.ttl_frame()
    can_frame.pack([0, 0, 8, can_id] + can_data)  # 打包CAN报文
    data = can_frame.get(True)
    ser_send.write(data)  # 发送CAN报文

