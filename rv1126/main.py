# -*- coding: utf-8 -*-
import serial
import save
import rise_ttl

ser_read = serial.Serial(port="/dev/ttyUSB0",              #/dev/ttyUSB0
                baudrate=9600,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                ) 

ser_send = serial.Serial(port="/dev/ttyUSB1",              #/dev/ttyUSB1 
                baudrate=9600,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                ) 

if not ser_read.is_open:
    ser_read.open()     
print("Serial ports opened successfully.")
if not ser_send.is_open:
    ser_send.open()     
print("Serial ports opened successfully.")  

if rewrite == False:
    LoopPermission = True
else:
    LoopPermission = False
    
parser = rise_ttl.ttl_parser(rise_ttl.FRAME_TYPE_TTLCAN) 

while LoopPermission == True:
    buffer = ser_read.read_all()
    parser.parse(buffer)
    #print(buffer)
    f = parser.get_all_frames()
    for frame in f:
        raw_data = frame.unpack()
        ide = raw_data[rise_ttl.TTLCAN_INDEX_IDE]
        rtr = raw_data[rise_ttl.TTLCAN_INDEX_RTR]
        dlc = raw_data[rise_ttl.TTLCAN_INDEX_DLC]
        can_id = raw_data[rise_ttl.TTLCAN_INDEX_ID]
        data= raw_data[rise_ttl.TTLCAN_INDEX_DATA:]
        
        _time = current_time()
        
        # save
        can_list = [_time,can_id,dlc,data]
        save.edit_csv(save_path, csv_file_name, [time_get, can_id, dlc, data])
        
        # PACK
        if can_id == 513:
            data_513 = list(data[1:]) + [0] * (1 - len(data[1:]))
        elif can_id == 265:
            data_265 = list(data) + [0] * (7 - len(data))
        elif can_id == 1031:
            data_1031 = list(data) + [0] * (4 - len(data))
            
        
    combined_data = data_513 + data_265 + data_1031 
    print(combined_data)  
    f_telemetry = rise_ttl.ttl_frame(None,rise_ttl.FRAME_TYPE_TELEMETRY)
    f_telemetry.pack(combined_data)
    data_pkg = f_telemetry.get(True)  
    ser_send.write(data_pkg)
    time.sleep(0.5)

except KeyboardInterrupt:
print("Exiting due to keyboard interrupt.")

finally:
ser_read.close()
print("Serial ports closed.")
