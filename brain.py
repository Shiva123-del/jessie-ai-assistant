from dotenv import load_dotenv
from google import genai
from tools import (open_app, remember, play_youtube, control_youtube,
                   seek_youtube, create_playlist, play_playlist)
from autoskip import auto_skip
from music import music_play_song, music_playlists, music_play_playlist, music_control
from whatsapp import whatsapp_message, whatsapp_open_chat
from eyes import look_at_screen

load_dotenv()
client = genai.Client()
memory = open("memory.txt").read()
chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config={
        "system_instruction": memory,
        "tools": [open_app, remember, play_youtube, control_youtube,
                  seek_youtube, create_playlist, play_playlist, auto_skip,
                  music_play_song, music_playlists, music_play_playlist, music_control,
                  whatsapp_message, whatsapp_open_chat, look_at_screen],
    },
)

def think(text):
    return chat.send_message(text).text