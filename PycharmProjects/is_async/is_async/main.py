import asyncio
import time
from time import sleep

from fastapi import FastAPI
from pydantic.v1.datetime_parse import time_expr

app = FastAPI()

@app.get('/item/no')
def test_sync():
    start = time.time()
    for i in range(10):
        time.sleep(1)
    end = time.time()
    print(f'用时{start-end}')
    return start - end

@app.get('/item/yes')
async def test_async():
    start = time.time()
    tasks = [asyncio.sleep(1) for i in range(10)]
    await asyncio.gather(*tasks)
    end = time.time()
    print(f'用时{start - end}')
    return start - end

