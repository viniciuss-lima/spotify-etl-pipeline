import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy import text
from dotenv import load_dotenv
import os 

def create_tables(conn):
    with open('src/create_tables.sql', 'r') as file:
        sql_file = file.read()

    conn.execute(text(sql_file))

def insert_data(conn):

    df_album = pd.read_parquet('data/gold/dim_album.parquet')
    df_album.to_sql(name='stg_dim_album', con=conn, if_exists='replace', index=False)

    conn.execute(text("""
    INSERT INTO dim_album (album_id, album_name, release_date_precision)
    SELECT album_id, album_name, release_date_precision FROM stg_dim_album
    ON CONFLICT (album_id) DO NOTHING;
    """))

    conn.execute(text("DROP TABLE IF EXISTS stg_dim_album;"))

    df_date = pd.read_parquet('data/gold/dim_date.parquet')
    df_date.to_sql(name='stg_dim_date', con=conn, if_exists='replace', index=False)

    conn.execute(text("""
    INSERT INTO dim_date (date_id, full_date, decade, year, quarter, month, month_name)
    SELECT date_id, full_date, decade, year, quarter, month, month_name FROM stg_dim_date
    ON CONFLICT (date_id) DO NOTHING;
    """))

    conn.execute(text("DROP TABLE IF EXISTS stg_dim_date;"))

    df_artist = pd.read_parquet('data/gold/dim_artist.parquet')
    df_artist.to_sql(name='stg_dim_artist', con=conn, if_exists='replace', index=False)

    conn.execute(text("""
    INSERT INTO dim_artist (artist_id, artist_name)
    SELECT artist_id, artist_name FROM stg_dim_artist
    ON CONFLICT (artist_id) DO NOTHING;
    """))

    conn.execute(text("DROP TABLE IF EXISTS stg_dim_artist;"))

    df_fact = pd.read_parquet('data/gold/fact_album.parquet')
    df_fact.to_sql(name="stg_fact_album", con=conn, if_exists='replace', index=False)

    conn.execute(text("""
    INSERT INTO fact_album (album_id, artist_id, date_id, total_tracks, album_duration, avg_track_duration, explicit_tracks_count, explicit_percent, longest_track, shortest_track, track_duration_std)
    SELECT album_id, artist_id, date_id, total_tracks, album_duration, avg_track_duration, explicit_tracks_count, explicit_percent, longest_track, shortest_track, track_duration_std FROM stg_fact_album
    ON CONFLICT (album_id) DO NOTHING
        """))

    conn.execute(text("DROP TABLE IF EXISTS stg_fact_album;"))

def load():
    # Format: dialect+connector://username:password@host:port/database
    load_dotenv()
    
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT")
    db_name = os.getenv("DB_NAME")

    engine = create_engine(f"postgresql+psycopg2://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}")

    with engine.begin() as conn:
        create_tables(conn)
        insert_data(conn)