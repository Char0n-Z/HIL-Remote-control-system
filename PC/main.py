from TIME import current_time
import save
import rise_ttl
import serial
import time

# time
time_get = current_time()

# msgindex
TELEMETRY_INDEX = {
    "APPS_PERCENT": 0,
    "PITOT_TUBE": 1,
    "TEMPERATURE": 2,
    "FRONTPRESSURE": 3,
    "BACKEPRESSURE": 4,
    "LT_LEFT": 5,
    "LT_RIGHT": 6,
    "DEGREE": 7,
    "SPEED_LEFT": 8,
    "SPEED_RIGHT": 9,
    "WHEEL_LEFT": 10,
    "WHEEL_RIGHT": 11
}


# save file
save_path = 'C:/data'
csv_file_name = f"PC_output_{time_get}.csv"
titles = ["TIME"] + [key for key in TELEMETRY_INDEX.keys()]
save.create_csv_file(save_path, csv_file_name, titles)


# main
try:
    
    rewrite = False 
    ser_read = serial.Serial(port="COM5",  
                    baudrate=9600,
                    bytesize=serial.EIGHTBITS,
                    parity=serial.PARITY_NONE,
                    stopbits=serial.STOPBITS_ONE,
                    ) 
    
    if not ser_read.is_open:
        ser_read.open()     
    print("Serial ports opened successfully.")
        
    parser = rise_ttl.ttl_parser(rise_ttl.FRAME_TYPE_TELEMETRY) 
    
    while True:
        buffer = ser_read.read()
        parser.parse(buffer)
        f = parser.get_all_frames()
        for frame in f:
            data_list = frame.unpack()
            
            #save
            data = save.data_unpack(data_list,TELEMETRY_INDEX)
            print(data)
            save.edit_csv(save_path, csv_file_name, [time_get] + [value for value in data.values()])
                        
        time.sleep(0.01)

except KeyboardInterrupt:
    print("Exiting due to keyboard interrupt.")

finally:
    ser_read.close()
    print("Serial ports closed.")
