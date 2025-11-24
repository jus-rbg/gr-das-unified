import _bootstrap  # noqa: F401

import asyncio

from gr_das.ingest.receiver import run_receiver

if __name__ == '__main__':
    asyncio.run(run_receiver())
