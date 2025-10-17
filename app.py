from flask import Flask,render_template,redirect,request,session,jsonify
import spotipy
import os
import requests
from spotipy.oauth2 import SpotifyOAuth
from datetime import datetime, timedelta
from time import time
import random

from helper import auth_reqd


app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY")

# Creates a SpotifyOAuth object  
sp = SpotifyOAuth(
                    client_id=os.environ.get('FLASK_SPOTIFY_CLIENT_ID'),
                    client_secret=os.environ.get('FLASK_SPOTIFY_CLIENT_SECRET'),
                    redirect_uri="http://127.0.0.1:5000/callback/",
                    scope="user-read-email,user-top-read"
                )

@app.route("/")
def redirect_welcome():
    return redirect("/authenticate")

@app.route("/authenticate")
def welcome():
    return render_template("index.html")


@app.route("/authenticating")
def authenticate():
                                 
    url = sp.get_authorize_url(state="hello@NY99#cs50")

    return redirect(url)



@app.route("/callback/")
def getAccTok():
    
    authCode = request.args.get('code')
    state = request.args.get('state')
    
    accTok = sp.get_access_token(code=authCode)

    accTok["issued_at"] = int(time())
    accTok["expires_at"] =  int(time()) + accTok["expires_in"]

    session["access_token"] = accTok

    return redirect("/profile")


def token_has_expired(token):

    expires_at = token["expires_at"]
    currently_at = int(time())

    if currently_at > expires_at:
        return True
    else:
        return False


@app.route("/profile")
@auth_reqd
def myProfile():

    access_token = session.get("access_token")
    
    if(token_has_expired(access_token) == True):
        refresh_token = sp.refresh_access_token(refresh_token=access_token["refresh_token"])
        session["access_token"] = refresh_token
        access_token = refresh_token


    url = "https://api.spotify.com/v1/me"

    headers = {
        "Authorization" : f"Bearer {access_token['access_token']}"
    }

    response = requests.get(url,headers=headers)

    return render_template("profile.html",prof=response.json())



""""
    x = response.json()
    url = x['images'][0]['url']
    return f'{url}'
"""

@app.route("/artists")
@auth_reqd
def topArtists():

    access_token = session.get("access_token")
    
    if(token_has_expired(access_token) == True):
        refresh_token = sp.refresh_access_token(refresh_token=access_token["refresh_token"])
        session["access_token"] = refresh_token
        access_token = refresh_token

    headers = {
        "Authorization" : f"Bearer {access_token['access_token']}",
        "Content-type" : "application/json"
    }

    url ="https://api.spotify.com/v1/me/top/artists"

    params = {"limit":3}

    artists = requests.get(url,headers=headers,params=params)

    data = artists.json()

    session["top_artists"] = data
    # return data
    # return f'{type(tracks)}'

    return render_template("artists.html",data=data,items=params["limit"])


@app.route("/recommendations")
@auth_reqd
def recc():
    access_token = session.get("access_token")
    
    if(token_has_expired(access_token) == True):
        refresh_token = sp.refresh_access_token(refresh_token=access_token["refresh_token"])
        session["access_token"] = refresh_token
        access_token = refresh_token

    headers = {
        "Authorization" : f"Bearer {access_token['access_token']}",
        "Content-type" : "application/json"
    }

    artists = session.get("top_artists")

    items = artists["limit"]
    seed_artists = []
    seed_genres = []

    params = {}

    for i in range(0,items):
        artist_id = artists["items"][i]["id"]
        seed_artists.append(artist_id)

    artistStr = ',' . join(seed_artists)

    params["seed_artists"] = artistStr
    

    url = "https://api.spotify.com/v1/recommendations"

    recs = requests.get(url,headers=headers,params=params)

    data = recs.json()

    no_of_tracks = len(data["tracks"])

    # return str(no_of_tracks)
    return render_template("recommendations.html",data=data,no_of_tracks=no_of_tracks)


    









