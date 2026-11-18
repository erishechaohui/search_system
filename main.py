# from text_processing import tokenize

# text = "Renewable-energy, SOLAR energy!"
# terms = tokenize(text)

# print("original text:", text)
# print("terms:", terms)
# print("total terms:", len(terms))
# print("unique terms:", len(set(terms)))

from pathlib import Path
from text_processing import tokenize

project_dir = Path(__file__).resolve().parent
document_path = project_dir / "data" / "sample" / "doc001.txt"

text = document_path.read_text(encoding="utf-8")
terms = tokenize(text)

print("Document:", document_path.name)
print("Terms:", terms)
print("Total terms:", len(terms))
print("Unique terms:", len(set(terms)))