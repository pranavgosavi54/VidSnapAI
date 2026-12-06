import os
from elevenlabs import VoiceSettings
from elevenlabs.client import ElevenLabs
from config import ELEVENLABS_API_KEY


client = ElevenLabs(
    api_key=ELEVENLABS_API_KEY,
)


def text_to_speech_file(text: str, folder: str) -> str:
    # Calling the text_to_speech conversion API with detailed parameters
    response = client.text_to_speech.convert(
        voice_id="pNInz6obpgDQGcFmaJgB",  # Adam pre-made voice
        output_format="mp3_22050_32",
        text=text,
        model_id="eleven_turbo_v2_5",  # use the turbo model for low latency
        # Optional voice settings that allow you to customize the output
        voice_settings=VoiceSettings(
            stability=0.0,
            similarity_boost=1.0,
            style=0.0,
            use_speaker_boost=True,
            speed=1.0,
        ),
    )

    # uncomment the line below to play the audio back
    # play(response)

    # Folder where this script lives (the "template" folder)
    base_dir = os.path.dirname(os.path.abspath(__file__))

    # Build the output folder path and create it if it doesn't exist
    folder_path = os.path.join(base_dir, "user_uploads", folder)
    os.makedirs(folder_path, exist_ok=True)

    save_file_path = os.path.join(folder_path, "audio.mp3")

    # Writing the audio to a file
    with open(save_file_path, "wb") as f:
        for chunk in response:
            if chunk:
                f.write(chunk)

    print(f"{save_file_path}: A new audio file was saved successfully!")

    # Return the path of the saved audio file
    return save_file_path


# if __name__ == "__main__":
#     # text_to_speech_file(
#     #     "Hey I am a good boy and its the python course",
#     #     "ac9a7034-2bf9-11f0-b9c0-ad551e1c593a",
#     # )