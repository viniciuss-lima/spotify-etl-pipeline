import json
import pandas as pd

def transform_artist():
    with open('data/bronze/raw_artists.json', 'r') as file:
        list_raw_artists = json.load(file)
    
    list_artist = []
    for artist in list_raw_artists:
        item = artist['artists']['items'][0]
        
        list_artist.append({
            'artist_id': item['id'],
            'artist_name': item['name'],
            'artist_url': item['external_urls']['spotify'],
            'image_url': item['images'][0]['url']
        })
    
    df = pd.DataFrame(list_artist)
    df.drop_duplicates(inplace=True)

    df.to_parquet('data/silver/artists.parquet', index=False)

def transform_albums():
    with open('data/bronze/raw_albums.json', 'r') as file:
        list_raw_albums = json.load(file)

    list_albums = []
    for album in list_raw_albums:
        for item in album['items']:
            list_albums.append({
                'album_id': item['id'],
                #'artist_id': item['artists'][0]['id'],
                'artist_id': item['artist_id'],
                'album_name': item['name'],
                'total_tracks': item['total_tracks'],
                'release_date': item['release_date'],
                'release_date_precision': item['release_date_precision'],
                'album_url': item['external_urls']['spotify'],
                'image_url': item['images'][0]['url']
            })

    df = pd.DataFrame(list_albums)
    df['release_date'] = pd.to_datetime(df['release_date'], format='mixed', errors='coerce')
    df['total_tracks'] = df['total_tracks'].astype(int)
    df.drop_duplicates(inplace=True)
    
    df.to_parquet('data/silver/albums.parquet', index=False)

def transform_tracks():
    with open('data/bronze/raw_tracks.json', 'r') as file:
        list_raw_tracks = json.load(file)

    list_tracks = []
    for track in list_raw_tracks:
        href_parts = track['href'].split('/')
        album_id = href_parts[-2]
        for i in range(len(track['items'])):
            item = track['items'][i]
            
            list_tracks.append({
                'track_id': item['id'],
                'album_id': album_id,
                'track_name': item['name'],
                'is_explicit': item['explicit'],
                'track_number': item['track_number'],
                'duration_ms': item['duration_ms'],
                'track_url': item['external_urls']['spotify']
            })
    
    df = pd.DataFrame(list_tracks)
    df = df.astype({'is_explicit': 'bool', 'duration_ms': 'int', 'track_number': 'int'})
    df['duration_min'] = round(df['duration_ms'] / 60000, 2)
    
    df.drop_duplicates(inplace=True)

    df.to_parquet('data/silver/tracks.parquet', index=False)

def build_dim_artist():
    df = pd.read_parquet('data/silver/artists.parquet')
    df = df[['artist_id', 'artist_name']]
 
    df.to_parquet('data/gold/dim_artist.parquet', index=False)

def build_dim_album():
    df = pd.read_parquet('data/silver/albums.parquet')
    df = df[['album_id', 'album_name', 'release_date_precision']]

    df.to_parquet('data/gold/dim_album.parquet', index=False)

def build_dim_date():
    df = pd.read_parquet('data/silver/albums.parquet')

    df = df[['release_date']]
    df.rename(columns={'release_date': 'full_date'}, inplace=True)
  
    df['date_id'] = df['full_date'].dt.strftime('%Y%m%d').astype(int)
    df['year'] = df['full_date'].dt.year
    df['month'] = df['full_date'].dt.month
    df['quarter'] = df['full_date'].dt.quarter
    df['month_name'] = df['full_date'].dt.month_name()
    df['decade'] = df['year'] - (df['year'] % 10)

    df = df[['date_id', 'full_date', 'decade', 'year', 'quarter', 'month', 'month_name']]
    
    df.drop_duplicates(inplace=True)

    df.to_parquet('data/gold/dim_date.parquet', index=False)

def build_fact_album():

    df_albums = pd.read_parquet('data/silver/albums.parquet')
    df_albums['date_id'] = df_albums['release_date'].dt.strftime('%Y%m%d').astype(int)
    df_albums = df_albums[['album_id', 'artist_id', 'date_id', 'total_tracks']]

    df_tracks = pd.read_parquet('data/silver/tracks.parquet')

    aggregated_data = df_tracks.groupby('album_id').agg(
        album_duration = ('duration_min', 'sum'),
        explicit_tracks_count = ('is_explicit', 'sum'),
        longest_track = ('duration_min', 'max'),
        shortest_track = ('duration_min', 'min'),
        track_duration_std = ('duration_min', 'std')
    )

    aggregated_data.reset_index(inplace=True)

    df_final = pd.merge(df_albums, aggregated_data, on="album_id")
    df_final['album_duration'] = round(df_final['album_duration'], 2)
    df_final['avg_track_duration'] = round(df_final['album_duration'] / df_final['total_tracks'], 2)
    df_final['explicit_percent'] = round(df_final['explicit_tracks_count'] / df_final['total_tracks'] * 100, 2)
    df_final['track_duration_std'] = round(df_final['track_duration_std'],2)

    df_final = df_final[['album_id', 'artist_id', 'date_id', 
                         'total_tracks', 'album_duration', 'avg_track_duration',
                         'explicit_tracks_count', 'explicit_percent', 'longest_track', 
                         'shortest_track', 'track_duration_std']]
    
    df_final.to_parquet('data/gold/fact_album.parquet',index=False)  

def transform():
    transform_artist()
    transform_albums()
    transform_tracks()

    build_dim_artist()
    build_dim_album()
    build_dim_date()
    build_fact_album()