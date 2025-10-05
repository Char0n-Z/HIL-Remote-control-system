# -*- coding: utf-8 -*-
import csv
import os

def create_csv_file(save_path, csv_file_name, titles):

    with open(os.path.join(save_path, csv_file_name), mode='w', newline='') as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(titles)  


def edit_csv(save_path, csv_file_name, data):
    with open(os.path.join(save_path, csv_file_name), mode='a', newline='') as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(data)  


def data_unpack(data_list,PACK_INDEX_MAP):
    data = {}
    for key, index in PACK_INDEX_MAP.items():
        data[key] = data_list[index]
    return data


# demo
if __name__ == '__main__':
    import TIME
    
    # time
    time_get = TIME.current_time()

    # index
    PACK_INDEX_MAP = {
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
    titles = ["TIME"] + [key for key in PACK_INDEX_MAP.keys()]
    create_csv_file(save_path, csv_file_name, titles)
    
    
    data_list = (1, 2, 3, 4, 5, 6, 7, 8, 4105, 4625, 5139, 5653)
    data = data_unpack(data_list)
    edit_csv(save_path, csv_file_name, [time_get] + [value for value in data.values()])
