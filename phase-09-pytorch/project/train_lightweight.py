"""
Phase 9 Project — Train Lightweight Sentiment Model

Trains a TF-IDF + Logistic Regression sentiment classifier.
Saves the pipeline to sentiment_lr_model.pkl for the API.

Dataset: IMDb-style movie reviews (synthetic for portability).
         Replace with the real dataset for better performance.

Run first: python train_lightweight.py
Then:      python sentiment_api.py  (or uvicorn sentiment_api:app --reload)
"""
import joblib
import numpy as np
from sklearn.datasets import fetch_20newsgroups
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, accuracy_score, f1_score

MODEL_PATH = "sentiment_lr_model.pkl"

# ── Synthetic sentiment dataset ───────────────────────────────
positive_reviews = [
    "This movie was absolutely fantastic! The acting was superb and the plot kept me on the edge of my seat.",
    "One of the best films I've seen in years. Highly recommend to everyone.",
    "Brilliant performances from the entire cast. A masterpiece of storytelling.",
    "I loved every minute of this film. The cinematography was breathtaking.",
    "A wonderful, heartwarming story that will stay with you long after the credits roll.",
    "The director has created something truly special here. Must watch!",
    "Outstanding film with incredible depth. The character development was exceptional.",
    "A triumph of filmmaking. Emotional, powerful, and beautifully crafted.",
    "I was completely captivated from start to finish. Truly amazing work.",
    "The best film of the year without a doubt. An instant classic.",
    "Perfectly paced with stunning visuals. I was blown away.",
    "An extraordinary achievement in cinema. The performances were unforgettable.",
    "I laughed, I cried, I was thoroughly entertained throughout.",
    "A feel-good movie that delivers exactly what you need.",
    "Superb dialogue and exceptional direction make this a must-see.",
    "The plot twists kept me guessing until the very end. Loved it!",
    "Beautiful, moving, and inspiring. This film has it all.",
    "A rare gem that exceeded all my expectations.",
    "Flawlessly executed with a compelling narrative.",
    "I can't recommend this enough. An absolute joy to watch.",
    "The special effects were mind-blowing and the story was engaging.",
    "A perfect blend of drama and excitement. Thoroughly enjoyable.",
    "Innovative, fresh, and completely entertaining from first to last scene.",
    "The chemistry between the leads was electric. Wonderful film!",
    "I've watched it three times and it gets better every time.",
] * 4  # Augment to get enough samples

negative_reviews = [
    "This was a complete waste of my time. Terrible acting and a predictable plot.",
    "I fell asleep halfway through. Boring and pointless.",
    "One of the worst films I've ever had the misfortune to watch.",
    "The script was atrocious and the direction was amateurish at best.",
    "Save yourself two hours and avoid this disaster at all costs.",
    "Poorly written, poorly acted, and poorly directed. A triple failure.",
    "I want my money back. This film was an utter disappointment.",
    "The plot made no sense and the characters were completely unlikeable.",
    "Tedious, boring, and completely forgettable. A real snooze-fest.",
    "The worst film of the decade. I'm genuinely angry I watched this.",
    "Painfully slow with no payoff. A monumental waste of everyone's time.",
    "The special effects looked cheap and the story was incoherent.",
    "I couldn't connect with any of the characters. Just awful.",
    "An embarrassment to cinema. Avoid at all costs.",
    "This film had one good scene. Everything else was dreadful.",
    "The dialogue was cringe-worthy and the plot holes were enormous.",
    "I've seen student films with more production value than this.",
    "Completely derivative and unoriginal. Nothing new to offer.",
    "The ending was infuriating and felt like the writers gave up.",
    "A messy, confused film that doesn't know what it wants to be.",
    "Flat characters, predictable story, awful pacing. Avoid.",
    "The film drags on forever with no clear direction or purpose.",
    "Genuinely painful to sit through. I regret watching it.",
    "The worst script I've ever had the displeasure of experiencing.",
    "Not even accidentally funny. Just bad in every way.",
] * 4

texts  = positive_reviews + negative_reviews
labels = [1] * len(positive_reviews) + [0] * len(negative_reviews)

texts  = np.array(texts)
labels = np.array(labels)

print(f"Dataset: {len(texts)} reviews")
print(f"Positive: {labels.sum()}  Negative: {(1-labels).sum()}")

# ── Train/test split ──────────────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    texts, labels, test_size=0.2, random_state=42, stratify=labels
)

# ── Pipeline ──────────────────────────────────────────────────
pipe = Pipeline([
    ("tfidf", TfidfVectorizer(
        max_features=10000,
        stop_words="english",
        ngram_range=(1, 2),
        min_df=1,
    )),
    ("model", LogisticRegression(C=5.0, max_iter=1000, random_state=42)),
])

# Cross-validate
print("\nCross-validating (5-fold)...")
cv_scores = cross_val_score(pipe, X_train, y_train, cv=5, scoring="f1")
print(f"CV F1: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

# Train on full training set
pipe.fit(X_train, y_train)
y_pred = pipe.predict(X_test)

print(f"\nTest Results:")
print(f"  Accuracy: {accuracy_score(y_test, y_pred):.4f}")
print(f"  F1:       {f1_score(y_test, y_pred):.4f}")
print(classification_report(y_test, y_pred, target_names=["negative", "positive"]))

# Demo predictions
test_texts = [
    "Absolutely brilliant film. A modern masterpiece.",
    "Complete garbage. Worst movie ever made.",
    "It was okay, not great but watchable.",
]
preds  = pipe.predict(test_texts)
probas = pipe.predict_proba(test_texts)
print("Demo predictions:")
for text, pred, proba in zip(test_texts, preds, probas):
    label = "POSITIVE" if pred == 1 else "NEGATIVE"
    conf  = max(proba)
    print(f"  [{label} {conf:.2%}] '{text}'")

# Save
joblib.dump(pipe, MODEL_PATH)
print(f"\nModel saved to {MODEL_PATH}")
print("Now run: python sentiment_api.py")
