# simple ttl helper to handle data transmission between RISE units
# 
# adopted message structure from
# ttl-can module mode-2 messages
# 
# 0xAA [data] 0x7A
# 15 byte [data] length for ttlcan
# 40 byte [data] length for telemetry
#
# WARNING:
# * no can message error checks in data packing & unpacking, make sure the input is valid


from queue import Queue
import struct
from unittest.mock import DEFAULT


TTLCAN_MESSAGE_STRUCTURE_CFG = ">BBBL"
TTLCAN_MESSAGE_STRUCTURE_DATA = {
    513: "<BH",
    265: ">BBBBBBB",
    1031:">HHHH",
    1500:">HHHH",
    1501:">HHHH",
    1502:">HHHH",
    1503:">HHHH"
}
TTLCAN_MESSAGE_LENGTH_CFG = 7
TTLCAN_MESSAGE_LENGTH_DATA = 8
TTLCAN_MESSAGE_LENGTH = TTLCAN_MESSAGE_LENGTH_CFG + TTLCAN_MESSAGE_LENGTH_DATA
TTLCAN_CFG_ADDR = 0
TTLCAN_DATA_ADDR = 7

TTLCAN_INDEX_IDE = 0
TTLCAN_INDEX_RTR = 1
TTLCAN_INDEX_DLC = 2
TTLCAN_INDEX_ID = 3
TTLCAN_INDEX_DATA = 4


# TELEMETRY_MESSAGE_STRUCTURE = []
TELEMETRY_MESSAGE_STRUCTURE = ">BBBBBBBBHHHH"
TELEMETRY_MESSAGE_LENGTH = 16
TELEMETRY_INDEX_DATA = 0


FRAME_TYPE_TTLCAN = 0
FRAME_TYPE_TELEMETRY = 1
DEFAULT_FRAME_TYPE = FRAME_TYPE_TTLCAN
FRAME_SIZE = {
    FRAME_TYPE_TTLCAN:TTLCAN_MESSAGE_LENGTH,
    FRAME_TYPE_TELEMETRY:TELEMETRY_MESSAGE_LENGTH
}


def HANDLE_TTL_ERROR(e:Exception):
    print(e.args)
    return False



class ttl_frame():
    def __init__(self,frame:"ttl_frame"=None,type=DEFAULT_FRAME_TYPE)->None:
        if frame is not None:
            self.data = frame.data
            self.type = frame.type
        else:
            try:
                self.data = bytearray(FRAME_SIZE[type])
                self.type = type
            except Exception as e:
                #something is WRONG!
                self.type = None
                self.data = None
                raise Exception("could not initialize frame",type)
    def set(self,data:bytearray=None,skip_validation:bool=True)->bool:
        try:
            if FRAME_SIZE[self.type] == len(data):
                if skip_validation or self.validate(data):
                    self.data = data
                else:
                    raise Exception("invalid data",self.type,data)
            else:
                raise Exception("data length does not match",self.type, FRAME_SIZE[self.type], data)
        except Exception as e:
            HANDLE_TTL_ERROR(e)
            return False
        return True
    def get(self,with_indicators=False)->bytearray:
        # updated to support message packet with header/tail data
        # by setting 'with_indicators' parameter to True
        if not with_indicators:
            return self.data
        else:
            return b'\xAA' + self.data + b'\x7a'
    def validate(self,data=None)->bool:
        if data is None:
            data = self.data
        if self.___unpack(data) is None:
            return False
        else:
            return True
    def __unpack(self,data=None,format=None)->list:
        try:
            if data is None:
                data = self.data
            if self.type==FRAME_TYPE_TTLCAN:
                msg_cfg = struct.unpack(TTLCAN_MESSAGE_STRUCTURE_CFG,data[TTLCAN_CFG_ADDR:TTLCAN_CFG_ADDR+TTLCAN_MESSAGE_LENGTH_CFG])
                if format is None:
                    msg_id = msg_cfg[TTLCAN_INDEX_ID]
                    format = TTLCAN_MESSAGE_STRUCTURE_DATA[msg_id]
                msg_dlc = struct.calcsize(format)
                msg_data = struct.unpack(format,data[TTLCAN_DATA_ADDR:TTLCAN_DATA_ADDR+msg_dlc])
                return msg_cfg + msg_data
            elif self.type == FRAME_TYPE_TELEMETRY:
                if format is None:
                    format = TELEMETRY_MESSAGE_STRUCTURE
                msg_data = struct.unpack(format,data)
                return msg_data
        except Exception as e:
            HANDLE_TTL_ERROR(e)
            return None
    def unpack(self,format=None)->list:
        return self.__unpack(self.data,format)
    def pack(self,data:list)->bool:
        # fixed packing errors caused by passing data as a list type parameter
        try:
            if self.type == FRAME_TYPE_TTLCAN:
                cfg_idx_tail = len(TTLCAN_MESSAGE_STRUCTURE_CFG)-1
                msg_cfg = struct.pack(TTLCAN_MESSAGE_STRUCTURE_CFG,*data[:cfg_idx_tail])
                msg_id = data[TTLCAN_INDEX_ID]
                msg_dlc = data[TTLCAN_INDEX_DLC]
                data_idx_tail = cfg_idx_tail + msg_dlc
                msg_data = struct.pack(TTLCAN_MESSAGE_STRUCTURE_DATA[msg_id],*data[cfg_idx_tail:data_idx_tail])
                self.data = bytearray(TTLCAN_MESSAGE_LENGTH)
                for i in range(TTLCAN_MESSAGE_LENGTH_CFG):
                    self.data[i] = msg_cfg[i]
                for j in range(len(msg_data)):
                    self.data[TTLCAN_MESSAGE_LENGTH_CFG+j]=msg_data[j] 
            elif self.type == FRAME_TYPE_TELEMETRY:
                msg_data = struct.pack(TELEMETRY_MESSAGE_STRUCTURE,*data)
                self.data = bytearray(TELEMETRY_MESSAGE_LENGTH)
                for i in range(len(msg_data)):
                    self.data[i] = msg_data[i]
            else:
                raise Exception("message type not recognized",self.type)
        except Exception as e:
            HANDLE_TTL_ERROR(e)
            return False
        return True


class ttl_parser:
    frame = ttl_frame()
    _buffer = bytearray()
    queue = Queue()
    type = DEFAULT_FRAME_TYPE
    def __init__(self,type=DEFAULT_FRAME_TYPE):
        self.type = type
        self.reset_frame()
        self.reset_buffer()
        self.reset_queue()
    def reset_frame(self):
        self.frame = ttl_frame(None,self.type)
    def reset_buffer(self):
        self.buffer = bytearray()
    def reset_queue(self):
        self.queue = Queue()
    def parse(self,data:bytearray=[])->None:
        data = self._buffer + data
        cursor = 0
        while cursor < len(data):
            if data[cursor] == int(b'\xAA'[0]):
                if cursor + FRAME_SIZE[self.type] + 2 <= len(data):
                    #has enough data to parse
                    if data[cursor+FRAME_SIZE[self.type]+1] == int(b'\x7A'[0]):
                        #matches
                        if self.frame.set(data[cursor+1:cursor+1+FRAME_SIZE[self.type]]):
                            self.queue.put_nowait(ttl_frame(self.frame))
                        self.reset_frame()
                        cursor += (FRAME_SIZE[self.type]+2)
                    else:
                        #tail byte 0x7A error
                        cursor +=1
                else:
                    # does not have enough data to parse
                    cursor = 0
                    break
            else:
                # waste data before header byte 0xAA
                cursor += 1
        self._buffer = data[cursor:]
    def get_frame(self)->ttl_frame:
        if not self.queue.empty():
            return self.queue.get_nowait()
        else:
            return None
    def get_all_frames(self)->list:
        result = [self.get_frame()]
        while not result[-1] is None:
            result += [self.get_frame()]
        return result[0:-1]




if __name__ == '__main__': #demo
    parser = ttl_parser()
    parser.parse(bytearray(b'\xAA\x00\x00\x03\x00\x00\x02\x01\x01\x01\x01\x00\x00\x00\x00\x00\x7A'))
    f = parser.get_all_frames()
    print("---Normal Operation---")
    for i in f:
        print(i.get())
    parser.parse(bytearray(b'\xAA\x00\x00\x03\x00\x00\x02\x01\x05\x01'))
    f = parser.get_all_frames()
    print("---Incomplete Data---")
    for i in f:
        print(i.get())
    parser.parse(bytearray(b'\x01\x00\x00\x00\x00\x00\x7A\xAA\x00\x00\x04\x00\x00\x02\x04\x01\x01\x01\x00\x00\x00\x00\x00\x7A'))
    f = parser.get_all_frames()
    print("---Incomplete followup/Multi-Frame Data---")
    for i in f:
        print(i.get())
    print("---Structure Changes---")
    print("actual data")
    print(f[0].get())
    print(f[1].get())
    print("unpack with predifiend CAN format")
    print(f[0].unpack())
    print(f[1].unpack())
    print("using new format '<HB'")
    print(f[0].unpack("<HB"))
    print(f[1].unpack("<HB"))