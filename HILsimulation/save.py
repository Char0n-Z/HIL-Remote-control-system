# -*- coding: utf-8 -*-
import csv
import os
from datetime import datetime



class save():
    # 时间
    def current_time():
        TIME = datetime.now().strftime("%Y%m%d_%H%M%S") # 获取当前时间作为字符串，格式为年月日时分秒
        return(TIME)
    
    def create_csv_file(save_path, csv_file_name, titles):
        with open(os.path.join(save_path, csv_file_name), mode='w', newline='') as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(titles)  

    def edit_csv(save_path, csv_file_name, data):
        with open(os.path.join(save_path, csv_file_name), mode='a', newline='') as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(data)  
            
    def HIL(voltage):
        TIME = save.current_time()
        save_path = './data'
        csv_file_name = f"voltage_log_{TIME}.csv"
        titles = ["TIME", "I2C_ADDR", "A0 (mV)", "A1 (mV)", "A2 (mV)", "A3 (mV)"]
        
        if not os.path.exists(save_path):
            os.makedirs(save_path)
        save.create_csv_file(save_path, csv_file_name, titles)
        
        save.edit_csv(save_path, csv_file_name, [TIME, voltage])


# demo
if __name__ == '__main__':
    current_time = "20230814_123456"
    can_id = "123"
    dlc = "8"
    data = "1A2B3C4D"

    save_path = 'C:\Data'
    csv_file_name = f"output_{current_time}.csv"
    titles = ["TIME", "ID", "DLC", "DATA"]

    # create file
    create_csv_file(save_path, csv_file_name, titles)

    # data writing test
    for i in range(10):
        edit_csv(save_path, csv_file_name, [current_time, can_id, dlc, data])
