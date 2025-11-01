# analyzer.py
from yt_dlp import YoutubeDL
from youtube_transcript_api import YouTubeTranscriptApi
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from logger import logger

# Ensure NLTK resources are available
nltk.download('punkt')
nltk.download("punkt_tab")
nltk.download('stopwords')
nltk.download("averaged_perceptron_tagger")

# -----------------------
# Video Metadata
# -----------------------
def get_video_metadata(url: str) -> dict:
    """
    Extract metadata (title, views, likes, tags, etc.) for a given YouTube video.
    """
    logger.info(f"Extracting metadata for {url}")
    ydl_opts = {
        "format": "best[ext=mp4]",
        "noplaylist": True,
        "quiet": True,
    }

    try:
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
    except Exception as e:
        logger.error(f"Failed to extract metadata for {url}: {e}", exc_info=True)
        try:
            with YoutubeDL({"listformats": True}) as ydl:
                ydl.extract_info(url, download=False)
        except Exception:
            pass
        return {"error": f"Failed to extract info: {str(e)}"}

    return {
        'title': info.get('title'),
        'uploader': info.get('uploader'),
        'views': info.get('view_count'),
        'likes': info.get('like_count'),
        'upload_date': info.get('upload_date'),
        'tags': info.get('tags'),
        'channel_url': info.get('channel_url'),
        'categories': info.get('categories'),
        'chapters': info.get('chapters'),
        'Channel Follower Count': info.get('channel_follower_count'),
        'Duration String': info.get('duration_string'),
    }


# -----------------------
# Transcript Extraction
# -----------------------
def get_transcript(video_url: str) -> str:
    """
    Fetch video transcript text if available, otherwise return empty string.
    """
    logger.info(f"Fetching transcript for {video_url}")
    video_id = video_url.split('v=')[-1]
    # print("Video ID:", video_id)  # Debug print
    try:
        ytt_api = YouTubeTranscriptApi()
        fetched_transcript = ytt_api.fetch(video_id)
        # print("Fetched Transcript:", fetched_transcript)  # Debug print
        # Combine all snippet texts into a single string
        full_transcript = " ".join(snippet.text for snippet in fetched_transcript)
        # print("Full Transcript:", full_transcript)  # Debug print
        # transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        # print("Transcript list:", transcript_list)  # Debug print
        # return " ".join([t['text'] for t in transcript_list])
    except Exception as e:
        full_transcript = ""
        logger.warning(f"No transcript for {video_url}: {e}")
        # print("No transcript available.")  # Debug print
    return full_transcript

# -----------------------
# Keyword Analysis
# -----------------------
def analyze_keywords(text: str, top_n: int = 10):
    """
    Perform keyword analysis using NLTK frequency distribution.
    Returns top_n keywords and full frequency distribution.
    """
    stop_words = set(stopwords.words('english'))
    # print("Stop words:", stop_words)  # Debug print
    # print("Original text:", text)  # Debug print
     # Tokenize transcript into words
    words = word_tokenize(text.lower())
    # print("Tokenized words:", words)  # Debug print
    words = [w for w in words if w.isalpha() and w not in stop_words]
    # print("Filtered words:", words)  # Debug print

    freq_dist = nltk.FreqDist(words)
    # print("Frequency distribution:", freq_dist.most_common(20))  # Debug print
    most_common = freq_dist.most_common(top_n)
    # print("Most common keywords:", most_common)  # Debug print
    return most_common, freq_dist

# -----------------------
# Multi-Video Processor
# -----------------------
def process_videos(video_urls: list, top_keywords: int = 10):
    """
    Process multiple videos: metadata, transcript, keyword analysis.
    """
    video_data_list = []
    for url in video_urls:
        metadata = get_video_metadata(url)
        # print("Metadata for URL", url, ":", metadata)  # Debug print
        transcript = get_transcript(url)
        # print("Transcript for URL", url, ":", transcript)  # Debug print
        keywords, freq_dist = analyze_keywords(transcript, top_n=top_keywords)
        # print("Keywords for URL", url, ":", keywords)  # Debug print

         # Fallback: use title keywords if transcript is missing
        if not keywords and metadata.get("title"):
            keywords, freq_dist = analyze_keywords(metadata["title"], top_n=top_keywords)

        video_data_list.append({
            'metadata': metadata,
            'keywords': keywords,
            'freq_dist': freq_dist
        })
    return video_data_list

# url = "https://youtu.be/gZ4zAk9uAhk?si=AjSSL3mmqiXLR8Mg"
# # metadata = get_video_metadata(url)
# # print(metadata)

# ydl_opts = {
#         "format": "best[ext=mp4]",
#         "noplaylist": True,
#         "quiet": True,
#     }

# with YoutubeDL(ydl_opts) as ydl:
#       info_dict = ydl.extract_info(url, download=False)
#       video_url = info_dict.get("url", None)
#       video_id = info_dict.get("id", None)
#       video_title = info_dict.get('title', None)

# print(info_dict, video_url, video_id, video_title)