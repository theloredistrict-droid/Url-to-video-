import streamlit as st
import requests
from bs4 import BeautifulSoup
from gtts import gTTS
from PIL import Image, ImageDraw
from moviepy.video.VideoClip import ImageClip
from moviepy.audio.AudioClip import AudioFileClip
import tempfile
import os

st.set_page_config(page_title="URL to Video AI", page_icon="🎥")
st.title("🎥 Instant URL-to-Video Generator")
st.write("Convert any web page into a short audio-visual video.")

url = st.text_input("Enter Web URL:", placeholder="https://example.com/article")

if st.button("Generate Video 🚀"):
    if not url:
        st.error("Please enter a URL first!")
    else:
        try:
            with st.spinner("1/4 Scraping webpage content..."):
                res = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
                soup = BeautifulSoup(res.text, "html.parser")
                paragraphs = [p.get_text() for p in soup.find_all("p")]
                full_text = " ".join(paragraphs)[:1500]

                if not full_text.strip():
                    st.error("Could not extract text from this URL. Try another page.")
                    st.stop()

            with st.spinner("2/4 AI processing script..."):
                sentences = [s.strip() for s in full_text.split(".") if len(s.strip()) > 20]
                script = ". ".join(sentences[:3]) + "." if sentences else full_text[:200]
                
                st.subheader("Generated Script:")
                st.info(script)

            with st.spinner("3/4 Generating AI Voiceover..."):
                tts = gTTS(text=script, lang="en", slow=False)
                temp_dir = tempfile.mkdtemp()
                audio_path = os.path.join(temp_dir, "voiceover.mp3")
                tts.save(audio_path)

            with st.spinner("4/4 Rendering MP4 Video..."):
                audio_clip = AudioFileClip(audio_path)
                duration = audio_clip.duration
                
                img = Image.new("RGB", (1280, 720), color=(18, 18, 24))
                draw = ImageDraw.Draw(img)
                
                draw.text((60, 60), "SUMMARY VIDEO", fill=(255, 215, 0))
                
                words = script.split(" ")
                lines, current_line = [], ""
                for word in words:
                    if len(current_line + word) < 40:
                        current_line += word + " "
                    else:
                        lines.append(current_line)
                        current_line = word + " "
                lines.append(current_line)

                y_text = 180
                for line in lines[:8]:
                    draw.text((60, y_text), line, fill=(255, 255, 255))
                    y_text += 50

                image_path = os.path.join(temp_dir, "slide.png")
                img.save(image_path)

                video_clip = ImageClip(image_path).set_duration(duration)
                video_clip = video_clip.set_audio(audio_clip)

                output_video_path = os.path.join(temp_dir, "final_video.mp4")
                video_clip.write_videofile(output_video_path, fps=24, codec="libx264", audio_codec="aac")

            st.success("🎉 Video successfully generated!")
            st.video(output_video_path)

            with open(output_video_path, "rb") as file:
                st.download_button("Download Video MP4", data=file, file_name="url_summary.mp4", mime="video/mp4")

        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
