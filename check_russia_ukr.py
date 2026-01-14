import os
import re
from collections import Counter
from nltk.tokenize import sent_tokenize, word_tokenize
import nltk
nltk.download('punkt')

# Set your root transcripts directory path
root_dir = r"C:\Users\Jared_Edgerton\Dropbox\podcast_analysis\transcripts"

# Case-insensitive target words
target_words = ['russia', 'ukraine']
co_occurrence = {word: Counter() for word in target_words}

# Function to normalize and tokenize words
def clean_tokenize(sentence):
    return [w.lower() for w in word_tokenize(sentence) if w.isalpha()]


for subdir, _, files in os.walk(root_dir):
    for filename in files:
        if filename.endswith(".txt"):
            filepath = os.path.join(subdir, filename)
            print(f"\n📄 Reading: {filepath}")
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    text = f.read()
                    sentences = sent_tokenize(text)
                    print(f"   ➤ Found {len(sentences)} sentences.")

                    for sent in sentences:
                        sent_lower = sent.lower()
                        for target in target_words:
                            if target in sent_lower:
                                print(f"   ✅ Matched '{target}': {sent[:120]}...")
                                tokens = clean_tokenize(sent)
                                co_words = [w for w in tokens if w != target]
                                co_occurrence[target].update(co_words)
            except Exception as e:
                print(f"   ❌ Error reading file: {e}")

# Print top results
for word in target_words:
    print(f"\nTop co-occurring words with '{word.capitalize()}':")
    if co_occurrence[word]:
        for w, count in co_occurrence[word].most_common(15):
            print(f"{w}: {count}")
    else:
        print("  (No matches found)")
