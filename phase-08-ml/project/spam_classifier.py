"""
Phase 8 Project — Email Spam Classifier

Pipeline:
  Raw email text
    → TF-IDF features
    → Multiple classifiers compared
    → Best model saved with joblib
    → Loaded by api.py for FastAPI endpoint

Dataset: SMS Spam Collection (built-in synthetic version)
         In production you'd load the real UCI dataset.

Run: python spam_classifier.py
"""
import numpy as np
import joblib
import os
from sklearn.datasets import fetch_20newsgroups
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline
from sklearn.metrics import (accuracy_score, f1_score, precision_score,
                              recall_score, classification_report, confusion_matrix)

MODEL_PATH = "spam_model.pkl"

# ── 1. Dataset — synthetic SMS-style spam ─────────────────────
print("=" * 60)
print("1. LOADING DATASET")
print("=" * 60)

spam_examples = """
WINNER!! You've been selected for a FREE iPhone! Click here now: bit.ly/win123
Congratulations! You won $5,000! Call 0800-WIN to claim your prize TODAY!!
FREE ringtones and wallpapers! Text YES to 69969 to subscribe. £2/week
URGENT: Your account has been compromised. Verify here: fake-bank.com/verify
You have won a Nokia N73! To claim, reply WIN to 87121. Cost £1.50
Make $$$$ working from home! No experience needed. Apply now: jobs4u.biz
FREE entry in 2 a weekly comp! Text WIN to 87121 to receive entry. Cost £1
Dear winner, You've been selected! Call us free on 08085242220
Get CHEAP meds online! V1agra, C1al1s and more. No prescription needed!
Claim your FREE vacation! You've been pre-approved for our summer deal

Hi, are you free tonight? Let me know if you want to grab dinner
Hey! I'm running late, be there in 10 minutes
The meeting has been moved to 3pm tomorrow. Please confirm attendance
Thanks for the birthday wishes! Really made my day
Can you pick up some groceries on the way home? Need milk and eggs
Just wanted to check in - how are you feeling after the surgery?
Let me know when you arrive and I'll come meet you at the station
Happy to help with that project! Let's schedule a call this week
Did you see the game last night? What an incredible match!
Reminder: Your dentist appointment is tomorrow at 2pm

Your Amazon order has been dispatched and will arrive tomorrow
Your parcel is out for delivery. Track it here: track.amazon.com/ABC123
Meeting reminder: Project kickoff call at 10am with the team
Your monthly bank statement is now available online
Netflix: Your payment of $15.99 has been processed successfully
App Store receipt for your in-app purchase of $4.99
Your Uber ride is arriving in 2 minutes. Driver: John (4.9★)
Hi from support! Your ticket #12345 has been resolved
HR update: New vacation policy effective January 1st
Your gym membership renewal is due in 7 days

Act NOW! Limited time offer - save 90% on insurance TODAY only!
You qualify for compensation! Was it YOUR fault? Reply CLAIM
Stop your contract early and get an iPhone 12 for just £99!
FREE DVD players! Only 1 left - click here before they're gone
GUARANTEED credit approval! Bad credit ok! Apply at creditz-fast.com
Win a luxury spa weekend! Just fill in this quick survey
Exclusive deal: Buy 2 get 5 free! Use code SPAM2024 at checkout
Your number was selected. Call 0800CLAIM to collect £200 cash
AMAZING new weight loss secret doctors DON'T want you to know!
You've been shortlisted! Reply YES to enter the prize draw
""".strip().splitlines()

# Alternate ham/spam labels based on block structure
labels = (
    [1]*10 + [0]*10 + [0]*10 + [1]*10  # spam, ham, ham, spam
)

rng = np.random.default_rng(42)

augmented_texts = list(spam_examples)
augmented_labels = list(labels)

# Augment with variants
spam_phrases = [
    "CLICK NOW to claim your FREE prize worth £500",
    "Congratulations you are winner of our lottery draw",
    "Call FREEPHONE 0800 to claim your reward today",
    "100% FREE no obligation. Reply STOP to unsubscribe",
    "Your credit card has been charged. Verify at: secure-bank.biz",
    "Buy cheap medication online no prescription required",
    "You could earn £1000s working from home in your spare time",
    "FINAL NOTICE: You are entitled to claim £3750 in PPI compensation",
    "Exclusive members only deal just for YOU. Act before midnight!",
    "Win a brand new car! Enter online at wheel-of-fortune.biz",
]

ham_phrases = [
    "The report is ready for review. Please check your email",
    "Can we reschedule our meeting to next Tuesday?",
    "I loved the book you recommended. Just finished it",
    "The kids are having a great time at camp",
    "Your order confirmation number is #45678",
    "Just wanted to say thank you for all your help",
    "The weather looks nice this weekend - want to go hiking?",
    "Reminder: team lunch is at noon in the main conference room",
    "I will be out of office from Monday to Wednesday",
    "Please review the attached document and share your feedback",
]

augmented_texts.extend(spam_phrases * 3)
augmented_labels.extend([1] * len(spam_phrases) * 3)
augmented_texts.extend(ham_phrases * 3)
augmented_labels.extend([0] * len(ham_phrases) * 3)

texts = np.array(augmented_texts)
y     = np.array(augmented_labels)

print(f"Total samples:  {len(texts)}")
print(f"Spam (label=1): {y.sum()}")
print(f"Ham  (label=0): {(1-y).sum()}")
print(f"Spam ratio:     {y.mean()*100:.1f}%")

print(f"\nSample spam:  '{texts[0][:70]}...'")
print(f"Sample ham:   '{texts[10][:70]}'")


# ── 2. Train/test split ───────────────────────────────────────
print("\n" + "=" * 60)
print("2. TRAIN/TEST SPLIT")
print("=" * 60)

X_train, X_test, y_train, y_test = train_test_split(
    texts, y, test_size=0.2, random_state=42, stratify=y
)
print(f"Train: {len(X_train)}  Test: {len(X_test)}")


# ── 3. TF-IDF Explained ───────────────────────────────────────
print("\n" + "=" * 60)
print("3. TF-IDF FEATURE EXTRACTION")
print("=" * 60)

tfidf_explanation = """
TF-IDF: Term Frequency × Inverse Document Frequency

  TF(t, d)  = (count of term t in document d) / (total terms in d)
              How often does this word appear in THIS email?

  IDF(t)    = log(total docs / docs containing t)
              How RARE is this word across ALL emails?
              Rare = high weight (discriminating)
              Common ("the", "is") = low weight

  TF-IDF(t, d) = TF(t,d) × IDF(t)
              High when: word appears often in THIS doc AND rarely overall.

  Result: a sparse numeric vector per document.
    "FREE" → high TF-IDF in spam, low in ham (common in spam corpus)
    "meeting" → high TF-IDF in ham, low in spam

sklearn TfidfVectorizer:
  - Tokenizes text (splits on whitespace/punctuation)
  - Applies lowercase, removes stop words
  - Computes TF-IDF matrix
  - Returns sparse matrix (efficient for high-dimensional text)
"""
print(tfidf_explanation)

# Show TF-IDF for a specific email
demo_vectorizer = TfidfVectorizer(max_features=5000, stop_words="english", ngram_range=(1, 2))
demo_vectorizer.fit(X_train)

demo_email = texts[0]  # spam example
demo_vec = demo_vectorizer.transform([demo_email])
top_words_idx = np.argsort(demo_vec.toarray()[0])[-10:][::-1]
vocab = demo_vectorizer.get_feature_names_out()

print(f"Top 10 TF-IDF terms for spam email:")
for idx in top_words_idx:
    score = demo_vec.toarray()[0][idx]
    if score > 0:
        print(f"  '{vocab[idx]}': {score:.4f}")


# ── 4. Compare multiple classifiers ──────────────────────────
print("\n" + "=" * 60)
print("4. COMPARING CLASSIFIERS")
print("=" * 60)

compare_explanation = """
For text classification, some algorithms have natural advantages:
  Naive Bayes (MultinomialNB): assumes word independence, works surprisingly well
  Logistic Regression: handles high-dimensional sparse features well
  LinearSVC: fast and effective for text, no probability output
  Random Forest: usually worse on text (many sparse features)
"""
print(compare_explanation)

classifiers = [
    ("Naive Bayes",           Pipeline([
        ("tfidf", TfidfVectorizer(max_features=5000, stop_words="english", ngram_range=(1,2))),
        ("model", MultinomialNB(alpha=0.1)),
    ])),
    ("Logistic Regression",   Pipeline([
        ("tfidf", TfidfVectorizer(max_features=5000, stop_words="english", ngram_range=(1,2))),
        ("model", LogisticRegression(C=1.0, max_iter=1000, random_state=42)),
    ])),
    ("Linear SVM",            Pipeline([
        ("tfidf", TfidfVectorizer(max_features=5000, stop_words="english", ngram_range=(1,2))),
        ("model", LinearSVC(C=1.0, max_iter=2000, random_state=42)),
    ])),
]

print(f"{'Model':<25} {'Acc':>8} {'Precision':>10} {'Recall':>8} {'F1':>8}")
print("-" * 63)

results = []
for name, pipe in classifiers:
    pipe.fit(X_train, y_train)
    pred = pipe.predict(X_test)
    acc  = accuracy_score(y_test, pred)
    prec = precision_score(y_test, pred)
    rec  = recall_score(y_test, pred)
    f1   = f1_score(y_test, pred)
    results.append((name, pipe, acc, f1))
    print(f"  {name:<23} {acc:>8.4f} {prec:>10.4f} {rec:>8.4f} {f1:>8.4f}")

# Best model by F1
best_name, best_pipe, best_acc, best_f1 = max(results, key=lambda r: r[3])
print(f"\nBest model: {best_name}  (F1={best_f1:.4f})")


# ── 5. Tune best model ────────────────────────────────────────
print("\n" + "=" * 60)
print("5. HYPERPARAMETER TUNING (Logistic Regression)")
print("=" * 60)

lr_pipe = Pipeline([
    ("tfidf", TfidfVectorizer(stop_words="english", ngram_range=(1, 2))),
    ("model", LogisticRegression(max_iter=1000, random_state=42)),
])

param_grid = {
    "tfidf__max_features": [3000, 5000, 10000],
    "tfidf__min_df":       [1, 2],
    "model__C":            [0.1, 1.0, 10.0],
}

grid_search = GridSearchCV(lr_pipe, param_grid, cv=5, scoring="f1", n_jobs=-1, verbose=0)
grid_search.fit(X_train, y_train)

tuned_pred = grid_search.predict(X_test)
tuned_f1   = f1_score(y_test, tuned_pred)
tuned_acc  = accuracy_score(y_test, tuned_pred)

print(f"Best params: {grid_search.best_params_}")
print(f"Best CV F1:  {grid_search.best_score_:.4f}")
print(f"Test F1:     {tuned_f1:.4f}")
print(f"Test Acc:    {tuned_acc:.4f}")

print("\nDetailed classification report:")
print(classification_report(y_test, tuned_pred, target_names=["ham", "spam"]))

print("Confusion matrix (rows=actual, cols=predicted):")
cm = confusion_matrix(y_test, tuned_pred)
print(f"  TN={cm[0][0]:3d} FP={cm[0][1]:3d}  (ham: {cm[0][0]} correctly identified, {cm[0][1]} false alarms)")
print(f"  FN={cm[1][0]:3d} TP={cm[1][1]:3d}  (spam: {cm[1][0]} missed, {cm[1][1]} caught)")


# ── 6. Save model ─────────────────────────────────────────────
print("\n" + "=" * 60)
print("6. SAVING MODEL")
print("=" * 60)

final_model = grid_search.best_estimator_
joblib.dump(final_model, MODEL_PATH)
print(f"Model saved to: {MODEL_PATH}")

# Verify load
loaded = joblib.load(MODEL_PATH)
loaded_pred = loaded.predict(X_test)
assert np.array_equal(tuned_pred, loaded_pred), "Loaded model must predict identically"
print("Loaded model predictions match ✓")


# ── 7. Inference demo ─────────────────────────────────────────
print("\n" + "=" * 60)
print("7. INFERENCE DEMO")
print("=" * 60)

test_messages = [
    "WINNER! You've been selected for a FREE prize! Call NOW!",
    "Hey, are you free for coffee tomorrow morning?",
    "Your account will be suspended unless you verify at fake-bank.net",
    "The project deadline has been moved to next Friday",
    "Earn £500 daily working from home. No experience needed!",
]

for msg in test_messages:
    label = loaded.predict([msg])[0]
    verdict = "SPAM 🚫" if label == 1 else "HAM  ✓"
    print(f"  [{verdict}] '{msg[:60]}...' " if len(msg) > 60 else f"  [{verdict}] '{msg}'")

print(f"\nModel saved to {MODEL_PATH} — ready for api.py!")
