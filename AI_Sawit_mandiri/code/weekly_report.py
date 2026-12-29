"""Automation 2: buat laporan produksi otomatis (.docx) lengkap grafik + ringkasan AI.
Jalankan: python weekly_report.py  (dijadwalkan dengan cron / Task Scheduler)"""
import sys
from datetime import date
from pathlib import Path

_CODE_DIR = str(Path(__file__).resolve().parent)
if _CODE_DIR not in sys.path:
    sys.path.insert(0, _CODE_DIR)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from docx import Document
from docx.shared import Inches
from config import DATA_DIR, REPORT_DIR
import ollama_client


def ai_summary(table: str) -> str:
    if not ollama_client.is_alive():
        return "(Ringkasan AI tidak tersedia karena Ollama tidak berjalan.)"
    prompt = (
        "Data produktivitas per blok kebun sawit:\n"
        + table
        + "\n\nTulis ringkasan eksekutif 1 paragraf dan 3 rekomendasi tindakan, bahasa Indonesia."
    )
    return ollama_client.chat([{"role": "user", "content": prompt}])


def main():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATA_DIR / "produksi_kebun.csv")
    last = sorted(df.bulan.unique())[-1]
    cur = df[df.bulan == last]
    per_blok = cur[["blok", "umur_th", "tbs_ton", "ton_per_ha", "ganoderma_pct"]]

    # grafik tren produksi
    trend = df.groupby("bulan").tbs_ton.sum()
    fig, ax = plt.subplots(figsize=(7, 3))
    trend.plot(ax=ax, marker="o", color="#2e7d32")
    ax.set_ylabel("TBS (ton)")
    ax.set_title("Tren produksi bulanan")
    ax.grid(alpha=0.3)
    plt.xticks(rotation=60, fontsize=7)
    plt.tight_layout()
    png = REPORT_DIR / "tren.png"
    fig.savefig(png, dpi=150)
    plt.close(fig)

    doc = Document()
    doc.add_heading(f"Laporan Produksi Kebun Sawit - {last}", 0)
    doc.add_paragraph(f"Dibuat otomatis oleh AI Sawit Mandiri pada {date.today():%d-%m-%Y}.")
    doc.add_heading("Ringkasan AI", 1)
    doc.add_paragraph(ai_summary(per_blok.to_string(index=False)))
    doc.add_heading("Tren Produksi", 1)
    doc.add_picture(str(png), width=Inches(6))
    doc.add_heading(f"Data Per Blok ({last})", 1)
    t = doc.add_table(rows=1, cols=len(per_blok.columns))
    t.style = "Light Grid Accent 1"
    for i, c in enumerate(per_blok.columns):
        t.rows[0].cells[i].text = c
    for _, r in per_blok.iterrows():
        cells = t.add_row().cells
        for i, v in enumerate(r):
            cells[i].text = str(v)
    out = REPORT_DIR / f"laporan_{last}.docx"
    doc.save(out)
    print("[report] tersimpan:", out)
    return out


if __name__ == "__main__":
    main()
