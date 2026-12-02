"""Stage 2, step 1: adjective-noun phrases from Simple English Wikipedia.

Follows Lo, Sadrzadeh and Mansfield (2025), Section 6.1, as closely as its text allows:
  sentence-split and word-tokenize with NLTK, tag with NLTK's default tagger (averaged perceptron,
  Penn Treebank tags), keep neighbouring tokens tagged JJ then NN as an adjective-noun phrase.
  Noise filter: drop one-letter words and anything that is not purely alphabetic (numbers etc.).
  Nouns must be a single token in the bert-base-uncased vocabulary (the paper drops nouns "not in the
  BERT vocabulary"); adjectives are not filtered that way, because they appear in the sentence as text.
  Everything is lower-cased, because the model is uncased.

Documented substitute: the paper used a March 2022 snapshot (205,328 articles). That snapshot is not
published in a form this script can fetch, so it uses the 1 Nov 2023 Simple English Wikipedia dump
from Hugging Face (wikimedia/wikipedia, config 20231101.simple), sha256 31bded16...e6f0.

Run:  python3 01_phrases.py <simplewiki parquet> <out_dir>
Writes out_dir/phrases.tsv.gz  (adjective, noun, count) and prints the counts to compare with the paper:
219,633 phrases, 9,521 nouns, 21,152 adjectives.
"""
import collections
import gzip
import multiprocessing as mp
import sys

import nltk
import pyarrow.parquet as pq
from transformers import BertTokenizer


def tag_article(text):
    out = collections.Counter()
    sents = [nltk.word_tokenize(s) for s in nltk.sent_tokenize(text)]
    for tagged in nltk.pos_tag_sents(sents):
        for (w1, t1), (w2, t2) in zip(tagged, tagged[1:]):
            if t1 == "JJ" and t2 == "NN":
                a, n = w1.lower(), w2.lower()
                if a.isalpha() and n.isalpha() and len(a) > 1 and len(n) > 1:
                    out[(a, n)] += 1
    return out


if __name__ == "__main__":
    src, out_dir = sys.argv[1], sys.argv[2]
    texts = pq.read_table(src, columns=["text"]).column("text").to_pylist()
    print(f"articles: {len(texts):,}", flush=True)
    total = collections.Counter()
    with mp.Pool(4) as pool:
        for i, c in enumerate(pool.imap_unordered(tag_article, texts, chunksize=200)):
            total.update(c)
            if i % 20000 == 0:
                print(f"  {i:,} articles tagged", flush=True)
    vocab = BertTokenizer.from_pretrained("bert-base-uncased").vocab
    kept = {k: v for k, v in total.items() if k[1] in vocab}
    with gzip.open(f"{out_dir}/phrases.tsv.gz", "wt") as f:
        for (a, n), c in sorted(kept.items(), key=lambda kv: (-kv[1], kv[0])):
            f.write(f"{a}\t{n}\t{c}\n")
    nouns = {n for _, n in kept}; adjs = {a for a, _ in kept}
    print(f"distinct phrases (before BERT-vocab noun filter): {len(total):,}")
    print(f"distinct phrases: {len(kept):,} (paper 219,633)")
    print(f"nouns: {len(nouns):,} (paper 9,521)   adjectives: {len(adjs):,} (paper 21,152)")
