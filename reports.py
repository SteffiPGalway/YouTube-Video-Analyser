# reports.py
from fpdf import FPDF
import matplotlib.pyplot as plt
from logger import logger
import tempfile
import os

# -----------------------
# Keyword Graphs
# -----------------------
def plot_keyword_trends(freq_dist, video_title: str | None = None) -> str:
    """
    Save a bar chart of top 5 keywords for a video as a temporary PNG.
    Returns the filename (always).
    """
    common_words = freq_dist.most_common(5)
    # print("Common Words:", common_words)

    if not common_words:  # nothing to plot → create placeholder image
        plt.figure(figsize=(6, 4))
        plt.text(0.5, 0.5, "No keywords available", ha="center", va="center", fontsize=14)
        plt.axis("off")
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
        plt.savefig(temp_file.name)
        plt.close()
        return temp_file.name

    # Normal case: plot top keywords
    words, counts = zip(*common_words)
    # print("Words:", words)
    # print("Counts:", counts)

    plt.figure(figsize=(6, 4))
    plt.bar(words, counts, color='skyblue')

    safe_title = video_title or "Untitled"
    plt.title(f"Top Keywords: {safe_title[:20]}")
    plt.xticks(rotation=45)
    plt.tight_layout()

    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
    plt.savefig(temp_file.name)
    plt.close()

    return temp_file.name


# -----------------------
# PDF Report Generator
# -----------------------
def generate_pdf_report(video_data_list: list) -> str:
    """
    Generate a PDF report for a list of analyzed videos.
    Returns the filename of the PDF.
    """
    logger.info(f"Generating PDF for {len(video_data_list)} videos")
    pdf_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    # print("Generating PDF report...")
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # Cover page
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, "YouTube Competitor Insight Report", ln=True, align='C')
    pdf.ln(10)

    for video_data in video_data_list:
        meta = video_data.get('metadata', {})

        # Title
        pdf.set_font("Arial", 'B', 14)
        title = meta.get('title', 'Untitled Video')
        pdf.multi_cell(0, 8, title)

        # Metadata details
        pdf.set_font("Arial", '', 12)
        uploader = meta.get('uploader', 'Unknown')
        views = meta.get('views', 'N/A')
        likes = meta.get('likes', 'N/A')
        upload_date = meta.get('upload_date', 'N/A')
        tags = ', '.join(meta.get('tags', []) or [])

        pdf.multi_cell(
            0, 6,
            f"Uploader: {uploader}\n"
            f"Views: {views}\n"
            f"Likes: {likes}\n"
            f"Upload Date: {upload_date}\n"
            f"Tags: {tags}\n"
            f"Channel URL: {meta.get('channel_url', 'N/A')}\n"
            f"Categories: {meta.get('categories', [])}\n"
            f"Chapters: {meta.get('chapters', [])}\n"
            f"Channel Follower Count: {meta.get('Channel Follower Count', 'N/A')}\n"
            f"Duration: {meta.get('Duration String', 'N/A')}"
        )
        pdf.ln(2)

        # Keywords
        pdf.cell(0, 6, "Top Keywords:", ln=True)
        for word, freq in video_data.get('keywords', []):
            pdf.cell(0, 6, f"{word}: {freq}", ln=True)
        pdf.ln(2)

        # Graph
        freq_dist = video_data.get('freq_dist', {})
        graph_file = plot_keyword_trends(freq_dist, title)
        pdf.image(graph_file, w=170)
        os.remove(graph_file)

        pdf.add_page()

    pdf.output(pdf_file.name)
    logger.info("PDF generation complete.")
    return pdf_file.name

