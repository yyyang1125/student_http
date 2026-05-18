from typing import ItemsView
from server_handler import handler
from server_thread import *
import datetime
import socket



MAXSIZE_BUFF = 1024*1024

DEFAULT_ENCODING = "utf-8"
STATUS_CODE = [200, 301, 400, 401, 404, 505]
SUPPORTED_VERSION = ["1.0"]
USING_VERSION = "1.0"
HEAD_LENGTH = 100
METHOD_DICT = {
    "GET": "get",
    "DELETE": "delete",
    "HEAD": "test",
    "POST": "update",
    "PUT": "add",
}
STATUS_CODE_DICT = {
    "OK": 200,
    "Moved Permanently": 301,
    "Bad Request": 400,
    "Unauthorized": 401,
    "Not Found": 404,
    "Not Supported": 505,
}
ERROR_DICT = {
    "Non-existent": 404,
    "Already exists": 400,
    "Invalid values": 400,
}
METHOD_FIELDS = {
    "get": {"id"},
    "delete": {"id"},
    "update": {"id", "name", "val_photo", "photo"},
    "add": {"id", "name", "val_photo", "photo"},
}

def response_message(version="1.0", status_code=200, host="127.0.0.1", item_info=None):
    content_length, content = content_message(item_info)
    header = header_messsage(version, status_code, host, content_length)
    return  header + content

def header_messsage(version, status_code, host, Content_Length):
    date = str(datetime.datetime.now())
    head = "{0} {1}\nHost {2}\nDate {3}\nContent-Length {4}\n".format(
        version, status_code, host, date, Content_Length)
    head += (HEAD_LENGTH - 1 - len(head)) * ' ' + '\n'
    return head.encode(DEFAULT_ENCODING)

def content_message(item_info):
    if item_info is None:
        return 0, b''

    content = ""
    binary_data = b''

    for key in item_info:
        if key != "photo":
            content += f"{key} {item_info[key]}\n"

    if item_info.get("val_photo") == "1":
        photo = item_info.get("photo")
        if isinstance(photo, (bytes, bytearray)):
            binary_data = photo

    return len(content), content.encode(DEFAULT_ENCODING) + binary_data

def check_header(head_dict):
    status_code = 200
    if head_dict["version"] not in SUPPORTED_VERSION:
        status_code = 505
    if head_dict["method"] not in METHOD_DICT:
        status_code = 400
    return status_code

def request_parsing(mess):

    head = bytes.decode(mess[:HEAD_LENGTH])
    head_dict = {}
    head_lines = head.split('\n')

    head_dict["method"], head_dict["version"] = head_lines[0].split(' ')
    for line in head_lines[1:-2]:
        key, value = line.split(' ', 1)
        head_dict[key] = value

    status_code = check_header(head_dict)

    instr = METHOD_DICT[head_dict["method"]]
    item_info = content_parsing(mess[HEAD_LENGTH:], int(head_dict["Content-Length"]))

    # 按 method 过滤字段
    allowed = METHOD_FIELDS[instr]
    item_info = {k: v for k, v in item_info.items() if k in allowed}

    return status_code, instr, item_info


def content_parsing(content, decode_len):
    if len(content) == 0:
        return {}
    head = bytes.decode(content[:decode_len])
    item_info = {}
    items = head.split('\n')
    for item in items[:-1]:
        key, value = item.split(' ', 1)
        item_info[key] = value
    if "val_photo" in item_info and item_info["val_photo"] == "1":
        item_info["photo"] = content[decode_len:]

    return item_info