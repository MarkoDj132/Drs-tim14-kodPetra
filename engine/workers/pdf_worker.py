# Vlasnik: Član 1
# Generisanje PDF izveštaja u zasebnom procesu (poziva se iz routes/admin.py preko multiprocessing.Process).
# Ne koristi Flask: sam otvara vezu ka bazi preko prosleđenog URI-ja.
import unicodedata
from datetime import datetime

from fpdf import FPDF
from sqlalchemy import create_engine, text



def ascii_text(s):
    """Ugrađeni PDF font nema č, ć, š, đ, ž, pa se prevode u c, c, s, dj, z."""
    s = str(s).replace("đ", "dj").replace("Đ", "Dj")
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")


def build_report(db_uri, path):
    engine = create_engine(db_uri)
    with engine.connect() as conn:
        top_authors = conn.execute(text(
            "SELECT u.first_name, u.last_name, AVG(r.value) AS avg_rating, COUNT(r.value) AS n "
            "FROM users u JOIN trails t ON t.author_id = u.id JOIN ratings r ON r.trail_id = t.id "
            "GROUP BY u.id, u.first_name, u.last_name ORDER BY avg_rating DESC, n DESC LIMIT 5")).fetchall()
        massif = conn.execute(text(
            "SELECT t.massif, COUNT(c.id) AS n FROM completions c JOIN trails t ON t.id = c.trail_id "
            "GROUP BY t.massif ORDER BY n DESC LIMIT 1")).fetchone()
        total = conn.execute(text("SELECT COUNT(*) FROM completions")).scalar()
    engine.dispose()

    pdf = FPDF()
    pdf.add_page()

    def line(txt, size=11, bold=False):
        pdf.set_font("Helvetica", "B" if bold else "", size)
        pdf.cell(0, 8, ascii_text(txt), new_x="LMARGIN", new_y="NEXT")

    line("Izveštaj platforme za planinarske staze", 16, True)
    line("Generisano: " + datetime.now().strftime("%d.%m.%Y. %H:%M"), 9)
    pdf.ln(4)
    line("Top 5 autora po prosečnoj oceni", 13, True)
    if top_authors:
        for i, a in enumerate(top_authors, 1):
            line("%d. %s %s - %.2f (broj ocena: %d)" % (i, a[0], a[1], a[2], a[3]))
    else:
        line("Nema ocenjenih staza.")
    pdf.ln(4)
    line("Najposećeniji planinski masiv", 13, True)
    line("%s (zabeleženih prelazaka: %d)" % (massif[0], massif[1]) if massif else "Nema zabeleženih prelazaka.")
    pdf.ln(4)
    line("Ukupan broj zabeleženih prelazaka", 13, True)
    line(str(total))
    pdf.output(path)
