from __future__ import annotations
from typing import Iterator, List
import pandas as pd
from tqdm import tqdm
import gzip
import time


def parse(path: str) -> Iterator[List[str]]:
    for line in gzip.open(path, 'rb'):
        yield line.decode('utf-8').strip().split('\t')


def rw_relationships(path: str, csv_path: str, sleep: float | int) -> None:
    records = []
    for i, row in tqdm(enumerate(parse(path))):
        records.append({'relationship_id': i+1, 'v1': int(row[0]), 'v2': int(row[1])})
        if i % 100 == 0 and i != 0:
            df = pd.DataFrame(records)
            df.to_csv(f'{csv_path}/{i}.csv', index=False)
            time.sleep(sleep)
            records = []


if __name__ == '__main__':
    RELATIONSHIPS_FILE = '../dataset/soc-pokec-relationships.txt.gz'
    CSV_PATH = 'data/unprocessed'
    rw_relationships(RELATIONSHIPS_FILE, CSV_PATH, sleep=0.97)

