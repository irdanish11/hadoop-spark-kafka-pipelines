from __future__ import annotations
from typing import Iterator, List
from tqdm import tqdm
import pandas as pd
import gzip
import csv
import os


def parse(path: str) -> Iterator[List[str]]:
    for line in gzip.open(path, 'rb'):
        yield line.decode('utf-8').strip().split('\t')


def rw_relationships(path: str) -> None:
    columns = ['user_id', 'public', 'completion_percentage', 'gender', 'region',
               'last_login', 'registration', 'AGE', 'body',
               'I_am_working_in_field', 'spoken_languages', 'hobbies',
               'I_most_enjoy_good_food', 'pets', 'body_type', 'my_eyesight',
               'eye_color', 'hair_color', 'hair_type',
               'completed_level_of_education', 'favourite_color',
               'relation_to_smoking', 'relation_to_alcohol', 'sign_in_zodiac',
               'on_pokec_i_am_looking_for', 'love_is_for_me',
               'relation_to_casual_sex', 'my_partner_should_be',
               'marital_status', 'children', 'relation_to_children',
               'I_like_movies', 'I_like_watching_movie', 'I_like_music',
               'I_mostly_like_listening_to_music', 'the_idea_of_good_evening',
               'I_like_specialties_from_kitchen', 'fun',
               'I_am_going_to_concerts', 'my_active_sports',
               'my_passive_sports', 'profession', 'I_like_books', 'life_style',
               'music', 'cars', 'politics', 'relationships', 'art_culture',
               'hobbies_interests', 'science_technologies',
               'computers_internet', 'education', 'sport', 'movies',
               'travelling', 'health', 'companies_brands', 'more']

    csv_path = path.replace('.txt.gz', '.csv')
    csv_path_sub = csv_path.replace('.csv', '-sub.csv')
    if os.path.exists(csv_path):
        os.remove(csv_path)
    if os.path.exists(csv_path_sub):
        os.remove(csv_path_sub)
    csv_file = open(csv_path, "a")
    writer = csv.writer(csv_file, delimiter=',')
    writer.writerow(columns)

    csv_file_sub = open(csv_path_sub, "a")
    writer_sub = csv.writer(csv_file_sub, delimiter=',')
    writer_sub.writerow(columns[:8])

    for i, row in tqdm(enumerate(parse(path))):
        row[1] = int(row[1])
        try:
            row[3] = int(row[3])
        except ValueError as e:
            row[3] = 0
        try:
            row[7] = int(row[7])
        except ValueError as e:
            row[7] = 0
        row[1] = 'Public' if row[1] == 1 else 'Not Public'
        row[3] = 'Male' if row[3] == 1 else 'Female'
        writer.writerow(row)
        writer_sub.writerow(row[:8])
    csv_file.close()
    csv_file_sub.close()


if __name__ == '__main__':
    PROFILES_FILE = '../dataset/soc-pokec-profiles.txt.gz'
    rw_relationships(PROFILES_FILE)
    CSV_FILE_SUB = PROFILES_FILE.replace('.txt.gz', '-sub.csv')
    df = pd.read_csv(CSV_FILE_SUB)
    df2 = df.dropna().reset_index(drop=True)
    df2.region = df2.region.apply(lambda x: x.replace(",", "-"))
    df2.to_csv(CSV_FILE_SUB, index=False)
