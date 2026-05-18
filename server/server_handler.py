import csv
import os
import shutil
from logger import logger
from lock_manager import get_lock

DATA_DIR = ".\\data\\student\\"

DEFAULT_ITEM = {
    'id': None,
    'name': "No name",
    'val_photo': '2',
    'photo': None
}

# 低层文件操作

def read_item(item_id):
    item_path = DATA_DIR + item_id + "\\"
    item_info = {
        'id': None,
        'name': "No name",
        'val_photo': '0',
        'photo': None
    }

    if os.path.exists(item_path):
        try:
            with open(item_path + f'{item_id}.csv', 'r') as f:
                reader = csv.reader(f)
                for row in reader:
                    if row and row[0] == item_id:
                        item_info['id'] = row[0]
                        item_info['name'] = row[1]
                        item_info['val_photo'] = row[2]

                        if item_info['val_photo'] == '1':
                            with open(item_path + f'{item_id}.jpg', "rb") as img:
                                item_info['photo'] = img.read()
                        break
        except Exception as e:
            logger.exception(f"READ failed id={item_id}: {e}")

    return item_info


def write_item(item_info):
    item_id = item_info['id']
    base = DATA_DIR + f"{item_id}\\"

    logger.info(f"WRITE item {item_id}")

    tmp_csv = base + f"{item_id}.csv.tmp"
    final_csv = base + f"{item_id}.csv"

    with open(tmp_csv, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            item_info['id'],
            item_info['name'],
            item_info['val_photo']
        ])

    os.replace(tmp_csv, final_csv)

    if item_info['val_photo'] == "1":
        tmp_jpg = base + f"{item_id}.jpg.tmp"
        final_jpg = base + f"{item_id}.jpg"

        with open(tmp_jpg, "wb") as f:
            f.write(item_info['photo'])

        os.replace(tmp_jpg, final_jpg)


# Handler 接口

def get_item_handler(item_info):
    item_id = item_info['id']
    lock = get_lock(item_id)

    lock.acquire_read()
    try:
        logger.info(f"GET item {item_id}")
        result = read_item(item_id)
        if result['id']:
            return None, result
        return "Non-existent", None
    finally:
        lock.release_read()


def delete_item_handler(item_info):
    item_id = item_info['id']
    lock = get_lock(item_id)

    lock.acquire_write()
    try:
        logger.warning(f"DELETE item {item_id}")
        item_path = DATA_DIR + item_id + "\\"
        if os.path.exists(item_path):
            shutil.rmtree(item_path)
            return None, None
        return "Non-existent", None
    finally:
        lock.release_write()


def add_item_handler(item_info):
    item_id = item_info['id']
    lock = get_lock(item_id)

    lock.acquire_write()
    try:
        logger.info(f"ADD item {item_id}")
        item_path = DATA_DIR + item_id + "\\"
        if os.path.exists(item_path):
            return "Already exists", None

        os.mkdir(item_path)
        write_item(item_info)
        return None, None
    finally:
        lock.release_write()


def update_item_handler(item_info):
    item_id = item_info['id']
    lock = get_lock(item_id)

    lock.acquire_write()
    try:
        logger.info(f"UPDATE item {item_id}")
        item_path = DATA_DIR + item_id + "\\"
        if not os.path.exists(item_path):
            return "Non-existent", None

        old = read_item(item_id)

        for key in item_info:
            if key == "id":
                continue
            if key == "photo":
                if item_info.get("val_photo") == "1":
                    old["photo"] = item_info["photo"]
            else:
                old[key] = item_info[key]

        write_item(old)
        return None, None
    finally:
        lock.release_write()

# 通用校验 + 路由

def check_item_info(item_info):
    for key in DEFAULT_ITEM:
        if key not in item_info:
            item_info[key] = DEFAULT_ITEM[key]

    if not item_info.get("id"):
        return False

    if len(item_info) != len(DEFAULT_ITEM):
        return False

    if (item_info['val_photo'] == '1' and not item_info['photo']) or \
       (item_info['photo'] and item_info['val_photo'] == '0'):
        return False

    return True


def handler(instr, item_info):
    if not check_item_info(item_info) or instr not in HANDLER_FUNC_DICT:
        logger.error(f"INVALID request instr={instr}, data={item_info}")
        return "Invalid values", None

    return HANDLER_FUNC_DICT[instr](item_info)


HANDLER_FUNC_DICT = {
    'delete': delete_item_handler,
    'add': add_item_handler,
    'get': get_item_handler,
    'update': update_item_handler,
}
