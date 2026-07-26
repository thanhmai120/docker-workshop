#!/usr/bin/env python
# coding: utf-8

import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm


def run():
    year = 2021
    month = 1
    pg_root = 'root'
    pg_password = 'root'
    pg_host = 'localhost'
    pg_port = 5432
    pg_database = 'ny_taxi'
    target_table = 'yellow_taxi_data'
    chunksize = 100000
    engine = create_engine(f'postgresql://{pg_root}:{pg_password}@{pg_host}:{pg_port}/{pg_database}')
    prefix = 'https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow'
    url = f'{prefix}/yellow_tripdata_{year}-{month:02d}.csv.gz'
    dtype = {
        "VendorID": "Int64",
        "passenger_count": "Int64",
        "trip_distance": "float64",
        "RatecodeID": "Int64",
        "store_and_fwd_flag": "string",
        "PULocationID": "Int64",
        "DOLocationID": "Int64",
        "payment_type": "Int64",
        "fare_amount": "float64",
        "extra": "float64",
        "mta_tax": "float64",
        "tip_amount": "float64",
        "tolls_amount": "float64",
        "improvement_surcharge": "float64",
        "total_amount": "float64",
        "congestion_surcharge": "float64"
    }
    parse_dates = [
        "tpep_pickup_datetime",
        "tpep_dropoff_datetime"
    ]

    # df = pd.read_csv(
    #     url, 
    #     nrows=100,
    #     dtype=dtype,
    #     parse_dates=parse_dates
    # )

    # print(pd.io.sql.get_schema(df,name='yellow_taxi_data', con=engine))

    # if the database  does not exist it will create it 
    # df.to_sql(name='yellow_taxi_data', con=engine)

    # we dont  know  what its current state, if it is doing something, if it is broken
    # we will split it into equal trunks, let's say our trunk of 100000 records 
    # we  will read the first 100000 records and insert  into the db , then we read the second and  so on ...
    df_iter = pd.read_csv(
        url, 
        dtype=dtype,
        parse_dates=parse_dates,
        iterator=True,
        chunksize=chunksize,
    )

    for df_chunk in tqdm(df_iter):
        df_chunk.head(0).to_sql(name=target_table, con=engine, if_exists='replace')
        df_chunk.to_sql(name=target_table, con=engine, if_exists='append')
