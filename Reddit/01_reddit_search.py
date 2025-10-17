# Script pour récupérer des informations de Reddit
# Variables : SUBREDDITS : Les subreddits ou rechercher
#             SEARCH : La chaine de caractères à rechercher sur le subreddit
#             TEST : Booléen qui limite le nombre de sorties pour tester
#             COMMENT_SORT : le système de tri des commentaires (API REDDIT)
#             NB_COMMENT : Limite sur le nombre de commentaires (0 pour désactiver)
# Evolutions possibles : mettre en place un système de stream


import praw
from datetime import datetime
import csv
import os
import time

# --------------- Variables
TEST = True

SUBREDDITS = [
    "NVDA_Stock"
]

SUBREDDITS_ASSOCIES = [
    "investing", 
    "StockMarket", 
    "WallStreetbetsELITE", 
    "economy"
]

SEARCH = "NVIDIA"
COMMENT_SORT = "top" #"top", "new", "controversial", "old", "qa"
POST_TIMEFILTER = "week" # "hour", "day", "week", "month", "year", "all"
NB_COMMENTS = 0

# ------------Connexion à l'API reddit
reddit = praw.Reddit(
    client_id="KfYgCZq5OPbPaxl4eh0h6Q",
    client_secret="1OSeJcJwgCF-N7yKB3fb2Dqv6eCSWw",
    password="Hackathon12345!",
    username="samir_hckthn_ensiie",
    user_agent="demo script",
)

def contruction_chaine_sub(tab):
    subs = ""
    cpt = 0
    for sub in tab:
        if cpt > 0:
            subs+="+"
        subs+=sub
        cpt+=1
    return subs


sub_d = contruction_chaine_sub(SUBREDDITS)
subs = contruction_chaine_sub(SUBREDDITS_ASSOCIES)

print("Data from " + subs + " on "+SEARCH)

# Tableau de résultats
data = []

if(TEST):
    print("----------------------TEST-----------------------")
    lim = 5
    NB_COMMENTS = 10
else:
    lim = 20

for submission in reddit.subreddit(subs).search(SEARCH, sort="new", limit=lim, time_filter=POST_TIMEFILTER):
    # Récupérer les nouveaux commentaires
    submission.comment_sort = COMMENT_SORT
    # Limiter le nombre de commentaires
    submission.comments.replace_more(limit=0)
    # Récupérer la liste des commentaires
    comments = submission.comments.list()
    # Tri par score
    sorted_comms = sorted(comments, key=lambda c: c.score, reverse=True)
    # Limite du nombre de commentaires
    if(NB_COMMENTS != 0):
        sorted_comms = sorted_comms[:NB_COMMENTS]

    # Mise dans un CSV
    for comment in sorted_comms:
        data.append({
            "Id": comment.id, # Id du commentaire
            "Subreddit": submission.subreddit.name, # Nom du subreddit
            "Post Date": datetime.fromtimestamp(submission.created_utc).strftime("%Y-%m/%d %H:%M:%S"), # Date du post
            "Comment Date": datetime.fromtimestamp(comment.created_utc).strftime("%Y-%m/%d %H:%M:%S"), # Date du commentaire
            "Likes": comment.score, # Nombre de likes du commentaire
            "Comment": comment.body # Commentaire
            })

#definir la periode de recherche
now = time.time()
one_week_ago = now - 7*24*60*60

for submission in reddit.subreddit(sub_d).new(limit=lim):
    if submission.created_utc >= one_week_ago:
        # Récupérer les nouveaux commentaires
        submission.comment_sort = COMMENT_SORT
        # Limiter le nombre de commentaires
        submission.comments.replace_more(limit=0)
        # Récupérer la liste des commentaires
        comments = submission.comments.list()
        # Tri par score
        sorted_comms = sorted(comments, key=lambda c: c.score, reverse=True)
        # Limite du nombre de commentaires
        if(NB_COMMENTS != 0):
            sorted_comms = sorted_comms[:NB_COMMENTS]

        # Mise dans un CSV
        for comment in sorted_comms:
            data.append({
                "Id": comment.id, # Id du commentaire
                "Subreddit": submission.subreddit.name, # Nom du subreddit
                "Post Date": datetime.fromtimestamp(submission.created_utc).strftime("%Y-%m/%d %H:%M:%S"), # Date du post
                "Comment Date": datetime.fromtimestamp(comment.created_utc).strftime("%Y-%m/%d %H:%M:%S"), # Date du commentaire
                "Likes": comment.score, # Nombre de likes du commentaire
                "Comment": comment.body # Commentaire
                })


if os.path.exists("reddit_data.csv"):
  print("Deleting existing data...")
  os.remove("reddit_data.csv")

with open('reddit_data.csv', 'w', newline='', encoding="utf-8") as csvfile:
    fieldnames = ['Id', 'Subreddit', 'Post Date', 'Comment Date', 'Likes', 'Comment']
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(data)

