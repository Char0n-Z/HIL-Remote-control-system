# -*- coding: utf-8 -*-
from datetime import datetime

# 时间
def current_time():
    TIME = datetime.now().strftime("%Y%m%d_%H%M%S") # 获取当前时间作为字符串，格式为年月日时分秒
    return(TIME)

if __name__ == '__main__': #demo
    TIME = current_time()
    print(TIME)
