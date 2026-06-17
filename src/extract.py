from src import spotify_auth as auth
from requests import get
from time import sleep
import json

def get_artists(headers):
    # Customize this list with the artists you want to fetch
    artists= ["Three Days Grace",
              "Linkin Park",
              "Limp Bizkit",
              "Papa Roach",
              "Evanescence"
    ]
    
    api_response = []
    for name in artists:
        response = get(f"https://api.spotify.com/v1/search?q={name}&type=artist&limit=1", headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            api_response.append(data)
        else:
            print(f'Error {response.status_code}')
            if response.status_code == 429:
                wait_time = int(response.headers.get("Retry-After"))
                print(f"Waiting {wait_time} seconds...")
                sleep(wait_time)
                continue  
            sleep(2)

    with open('data/bronze/raw_artists.json', 'w', encoding="utf-8") as file:
        api_responses_as_json = json.dumps(api_response, indent=4)
        file.write(api_responses_as_json)
        

def get_artists_albums(headers):

    with open('data/bronze/raw_artists.json', 'r') as file:
        list_raw_artists = json.load(file)
    
    ids = []
    for raw_artist in list_raw_artists:
        ids.append(raw_artist["artists"]["items"][0]['id'])
    
    api_responses = []
    for id in ids:
        next_url = f"https://api.spotify.com/v1/artists/{id}/albums?offset=0&limit=10&include_groups=album"
        while next_url:
            response = get(next_url, headers=headers)
      
            if response.status_code == 200:
                data = response.json()
                for item in data['items']: 
                    item['artist_id'] = id
                api_responses.append(data)
                next_url = data["next"]
                
            else:
                print(f'Error {response.status_code}')
                if response.status_code == 429:
                    wait_time = int(response.headers.get("Retry-After"))
                    print(f"Waiting {wait_time} seconds...")
                    sleep(wait_time)
                    continue  
            sleep(3)

    with open('data/bronze/raw_albums.json', 'w', encoding='utf-8') as file:
        api_responses_as_json = json.dumps(api_responses, indent=4)
        file.write(api_responses_as_json)


def get_album_tracks(headers):

    with open('data/bronze/raw_albums.json', 'r') as file:
        list_raw_albums = json.load(file)
        
    ids = []
    for albums in list_raw_albums:
        for album in albums['items']:
            ids.append(album['id'])

    api_responses = []
    for id in ids:
        next_url = f"https://api.spotify.com/v1/albums/{id}/tracks?limit=50"
        while next_url:
            response = get(next_url, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                api_responses.append(data)
                next_url = data["next"]
            else:
                print(f'Erro {response.status_code}')
                if response.status_code == 429:
                    wait_time = int(response.headers.get("Retry-After"))
                    print(f"Waiting {wait_time} seconds...")
                    sleep(wait_time)
                    continue      
            sleep(4)

    with open('data/bronze/raw_tracks.json', 'w', encoding='utf-8') as file:
        api_responses_as_json = json.dumps(api_responses, indent=4)
        file.write(api_responses_as_json)


def extract():

    headers = auth.get_auth_header(auth.get_token())

    get_artists(headers)
    sleep(10)
    get_artists_albums(headers)
    sleep(10)
    get_album_tracks(headers)