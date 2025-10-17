# Script pour donner un score de satisfaction aux commentaires avec textblob
# TODO : Sanity checks (ajouter une sécurité autour du commentaire pour éviter des injection de python)

import os
import sys
import pandas as pd
from textblob import TextBlob
from tqdm import tqdm
from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
from sentence_transformers import SentenceTransformer, util
import torch

tqdm.pandas() # pour suivre l'avancement

# Lecture du fichier csv
if os.path.exists("reddit_data.csv"):
    sentiment = pd.read_csv('reddit_data.csv', encoding="utf-8")
else:
    print("[ERROR] - The data file 'reddit_data.csv' doesn't exist.")
    sys.exit(1)

# -------------------------------------------------Nettoyage des commentaires spam ou "off topic"
# SPAM
spam_model = "AventIQ-AI/bert-spam-detection"
spam_detector = pipeline("text-classification", model=spam_model)

def detect_spam(text):
    if pd.isnull(text) or text.strip() == "":
        return True
    result = spam_detector(text[:512])[0]  # tronquer à 512 tokens max pour le modèle
    label = result["label"].lower()
    # Compatibilité multi-modèles
    if label in ["spam", "label_1"]:
        return True
    return False

# Application
sentiment["Spam Detection"] = sentiment["Comment"].progress_apply(detect_spam)

# Off topic
topic_model = SentenceTransformer("all-MiniLM-L6-v2")

# Determine si le commentaire a assez de rapport avec le sujet, décidé par le threshold
def is_relevant_to_post(comment, threshold=0.4):
    post_topic = "Nvidia, NVDA, Nvidia stock, Nvidia share price, Nvidia investment"
    if not comment or pd.isnull(comment):
        return False
    emb_post = topic_model.encode(post_topic, convert_to_tensor=True)
    emb_comment = topic_model.encode(comment, convert_to_tensor=True)
    similarity = util.cos_sim(emb_post, emb_comment).item()
    return similarity >= threshold

# Application
sentiment["Relevant"] = sentiment["Comment"].progress_apply(is_relevant_to_post)

# Suppression des mauvais commentaires
sentiment = sentiment[
    (sentiment["Spam Detection"].fillna(False) == False) &
    (sentiment["Relevant"].fillna(False) == True)
].reset_index(drop=True)

# --------------------------------------------Sentiment

#Calculer le sentiment de textblob pour chaque commentaire
def calcul_textblob_polarity(comment):
    blob = TextBlob(comment)
    return blob.polarity

def calcul_textblob_subjectivity(comment):
    blob = TextBlob(comment)
    return blob.subjectivity
   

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


# Suppression des commentaires (inutile maintenant)
sentiment.drop(columns=['Comment','Comment Sentiment'],inplace=True)

# Création d'un nouveau CSV
sentiment.to_csv("sentiment_data.csv", index=False, encoding="utf-8")