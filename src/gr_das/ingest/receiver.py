import asyncio
import socket

import pandas as pd

from ..config import CSV_PATH, PARQUET_PATH, UDP_IP, UDP_PORT
from ..logging import get_logger
from ..utils.io import append_csv, write_parquet

FIELDS = [
    't',
    'speed_kph',
    'rpm',
    'throttle',
    'brake',
    'gear',
    'steer_deg',
    'lat_g',
    'lon_g',
    'lat',
    'lon',
    'alt',
    'tyre_temp_fl',
    'tyre_temp_fr',
    'tyre_temp_rl',
    'tyre_temp_rr',
]
FLUSH_BATCH = 50

logger = get_logger('ingest.receiver')


async def run_receiver() -> None:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    except OSError:
        pass
    sock.bind((UDP_IP, UDP_PORT))
    sock.setblocking(False)

    loop = asyncio.get_running_loop()
    batch: list[dict[str, float]] = []
    logger.info('listening on %s:%s', UDP_IP, UDP_PORT)

    try:
        while True:
            try:
                data, _ = await loop.sock_recvfrom(sock, 4096)
            except BlockingIOError:
                await asyncio.sleep(0.01)
                continue
            except Exception as exc:
                logger.warning('socket recv issue: %s', exc, exc_info=False)
                await asyncio.sleep(0.1)
                continue

            row = data.decode('utf-8').split(',')
            if len(row) != len(FIELDS):
                logger.debug('dropped packet with %s fields', len(row))
                continue

            values = [float(x) for x in row]
            batch.append(dict(zip(FIELDS, values)))

            if len(batch) >= FLUSH_BATCH:
                df = pd.DataFrame(batch)
                append_csv(CSV_PATH, df)
                write_parquet(PARQUET_PATH, df)
                logger.debug('flushed %s rows', len(df))
                batch.clear()
    finally:
        if batch:
            df = pd.DataFrame(batch)
            append_csv(CSV_PATH, df)
            write_parquet(PARQUET_PATH, df)
            logger.info('flushed %s buffered rows before shutdown', len(df))
        sock.close()
        logger.info('receiver stopped')


if __name__ == '__main__':
    asyncio.run(run_receiver())
