from datetime import datetime
from local_data import read_list, write_list

def record(name):
    try:
        entries = read_list("activity.json")
        entries.insert(0, {"time":datetime.now().isoformat(timespec="seconds"), "app":name})
        write_list("activity.json", entries[:200])
    except OSError:
        pass
