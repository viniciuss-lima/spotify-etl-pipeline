import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os 

def query():
    load_dotenv()
    
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT")
    db_name = os.getenv("DB_NAME")

    engine = create_engine(f"postgresql+psycopg2://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}")

    query = """
    SELECT d.year AS release_year,
        f.avg_track_duration,
        f.explicit_percent
    FROM fact_album f
    INNER JOIN dim_date d ON f.date_id = d.date_id
    WHERE d.year >= 2005;
    """
    
    df = pd.read_sql(query, con=engine)
    df = df[df['release_year'] <= 2025]

    bins = [2004, 2007, 2010, 2013, 2016, 2019, 2022, 2025]
    labels = ['2005-2007', '2008-2010', '2011-2013', '2014-2016', '2017-2019', '2020-2022', '2023-2025']

    df['period'] = pd.cut(df['release_year'], bins=bins, labels=labels)

    df_final = df.groupby('period', as_index=False)[['avg_track_duration', 'explicit_percent']].mean()
    df_final['avg_track_duration'] = df_final['avg_track_duration'].round(2)
    df_final['explicit_percent'] = df_final['explicit_percent'].round(2)

    return df_final

def create_graph(df):
    sns.set_style('whitegrid')

    fig, ax1 = plt.subplots(figsize=(12, 6))

    color1 = 'forestgreen'
    sns.lineplot(data=df, x='period', y='avg_track_duration', ax=ax1, color=color1, marker="o", linewidth=3)
    ax1.set_ylabel('Average Duration (Minutes)', color=color1)
    ax1.set_xlabel('Launch Period')
    ax1.tick_params(axis='y', labelcolor=color1)
    ax1.set_title('Cross-Analysis: Track Duration vs. Explicit Content Trends (2005-2025)', fontsize=14, fontweight='bold')
    
    for x,y in zip(df['period'], df['avg_track_duration']):
        ax1.text(x=x, y=y+0.04, s=f"{y}m", ha="center", va='top', fontsize=8, color=color1, fontweight='bold')

    ax2 = ax1.twinx()

    color2 = 'crimson'
    sns.lineplot(data=df, x='period', y='explicit_percent', ax=ax2, color=color2, marker='s', linewidth=3)
    ax2.set_ylabel('Average Explicit Content', color=color2)
    ax2.tick_params(axis='y', labelcolor=color2)

    for x,y in zip(df['period'], df['explicit_percent']):
        ax2.text(x=x, y=y-1.3, s=f"{y}%",ha='center', va='top', fontsize=8, color=color2, fontweight='bold')
    ax1.grid(False)

    plt.savefig('images/track_duration_vs_explicit_trends.png')
    plt.show()

def analysis():
    df = query()
    create_graph(df)