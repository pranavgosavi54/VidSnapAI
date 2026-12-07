import os
import time
import subprocess
import imageio_ffmpeg
from text_to_audio import text_to_speech_file

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_FOLDER = os.path.join(BASE_DIR, "user_uploads")
REEL_FOLDER = os.path.join(BASE_DIR, "static", "reels")
DONE_FILE = os.path.join(BASE_DIR, "done.txt")

os.makedirs(REEL_FOLDER, exist_ok=True)


def text_to_audio(folder):
    print("TTA -", folder)

    folder_path = os.path.join(UPLOAD_FOLDER, folder)
    desc_path = os.path.join(folder_path, "desc.txt")

    if not os.path.isfile(desc_path):
        print("desc.txt not found:", desc_path)
        return False

    with open(desc_path, "r", encoding="utf-8") as f:
        text = f.read().strip()

    if not text:
        print("Description is empty:", folder)
        return False

    text_to_speech_file(text, folder)

    audio_path = os.path.join(folder_path, "audio.mp3")

    if not os.path.isfile(audio_path):
        print("Audio file not found:", audio_path)
        return False

    return True


def create_reel(folder):
    folder_path = os.path.join(UPLOAD_FOLDER, folder)

    input_txt = os.path.join(folder_path, "input.txt")
    audio_path = os.path.join(folder_path, "audio.mp3")
    output_path = os.path.join(REEL_FOLDER, folder + ".mp4")

    if not os.path.isfile(input_txt):
        print("input.txt not found:", input_txt)
        return False

    command = [
        imageio_ffmpeg.get_ffmpeg_exe(),
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", input_txt,
        "-i", audio_path,
        "-vf",
        "scale=1080:1920:force_original_aspect_ratio=decrease,"
        "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black",
        "-c:v", "libx264",
        "-c:a", "aac",
        "-shortest",
        "-r", "30",
        "-pix_fmt", "yuv420p",
        output_path
    ]

    subprocess.run(command, check=True)

    print("Reel created:", output_path)
    return True


if __name__ == "__main__":

    while True:
        print("Processing queue...")

        os.makedirs(UPLOAD_FOLDER, exist_ok=True)

        with open(DONE_FILE, "a+", encoding="utf-8") as f:
            f.seek(0)
            done_folders = [
                line.strip() for line in f if line.strip()
            ]

        for folder in os.listdir(UPLOAD_FOLDER):

            folder_path = os.path.join(UPLOAD_FOLDER, folder)

            if not os.path.isdir(folder_path):
                continue

            if folder in done_folders:
                continue

            try:
                success = text_to_audio(folder)

                if success:
                    if create_reel(folder):
                        with open(DONE_FILE, "a", encoding="utf-8") as f:
                            f.write(folder + "\n")

            except Exception as e:
                print("Error processing", folder, ":", e)

        time.sleep(4)
