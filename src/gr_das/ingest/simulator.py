import math
import random
import socket
import time

from ..config import SAMPLE_RATE_HZ, UDP_IP, UDP_PORT
from ..logging import get_logger

logger = get_logger('ingest.simulator')


def run_simulator() -> None:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    dt = 1.0 / SAMPLE_RATE_HZ
    base_lat, base_lon = -27.5598, 153.0800
    theta = 0.0
    logger.info('sending telemetry to %s:%s at %.2f Hz', UDP_IP, UDP_PORT, SAMPLE_RATE_HZ)

    try:
        while True:
            t = time.time()
            theta += 2 * math.pi * dt / 60.0

            speed = max(0.0, 120 + 30 * math.sin(6 * theta) + random.gauss(0, 1.5))
            rpm = 2500 + 60 * speed + random.gauss(0, 40)
            thr = max(0, min(100, 50 + 40 * math.sin(3 * theta)))
            brk = max(0, min(100, 20 + 10 * max(0, math.sin(4 * theta))))
            steer = 20 * math.sin(theta)
            lat_g = 0.8 * math.sin(theta * 2)
            lon_g = 0.6 * math.cos(theta * 2)

            dlat = (500 * math.cos(theta)) / 111_320.0
            dlon = (500 * math.sin(theta)) / (111_320.0 * math.cos(math.radians(base_lat)))
            lat = base_lat + dlat
            lon = base_lon + dlon
            alt = 20 + 2.0 * math.sin(theta * 0.5)
            tyres = [75 + 0.05 * speed + random.gauss(0, 0.8) for _ in range(4)]

            row = [
                f"{t:.3f}",
                f"{speed:.3f}",
                f"{rpm:.1f}",
                f"{thr:.1f}",
                f"{brk:.1f}",
                "2",
                f"{steer:.2f}",
                f"{lat_g:.3f}",
                f"{lon_g:.3f}",
                f"{lat:.6f}",
                f"{lon:.6f}",
                f"{alt:.2f}",
                f"{tyres[0]:.1f}",
                f"{tyres[1]:.1f}",
                f"{tyres[2]:.1f}",
                f"{tyres[3]:.1f}",
            ]
            sock.sendto(','.join(row).encode('utf-8'), (UDP_IP, UDP_PORT))
            time.sleep(dt)
    except KeyboardInterrupt:
        logger.info('simulator interrupted — shutting down')
    finally:
        sock.close()
