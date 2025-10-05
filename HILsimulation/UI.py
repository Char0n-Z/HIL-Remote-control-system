import tkinter as tk
from tkinter import ttk, messagebox
import threading
import queue
import time
from typing import Dict, Callable, Optional, List

class IntegerDataEditor:
    def __init__(self, initial_data: Optional[List[List[int]]] = None, 
                 update_callback: Optional[Callable[[Dict[int, List[int]]], None]] = None,
                 send_interval: float = 0.1):
        """
        初始化整数数据编辑器
        
        参数:
            initial_data: 初始数据 (4x4整数矩阵)，如果为None则初始化为0
            update_callback: 当数据更新时的回调函数
            send_interval: 数据发送间隔(秒)
        """
        # 初始化数据 (4组，每组4个整数)
        if initial_data is None:
            self.data = [[0 for _ in range(4)] for _ in range(4)]
        else:
            if len(initial_data) != 4 or any(len(group) != 4 for group in initial_data):
                raise ValueError("初始数据必须是4组，每组4个元素的列表")
            self.data = [group.copy() for group in initial_data]
        
        # 组标识符
        self.group_ids = [0x48, 0x49, 0x4A, 0x4B]
        self.last_modified_time = 0  # 记录最后修改时间
        self.send_interval = send_interval
        
        self.update_callback = update_callback
        self.data_queue = queue.Queue()
        self.running = True
        
        # 启动UI线程
        self.ui_thread = threading.Thread(target=self._run_ui, daemon=True)
        self.ui_thread.start()
        
        # 启动数据发送线程
        self.sender_thread = threading.Thread(target=self._send_data, daemon=True)
        self.sender_thread.start()
    
    def _run_ui(self):
        """运行整数数据UI界面"""
        self.root = tk.Tk()
        self.root.title("整数数据编辑器 (0x48-0x4B)")
        
        # 验证函数 - 只允许整数输入
        def validate_int_input(new_value):
            if new_value == "":
                return True
            try:
                int(new_value)
                return True
            except ValueError:
                return False
        
        vcmd = (self.root.register(validate_int_input), '%P')
        
        # 创建4个frame，每个frame包含4个数据输入框
        self.frames = []
        self.entries = []
        
        for i in range(4):
            frame = ttk.LabelFrame(self.root, text=f"数据组 {hex(self.group_ids[i])}")
            frame.grid(row=0, column=i, padx=5, pady=5, sticky="nsew")
            self.frames.append(frame)
            
            group_entries = []
            for j in range(4):
                label = ttk.Label(frame, text=f"数据 {j+1}:")
                label.grid(row=j, column=0, padx=5, pady=2, sticky="w")
                
                entry = ttk.Entry(
                    frame, 
                    validate="key", 
                    validatecommand=vcmd
                )
                entry.insert(0, str(self.data[i][j]))
                entry.grid(row=j, column=1, padx=5, pady=2)
                entry.bind("<FocusOut>", lambda e, i=i, j=j: self._update_data(i, j, e.widget.get()))
                entry.bind("<Return>", lambda e, i=i, j=j: self._update_data(i, j, e.widget.get()))
                group_entries.append(entry)
            
            self.entries.append(group_entries)
        
        # 添加关闭窗口时的处理
        self.root.protocol("WM_DELETE_WINDOW", self.stop)
        self.root.mainloop()
    
    def _update_data(self, group_idx: int, data_idx: int, value: str):
        """更新整数数据"""
        try:
            new_value = int(value) if value else 0  # 空字符串视为0
            if self.data[group_idx][data_idx] != new_value:
                self.data[group_idx][data_idx] = new_value
                self.last_modified_time = time.time()  # 更新最后修改时间
                if self.update_callback:
                    self.update_callback(self.get_data_with_ids())
        except ValueError:
            # 理论上不会发生，因为有输入验证
            self.entries[group_idx][data_idx].delete(0, tk.END)
            self.entries[group_idx][data_idx].insert(0, str(self.data[group_idx][data_idx]))
            messagebox.showerror("错误", "请输入有效的整数值")
    
    def _send_data(self):
        """持续发送整数数据到队列"""
        last_sent_time = 0
        
        while self.running:
            current_time = time.time()
            
            # 如果距离上次修改时间小于2个发送间隔，或者距离上次发送时间超过发送间隔，则发送数据
            if (current_time - self.last_modified_time < 2 * self.send_interval or 
                current_time - last_sent_time >= self.send_interval):
                self.data_queue.put(self.get_data_with_ids())
                last_sent_time = current_time
            
            time.sleep(self.send_interval / 2)  # 检查频率是发送频率的2倍
    
    def get_data(self) -> List[List[int]]:
        """获取当前数据(不带标识符)"""
        return [group.copy() for group in self.data]
    
    def get_data_with_ids(self) -> Dict[int, List[int]]:
        """获取带标识符的当前整数数据"""
        return {self.group_ids[i]: self.data[i].copy() for i in range(4)}
    
    def get_next_data(self) -> Dict[int, List[int]]:
        """获取下一个数据更新(带标识符)"""
        return self.data_queue.get()
    
    def stop(self):
        """停止数据发送和UI"""
        self.running = False
        if hasattr(self, 'root'):
            self.root.quit()
            self.root.destroy()
    
    def __del__(self):
        self.stop()

# 示例用法
if __name__ == "__main__":
    # 初始化数据 (可选)
    initial_data = [
        [1, 2, 3, 4],
        [5, 6, 7, 8],
        [9, 10, 11, 12],
        [13, 14, 15, 16]
    ]
    
    def data_updated(data: Dict[int, List[int]]):
        print("数据已更新:")
        for group_id, values in data.items():
            print(f"组 {hex(group_id)}: {values}")
    
    # 创建编辑器实例
    editor = IntegerDataEditor(initial_data, update_callback=data_updated, send_interval=0.1)
    
    # 在主线程中获取数据
    try:
        while True:
            data = editor.get_next_data()
            print("\n接收到整数数据:")
            for group_id, values in data.items():
                print(f"组 {hex(group_id)}: {values}")
    except KeyboardInterrupt:
        editor.stop()
