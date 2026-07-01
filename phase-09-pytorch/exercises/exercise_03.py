"""
Exercise 03 — Hugging Face: Three NLP Tasks in One Script

Use the Hugging Face pipeline() API to complete three tasks:
  1. Sentiment analysis with confidence scores
  2. Named Entity Recognition (NER) — find people, places, orgs
  3. Extractive Question Answering

Then use a tokenizer + model directly to compute sentence embeddings
and find the most similar sentence pair.

Run: python exercise_03.py
All assertions must pass.
"""
import torch
import numpy as np

# ── Check installation ────────────────────────────────────────
print("=" * 60)
print("CHECKING INSTALLATION")
print("=" * 60)

try:
    from transformers import pipeline, AutoTokenizer, AutoModel
    print(f"transformers: ✓  (installed)")
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    print("transformers not installed!")
    print("Install with: uv add transformers")
    print("Then re-run this script.\n")
    print("Showing expected outputs and code patterns instead...")
    TRANSFORMERS_AVAILABLE = False

print(f"PyTorch: {torch.__version__}")
device = 0 if torch.cuda.is_available() else -1   # HF uses -1 for CPU
device_name = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Device:  {device_name}")


# ── Task 1: Sentiment Analysis ────────────────────────────────
print("\n" + "=" * 60)
print("TASK 1: SENTIMENT ANALYSIS")
print("=" * 60)

reviews = [
    "Absolutely love this product! Works perfectly.",
    "Terrible quality. Broke after one day. Never buying again.",
    "It's okay, nothing special but does what it says.",
    "Amazing customer service! They fixed my issue immediately.",
    "Disappointed. Didn't match the description at all.",
]

if TRANSFORMERS_AVAILABLE:
    sentiment = pipeline("sentiment-analysis", device=device)
    results = sentiment(reviews)

    print(f"\n{'Review':<52} {'Label':<12} {'Confidence':>10}")
    print("-" * 76)
    for review, result in zip(reviews, results):
        short = review[:50] + ".." if len(review) > 50 else review
        print(f"  {short:<52} {result['label']:<12} {result['score']:>10.4f}")

    # Assertions for Task 1
    assert len(results) == len(reviews), "Should return one result per review"
    assert results[0]["label"] == "POSITIVE", f"First review should be POSITIVE: {results[0]}"
    assert results[1]["label"] == "NEGATIVE", f"Second review should be NEGATIVE: {results[1]}"
    assert all(0.0 <= r["score"] <= 1.0 for r in results), "Scores must be in [0, 1]"
    print("\nTask 1 assertions passed ✓")
else:
    print("""
Expected output (with transformers installed):
  Review                                             Label        Confidence
  Absolutely love this product...                    POSITIVE         0.9998
  Terrible quality. Broke...                         NEGATIVE         0.9997
  It's okay, nothing special...                      POSITIVE         0.7123
  Amazing customer service...                        POSITIVE         0.9996
  Disappointed. Didn't match...                      NEGATIVE         0.9921
""")


# ── Task 2: Named Entity Recognition ─────────────────────────
print("\n" + "=" * 60)
print("TASK 2: NAMED ENTITY RECOGNITION (NER)")
print("=" * 60)

articles = [
    "Elon Musk founded SpaceX in Los Angeles in 2002 and later acquired Twitter.",
    "Apple CEO Tim Cook announced the new iPhone at their headquarters in Cupertino, California.",
    "The European Union and United States signed a trade agreement in Brussels.",
]

if TRANSFORMERS_AVAILABLE:
    ner = pipeline("ner", grouped_entities=True, device=device)

    for article in articles:
        print(f"\n  Text: '{article[:70]}...' " if len(article) > 70 else f"\n  Text: '{article}'")
        entities = ner(article)
        for ent in entities:
            print(f"    [{ent['entity_group']:4s}] '{ent['word']}'  ({ent['score']:.4f})")

    # Test one article for assertions
    entities_test = ner(articles[0])
    entity_groups = {e["entity_group"] for e in entities_test}
    entity_words  = {e["word"].lower() for e in entities_test}

    # Assertions for Task 2
    assert len(entities_test) > 0, "Should find at least one entity"
    assert "PER" in entity_groups or "ORG" in entity_groups, "Should find PER or ORG entities"
    any_musk = any("musk" in w or "elon" in w for w in entity_words)
    assert any_musk, f"Should find 'Elon Musk' as a person entity. Found: {entity_words}"
    print("\nTask 2 assertions passed ✓")
else:
    print("""
Expected output:
  Text: 'Elon Musk founded SpaceX in Los Angeles in 2002...'
    [PER]  'Elon Musk'   (0.9987)
    [ORG]  'SpaceX'      (0.9973)
    [LOC]  'Los Angeles' (0.9991)
    [ORG]  'Twitter'     (0.9854)
""")


# ── Task 3: Extractive Question Answering ────────────────────
print("\n" + "=" * 60)
print("TASK 3: QUESTION ANSWERING")
print("=" * 60)

qa_examples = [
    {
        "context": "Python was created by Guido van Rossum and first released in 1991. "
                   "It is designed to emphasize code readability and simplicity. "
                   "Python supports multiple programming paradigms including procedural, "
                   "object-oriented, and functional programming.",
        "question": "Who created Python?",
    },
    {
        "context": "The Transformer architecture was introduced in the 2017 paper "
                   "'Attention Is All You Need' by Vaswani et al. from Google Brain. "
                   "It uses self-attention mechanisms to process sequences in parallel, "
                   "which makes it much faster to train than RNNs on modern GPUs.",
        "question": "What year was the Transformer introduced?",
    },
]

if TRANSFORMERS_AVAILABLE:
    qa = pipeline("question-answering", device=device)

    for ex in qa_examples:
        result = qa(question=ex["question"], context=ex["context"])
        print(f"\n  Q: {ex['question']}")
        print(f"  A: '{result['answer']}'  (score={result['score']:.4f})")
        print(f"  Context: '{ex['context'][:80]}...'")

    # Assertions for Task 3
    result_1 = qa(question=qa_examples[0]["question"], context=qa_examples[0]["context"])
    result_2 = qa(question=qa_examples[1]["question"], context=qa_examples[1]["context"])

    assert "guido" in result_1["answer"].lower() or "van rossum" in result_1["answer"].lower(), \
        f"Answer to Python creator should mention 'Guido': got '{result_1['answer']}'"
    assert "2017" in result_2["answer"], \
        f"Answer to Transformer year should be '2017': got '{result_2['answer']}'"
    assert 0.0 < result_1["score"] <= 1.0, "Score must be in (0, 1]"
    print("\nTask 3 assertions passed ✓")
else:
    print("""
Expected output:
  Q: Who created Python?
  A: 'Guido van Rossum'   (score=0.9987)

  Q: What year was the Transformer introduced?
  A: '2017'               (score=0.9941)
""")


# ── Task 4: Sentence Embeddings + Cosine Similarity ──────────
print("\n" + "=" * 60)
print("TASK 4: SENTENCE EMBEDDINGS — SEMANTIC SIMILARITY")
print("=" * 60)

sentences = [
    "The cat sat on the mat.",
    "A feline was resting on a rug.",          # similar to 0
    "Python is a great programming language.", # different topic
    "Machine learning models need training data.",
    "Deep neural networks require labeled examples.",  # similar to 3
]

if TRANSFORMERS_AVAILABLE:
    tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased")
    embed_model = AutoModel.from_pretrained("distilbert-base-uncased")
    embed_model.eval()

    def get_embeddings(texts: list) -> torch.Tensor:
        encoded = tokenizer(texts, padding=True, truncation=True, return_tensors="pt")
        with torch.no_grad():
            output = embed_model(**encoded)
        # Mean pooling over token dimension
        mask = encoded["attention_mask"].unsqueeze(-1).float()
        embeddings = (output.last_hidden_state * mask).sum(1) / mask.sum(1)
        # L2 normalize
        return torch.nn.functional.normalize(embeddings, dim=-1)

    embeddings = get_embeddings(sentences)
    print(f"\nEmbedding shape: {embeddings.shape}  (5 sentences × 768 dims)")

    # Cosine similarity matrix
    sim_matrix = (embeddings @ embeddings.T).numpy()

    print("\nCosine Similarity Matrix:")
    print(f"  {'':>4}", end="")
    for i in range(len(sentences)):
        print(f"  S{i}", end="")
    print()
    for i, sent in enumerate(sentences):
        short = sent[:30].ljust(30)
        print(f"  S{i} [{short}]", end="")
        for j in range(len(sentences)):
            print(f"  {sim_matrix[i][j]:.2f}", end="")
        print()

    # Find most similar pair (excluding diagonal)
    np.fill_diagonal(sim_matrix, -1)
    i, j = np.unravel_index(sim_matrix.argmax(), sim_matrix.shape)
    print(f"\nMost similar pair: S{i} & S{j} (similarity={sim_matrix[i][j]+0:.4f})")
    print(f"  S{i}: '{sentences[i]}'")
    print(f"  S{j}: '{sentences[j]}'")

    # Assertions for Task 4
    assert embeddings.shape == (5, 768), f"Expected (5, 768), got {embeddings.shape}"
    norms = embeddings.norm(dim=-1)
    assert (norms - 1.0).abs().max() < 1e-5, "Embeddings should be L2 normalized"

    # Pairs (0,1) and (3,4) should be more similar than (0,3)
    sim_01 = (embeddings[0] @ embeddings[1]).item()
    sim_34 = (embeddings[3] @ embeddings[4]).item()
    sim_03 = (embeddings[0] @ embeddings[3]).item()
    assert sim_01 > sim_03, f"Cat/feline pair ({sim_01:.3f}) should be more similar than cat/ML ({sim_03:.3f})"
    assert sim_34 > sim_03, f"ML pair ({sim_34:.3f}) should be more similar than cat/ML ({sim_03:.3f})"
    print("\nTask 4 assertions passed ✓")
else:
    print("""
Expected output:
  Cosine Similarity Matrix:
    S0 [The cat sat on the mat.      ] 1.00  0.82  0.41  0.38  0.36
    S1 [A feline was resting on a rug] 0.82  1.00  0.39  0.36  0.34
    S2 [Python is a great programming] 0.41  0.39  1.00  0.52  0.49
    S3 [Machine learning models need ] 0.38  0.36  0.52  1.00  0.91
    S4 [Deep neural networks require ] 0.36  0.34  0.49  0.91  1.00

  Most similar pair: S3 & S4 (ML sentences)
""")

if TRANSFORMERS_AVAILABLE:
    print("\nAll 4 tasks complete! ✓")
else:
    print("\nInstall transformers to run the full exercise:")
    print("  uv add transformers")
