import re, sys
from phone_ne import wire
from transition_ne import encode
from spoken_text import expand

def clean_input(text):
    t = ' '.join(re.sub('[।॥.,!?;:…“”"]', ' ', text).split())
    if not t or len(t) > 160 or (not re.fullmatch('[\\u0900-\\u0963 ]+', t)):
        raise ValueError('Use up to 160 characters of Nepali and spell out numbers.')
    return t

def normalize(text):
    t = clean_input(text)
    spoken = encode(t)
    if set(spoken.replace(' ', '')) - set(wire.values()) or len(spoken.split()) != len(t.split()):
        raise ValueError('A word could not be encoded.')
    return spoken

changes = {'नयाँ': 'नया', 'रुपैयाँ': 'रुपैया', 'बाँकी': 'बाकी', 'भ्याएँ': 'भ्याए', 'बिरुवामा': 'बीइरूउवामा'}

def preview(text):
    return ' '.join((changes.get(word, word) for word in text.split()))

def restore_final_vowel(word):
    return word.endswith('तिर') and word not in {'तिर', 'तिरैतिर'} or word in {'कतिखेर', 'त्यतिखेर', 'यतिखेर', 'जतिखेर', 'राखेर', 'लेखेर', 'नलेखेर', 'दुखेर', 'दिएर', 'उभिएर'}

def corrected(text):
    words = normalize(text).split()
    for i, w in enumerate(clean_input(text).split()):
        if w.endswith('पक्व') and words[i].endswith(wire['k'] + wire['w']):
            words[i] = words[i][:-2] + wire['k'] * 2 + wire['w'] + wire['ax']
        if w == 'बढ्यौँ' and words[i].startswith(wire['b'] + wire['ax'] + wire['dd'] * 2):
            words[i] = words[i][:2] + words[i][3:]
        if w == 'सोध्दै' and words[i].startswith(wire['d']):
            words[i] = wire['s'] + words[i][1:]
        if w == 'बायाँतर्फ' and words[i].endswith(wire['p'] + wire['h']):
            words[i] += wire['ax']
        if restore_final_vowel(w) and words[i].endswith(wire['r']):
            words[i] += wire['ax']
    return ' '.join(words)

if __name__ == "__main__":
    print(corrected(preview(clean_input(expand(sys.argv[1])))))
