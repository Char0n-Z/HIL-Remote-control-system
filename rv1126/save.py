# -*- coding: utf-8 -*-
import csv
import os


def create_csv_file(save_path, csv_file_name, titles):

    with open(os.path.join(save_path, csv_file_name), mode='w', newline='') as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(titles)  # 鍐欓敓鏂ゆ嫹閿熸枻鎷烽敓鏂ゆ嫹閿燂拷


def edit_csv(save_path, csv_file_name, data):
    with open(os.path.join(save_path, csv_file_name), mode='a', newline='') as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(data)  # 閸愭瑥鍙嗛弫鐗堝祦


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
