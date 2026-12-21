import docx

doc = docx.Document('output/CFDME-2025-041_validation_memo.docx')
lines = []
for p in doc.paragraphs:
    if p.text.strip():
        lines.append(p.text.strip())
for t in doc.tables:
    lines.append("\n--- TABLE ---")
    for r in t.rows:
        lines.append(" | ".join([c.text.strip().replace("\n", " ") for c in r.cells]))
    lines.append("-------------\n")

with open('output/CFDME-2025-041_validation_memo.txt', 'w') as f:
    f.write("\n".join(lines))

print("Created output/CFDME-2025-041_validation_memo.txt")
