from TIME import current_time
import save
import rise_ttl
import serial
import time


# time
time_get = current_time()

can_id = None
dlc = None
data = None

# save file
save_path = 'C:/data'
csv_file_name = f"2W_output_{time_get}.csv"
titles = ["TIME", "ID", "DLC", "DATA"]
save.create_csv_file(save_path, csv_file_name, titles)

# byteorder
byteorder = 'positive'


# main
try:
    
    rewrite = False 
    ser_read = serial.Serial(port="COM6",       #/dev/ttyUSB1
                    baudrate=9600,
                    bytesize=serial.EIGHTBITS,
                    parity=serial.PARITY_NONE,
                    stopbits=serial.STOPBITS_ONE,
                    ) 

    
    if not ser_read.is_open:
        ser_read.open()     
    print("Serial ports opened successfully.")

    if rewrite == False:
        LoopPermission = True
    else:
        LoopPermission = False
        
    parser = rise_ttl.ttl_parser(rise_ttl.FRAME_TYPE_TTLCAN) 
    
    while LoopPermission == True:
        buffer = ser_read.read_all()
        parser.parse(buffer)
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
            print(can_list)
            save.edit_csv(save_path, csv_file_name, [time_get, can_id, dlc, data])

        time.sleep(0.5)

except KeyboardInterrupt:
    print("Exiting due to keyboard interrupt.")

finally:
    ser_read.close()
    print("Serial ports closed.")
