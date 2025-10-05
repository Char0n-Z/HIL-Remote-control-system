import rise_ttl

class telemetry_parser(rise_ttl.ttl_parser):
    def __init__(self):
        super().__init__(rise_ttl.FRAME_TYPE_TELEMETRY)


if __name__ == '__main__':
    data = [1, 2, 3, 4, 5, 6, 7, 1000, 1000, 2500, 2500]
    print("packing ttl_can data")
    f265 = rise_ttl.ttl_frame()
    f265.pack([0,0,7,265]+data[:7])
    f1031 = rise_ttl.ttl_frame()
    f1031.pack([0,0,8,1031]+data[7:])
    print(f265.data)
    print(f1031.data)
    print("packing ttl_telemetry data")
    f_telemetry = rise_ttl.ttl_frame(None,rise_ttl.FRAME_TYPE_TELEMETRY)
    f_telemetry.pack(data)
    print(f_telemetry.data)
    print("getting ttl_frame with headers")
    print(f_telemetry.get(True))
    print("parsing ttl_telemetry data using telemetry_parser")
    tp = telemetry_parser()
    tp.parse(f_telemetry.get(True))
    f_tp = tp.get_all_frames()[0]
    print(f_tp.data)