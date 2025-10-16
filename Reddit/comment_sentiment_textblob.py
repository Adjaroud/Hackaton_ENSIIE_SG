# Script pour donner un score de satisfaction aux commentaires avec textblob
# TODO : Sanity checks (ajouter une sécurité autour du commentaire pour éviter ddes injection de python)

import os
import sys
import pandas as pd
from textblob import TextBlob
from tqdm import tqdm

tqdm.pandas() # pour suivre l'avancement

def sentiment(comment):
    blob = TextBlob(comment)
    return blob.sentiment

# Lecture du fichier csv
if os.path.exists("reddit_data.csv"):
    df = pd.read_csv('reddit_data.csv', encoding="utf-8")
else:
    print("[ERROR] - The data file 'reddit_data.csv' doesn't exist.")
    sys.exist(1)
    

# Calculer le sentiment pour chaque commentaire
df["Sentiment"] = df["Comment"].progress_apply(sentiment)

# Création d'un nouveau CSV
df.to_csv("sentiment_data_textblob.csv", index=False, encoding="utf-8")
