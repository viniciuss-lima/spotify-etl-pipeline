--DROP TABLE IF EXISTS dim_artist CASCADE;
--DROP TABLE IF EXISTS dim_album CASCADE;
--DROP TABLE IF EXISTS dim_date CASCADE;
--DROP TABLE IF EXISTS fact_album;

CREATE TABLE IF NOT EXISTS dim_artist(
    artist_id VARCHAR(50) PRIMARY KEY,
    artist_name VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS dim_album(
    album_id VARCHAR(50) PRIMARY KEY,
    album_name VARCHAR(255),
    release_date_precision VARCHAR(10)
);

CREATE TABLE IF NOT EXISTS dim_date(
    date_id INTEGER PRIMARY KEY,
    full_date DATE,
    decade SMALLINT,
    year SMALLINT,
    quarter SMALLINT,
    month SMALLINT,
    month_name VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS fact_album(
    album_id VARCHAR(50) PRIMARY KEY REFERENCES dim_album(album_id),
    artist_id VARCHAR(50) REFERENCES dim_artist(artist_id),
    date_id INTEGER REFERENCES dim_date(date_id),
    total_tracks SMALLINT,
    album_duration DECIMAL(10,2),
    avg_track_duration DECIMAL(10,2),
    explicit_tracks_count SMALLINT,
    explicit_percent DECIMAL(5,2),
    longest_track DECIMAL(10,2),
    shortest_track DECIMAL(10,2),
    track_duration_std DECIMAL(10,2)
)
