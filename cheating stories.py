import streamlit as st
import requests
from datetime import datetime, timedelta

# ——— keywords ———
keywords = [
    "True Horror Stories", "Disturbing True Encounters", "Creepy Real Experiences",
    # … باقی …
    "Vanished Without Trace"
]
# —————————————————

API_KEY = "AIzaSyBkfR2tqI_7Wv-4QW4hWeWjc1Sc9Ok4DGw"
YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
YOUTUBE_VIDEO_URL  = "https://www.googleapis.com/youtube/v3/videos"
YOUTUBE_CHANNEL_URL = "https://www.googleapis.com/youtube/v3/channels"

st.title("YouTube Viral Topics Tool")
days = st.number_input("Enter Days to Search (1-30):", 1, 30, 5)

if st.button("Fetch Data"):
    try:
        start_date = (datetime.utcnow() - timedelta(days=days)).isoformat("T") + "Z"
        all_results = []

        for kw in keywords:
            st.write(f"🔍 Searching: **{kw}**")
            resp = requests.get(YOUTUBE_SEARCH_URL, params={
                "part": "snippet",
                "q": kw,
                "type": "video",
                "order": "viewCount",
                "publishedAfter": start_date,
                "maxResults": 5,
                "key": API_KEY
            })
            resp.raise_for_status()
            videos = resp.json().get("items", [])
            if not videos:
                st.warning(f"No videos for: {kw}")
                continue

            video_ids   = [v["id"]["videoId"] for v in videos]
            channel_ids = [v["snippet"]["channelId"] for v in videos]

            stats = requests.get(YOUTUBE_VIDEO_URL, params={
                "part": "statistics",
                "id": ",".join(video_ids),
                "key": API_KEY
            }).json().get("items", [])

            chans = requests.get(YOUTUBE_CHANNEL_URL, params={
                "part": "statistics",
                "id": ",".join(channel_ids),
                "key": API_KEY
            }).json().get("items", [])

            for vid, stat, ch in zip(videos, stats, chans):
                views = int(stat["statistics"].get("viewCount", 0))
                subs  = int(ch["statistics"].get("subscriberCount", 0))
                if subs < 3000:
                    all_results.append({
                        "Title": vid["snippet"]["title"],
                        "URL": f"https://youtu.be/{vid['id']['videoId']}",
                        "Views": views,
                        "Subs": subs
                    })

        if all_results:
            st.success(f"Found {len(all_results)} videos on channels < 3,000 subs!")
            for r in all_results:
                st.markdown(
                    f"**{r['Title']}**  \n"
                    f"Views: {r['Views']} • Subs: {r['Subs']}  \n"
                    f"[Watch]({r['URL']})"
                )
                st.write("---")
        else:
            st.warning("No matching videos found.")
    except Exception as e:
        st.error(f"An error occurred: {e}")
