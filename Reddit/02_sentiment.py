# Script pour donner un score de satisfaction aux commentaires avec textblob
# TODO : Sanity checks (ajouter une sécurité autour du commentaire pour éviter des injection de python)

import os
import sys
import pandas as pd
from textblob import TextBlob
from tqdm import tqdm
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch


tqdm.pandas() # pour suivre l'avancement

#Calculer le sentiment de textblob pour chaque commentaire
def calcul_textblob_polarity(comment):
    blob = TextBlob(comment)
    return blob.polarity

def calcul_textblob_subjectivity(comment):
    blob = TextBlob(comment)
    return blob.subjectivity

# Lecture du fichier csv
if os.path.exists("reddit_data.csv"):
    sentiment = pd.read_csv('reddit_data.csv', encoding="utf-8")
else:
    print("[ERROR] - The data file 'reddit_data.csv' doesn't exist.")
    sys.exist(1)
    

# Calculer le sentiment de Textblob pour chaque commentaire
sentiment["textblob_polarity"] = sentiment["Comment"].progress_apply(calcul_textblob_polarity)
sentiment["textblob_subjectivity"] = sentiment["Comment"].progress_apply(calcul_textblob_subjectivity)

#Calculer le sentiment de Finbern pour chaque commentaire

# Charger le modèle et le tokenizer FinBERT
model_name = "yiyanghkust/finbert-tone"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSequenceClassification.from_pretrained(model_name)



# Fonction pour analyser le sentiment d'un texte
def analyze_sentiment(text):
    if pd.isnull(text) or text == "":
        return {"positive": None, "negative": None, "neutral": None}
    inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
    with torch.no_grad():
        outputs = model(**inputs)
    probabilities = torch.nn.functional.softmax(outputs.logits, dim=-1)
    positive, negative, neutral = probabilities[0].tolist()
    return {"positive": positive, "negative": negative, "neutral": neutral}

# Analyser le sentiment des commentaires
sentiment['Comment Sentiment'] = sentiment['Comment'].progress_apply(analyze_sentiment)

# Extraire les valeurs de sentiment pour les commentaires
sentiment['Comment Positive'] = sentiment['Comment Sentiment'].progress_apply(lambda x: x['positive'] if x else None)


sentiment.drop(columns=['Comment','Comment Sentiment'],inplace=True)

# Création d'un nouveau CSV
sentiment.to_csv("sentiment_data.csv", index=False, encoding="utf-8")
