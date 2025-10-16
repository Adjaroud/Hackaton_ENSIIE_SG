# Script pour récupérer des informations de Reddit
# Variables : SUBREDDITS : Les subreddits ou rechercher
#             SEARCH : La chaine de caractères à rechercher sur le subreddit
# Evolutions possibles : mettre en place un système de stream


import praw

TEST = True
SUBREDDITS = [
    "investing", 
    "StockMarket", 
    "WallStreetbetsELITE", 
    "economy"
]
SEARCH = "NVIDIA"
COMMENT_SORT = "new" #"top", "new", "controversial", "old", "qa"
NB_COMMENTS = 0




reddit = praw.Reddit(
    client_id="KfYgCZq5OPbPaxl4eh0h6Q",
    client_secret="1OSeJcJwgCF-N7yKB3fb2Dqv6eCSWw",
    password="Hackathon12345!",
    username="samir_hckthn_ensiie",
    user_agent="demo script",
)

subs = ""
cpt = 0
for sub in SUBREDDITS:
    if cpt > 0:
        subs+="+"
    subs+=sub
    cpt+=1

print("Data from " + subs + " on "+SEARCH)

if(TEST):
    print("----------------------TEST-----------------------")
    lim = 1
    NB_COMMENTS = 5
else:
    lim = 20

for submission in reddit.subreddit(subs).search(SEARCH, limit=1):
    # limiter le nombre de commentaires
    submission.comments.replace_more(limit=1)
    # Récupérer les nouveaux commentaires
    submission.comment_sort = COMMENT_SORT
    # Chargement des commentaires
    comments = submission.comments.list()
    # tri
    sorted_comms = sorted(comments, key=lambda c: c.score, reverse=True)
    # Limite du nombre de commentaires
    if(NB_COMMENTS != 0):
        sorted_comms = sorted_comms[:NB_COMMENTS]


    # Mise dans un CSV

    print(f"title: {submission.title}")
    for comment in sorted_comms:
        print("> At ", comment.created_utc, ", liked by ", comment.score, " Comment : ", comment.body)
    print("-------------------")