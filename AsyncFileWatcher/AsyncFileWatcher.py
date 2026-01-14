from pathlib import Path
from copy import deepcopy, copy
import os
import asyncio
import aiofiles
from aiofiles.os import stat as aiofstat

from pprint import pprint

class AsyncFileWatcher:
    path: Path
    offset: int
    last_size: int
    data: list[str]
    have_data: bool

    def __init__(self, _path: Path):
        if not isinstance(_path, Path):
            _path = Path(_path)
        if not _path.exists():
            raise FileNotFoundError(f'File {_path} not found')
        self.path = _path
        self.offset = 0
        self.last_size = 0
        self.have_data = False
        
    def get_data(self) -> list[str]:
        if self.have_data:
            data = copy(self.data)
            self.data = []
            self.have_data = False
            return data

    async def read_file(self):
        async with aiofiles.open(self.path, mode = 'rb') as file:
            await file.seek(self.offset)
            self.data = await file.readlines()
            if len(self.data):
                self.have_data = True
                self.offset = await file.tell()

    async def handler(self):
        while True:
            stat = await aiofstat(self.path)
            # stat = os.stat(self.path)
            cur_size = stat.st_size
            if cur_size != self.last_size:
                if not self.have_data:
                    if cur_size < self.last_size:
                        self.offset = 0
                    await self.read_file()
                    await asyncio.sleep(0.01)
                    self.last_size = cur_size


async def run_test():
    fw = AsyncFileWatcher(Path('C:/Users/Mihail/pylib/AsyncFileWatcher/test.csv'))
    async def test_f(fw: AsyncFileWatcher):
        while True:
            await asyncio.sleep(0.1)
            if fw.have_data:
                d = fw.get_data()
                print('DATA RECIVED')
                print(d)
    await asyncio.gather(fw.handler(), test_f(fw))
    

if __name__ == '__main__':
    asyncio.run(run_test())