from text_processing import tokenize

text = "Renewable-energy, SOLAR energy!"
terms = tokenize(text)

print("original text:", text)
print("terms:", terms)
print("total terms:", len(terms))
print("unique terms:", len(set(terms)))