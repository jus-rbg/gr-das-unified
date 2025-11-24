import _bootstrap  # noqa: F401

import uvicorn

from gr_das.api import app

if __name__ == '__main__':
    uvicorn.run(app, host='127.0.0.1', port=8080)
