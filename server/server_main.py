import socket
import time
from server_thread import ThreadPoolManger
from server_shttp import *
from logger import logger

MAXNUM_WAITING = 1000
MAXNUM_THREAD = 20
MAXNUM_THREAD_MAX = 50

SERVER_ADDR = ('127.0.0.1', 8998)
MAX_LATENCY = 1000

def run(index, connection):
    start_time = time.time()
    logger.info(f"Connection {index} started")

    try:
        connection.settimeout(MAX_LATENCY)

        while True:
            buf = connection.recv(MAXSIZE_BUFF)
            if not buf:
                break

            status_code, instr, item_info = request_parsing(buf)

            t0 = time.time()
            if status_code == 200:
                error, item_info = handler(instr, item_info)
                if error:
                    status_code = ERROR_DICT[error]

            cost = time.time() - t0
            if cost > 0.5:
                logger.warning(
                    f"SLOW handler instr={instr} id={item_info.get('id')} cost={cost:.2f}s"
                )

            send_mess = response_message(status_code=status_code, item_info=item_info)
            connection.send(send_mess)

    except socket.timeout:
        logger.warning(f"Connection {index} timeout")
    except Exception as e:
        logger.exception(f"Connection {index} error: {e}")
    finally:
        connection.close()
        total = time.time() - start_time
        logger.info(f"Connection {index} closed, total={total:.2f}s")


# Server 启动
g_thread_pool = ThreadPoolManger(MAXNUM_THREAD, MAXNUM_THREAD_MAX)

if __name__ == "__main__":
    logger.info("Server starting...")

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(SERVER_ADDR)
    sock.listen(MAXNUM_WAITING)

    logger.info(f"Listening on {SERVER_ADDR}, max_conn={MAXNUM_WAITING}")

    index = 0
    while True:
        client_conn, client_addr = sock.accept()
        index += 1
        logger.info(f"Accepted client {index} from {client_addr}")
        g_thread_pool.add_job(run, index, client_conn)
