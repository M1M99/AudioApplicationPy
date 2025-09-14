import os
import sys
from pdb import run
import pygame
import keyboard
import time
import json

# audios folder , ve burda mp3 , wav ve s audio fayllari var #
# AudioType # MP3 WAV
# LogAudio audio fayllari ile user ne edirse her addimi izleyir
# ve sonda umumi log datalar gorunsun ve hansi fayl en chox achilib ve
# hansi fayl daha chox dinlenilib onu tapsin

class Audio:
    def __init__(self, audio):
        self.audio = audio

    def __str__(self):
        return self.audio


class AudioService:
    folder_path = 'Audios'
    audios = []

    @classmethod
    def load_audios(cls):
        cls.audios.clear()
        if not os.path.exists(cls.folder_path):
            print("Audios folder not found.")
            return []

        for file in os.listdir(cls.folder_path):
            if file.endswith('.mp3') or file.endswith('.wav'):
                cls.audios.append(Audio(file))
        return cls.audios

    @staticmethod
    def run_music(file_path):
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        pygame.mixer.music.load(file_path)
        pygame.mixer.music.play()
        print("|> Playing...")

    @staticmethod
    def pause(audio_name=None):
        LogAudio.log_pause(audio_name)
        pygame.mixer.music.pause()

    @staticmethod
    def resume(audio_name=None):
        pygame.mixer.music.unpause()
        LogAudio.log_resume(audio_name)
        print('Resumed...')

    @staticmethod
    def stop(audio_name=None):
        pygame.mixer.music.stop()
        LogAudio.log_stop(audio_name)
        print('Stoped...')


def clear_keyboard_buffer():
    safe_keys = [
        'alt', 'alt gr', 'ctrl', 'shift', 'enter', 'space',
        'up', 'down', 'left', 'right', 'esc',
    ] + list("abcdefghijklmnopqrstuvwxyz0123456789")

    try:
        while any(keyboard.is_pressed(k) for k in safe_keys):
            pass
    except ValueError as e:
        print(f"Alert: Invalid Choice: {e}")


class LogAudio:
    log_file = 'Audios.log'
    logs = {}

    @classmethod
    def load_logs(cls):
        if os.path.exists(cls.log_file):
            with open(cls.log_file, 'r') as f:
                try:
                    cls.logs = json.load(f)
                except json.JSONDecodeError:
                    cls.logs = {}
        else:
            cls.logs = {}

    @classmethod
    def log_pause(cls, audio_name):
        cls.load_logs()
        if audio_name in cls.logs:
            cls.logs[audio_name]['pause_start'] = time.time()
        cls.save_logs()


    @classmethod
    def save_logs(cls):
        with open(cls.log_file, 'w') as f:
            json.dump(cls.logs, f, indent=4)

    @classmethod
    def log_play(cls, audio_name):
        cls.load_logs()
        if audio_name not in cls.logs:
            cls.logs[audio_name] = {'plays': 0, 'total_time': 0}
        cls.logs[audio_name]['plays'] += 1
        cls.logs[audio_name]['start_time'] = time.time()
        cls.logs[audio_name]['paused_duration'] = 0
        cls.logs[audio_name]['pause_start'] = None
        cls.save_logs()

    @classmethod
    def log_stop(cls, audio_name):
        cls.load_logs()
        if audio_name in cls.logs and 'start_time' in cls.logs[audio_name]:
            elapsed = time.time() - cls.logs[audio_name]['start_time']
            paused = cls.logs[audio_name].get('paused_duration', 0)
            cls.logs[audio_name]['total_time'] += (elapsed - paused)
            del cls.logs[audio_name]['start_time']
            cls.logs[audio_name].pop('pause_start', None)
            cls.logs[audio_name].pop('paused_duration', None)
            cls.save_logs()

    @classmethod
    def log_resume(cls, audio_name):
        cls.load_logs()
        if audio_name in cls.logs and cls.logs[audio_name].get('pause_start') is not None:
            paused = time.time() - cls.logs[audio_name]['pause_start']
            cls.logs[audio_name]['paused_duration'] += paused
            cls.logs[audio_name]['pause_start'] = None
        cls.save_logs()

    @classmethod
    def print_summary(cls):
        cls.load_logs()
        print("\nPlayback summary:")
        if len(cls.logs) > 0:
            for audio, data in cls.logs.items():
                print(f"{audio} -> Plays: {data['plays']}, Total time: {data['total_time']:.2f} seconds")

            if cls.logs:
                max_plays = max(cls.logs.items(), key=lambda x: x[1]['plays'])
                max_time = max(cls.logs.items(), key=lambda x: x[1]['total_time'])
                print(f"\nMost played: {max_plays[0]} with {max_plays[1]['plays']} plays")
                print(f"Most listened duration: {max_time[0]} with {max_time[1]['total_time']:.2f} seconds")
                input("Press enter to continue...")
        else :
            print("Your Summary Is Clear, Because Your Have Not Listened Yet")

class Main:
    @staticmethod
    def print_main():
        clear_keyboard_buffer()
        print("\nSelect audio by number (1, 2, 3...) or press Q to quit or L Go Logs")
        data = AudioService.load_audios()
        count = 0
        for audio in data:
            count += 1
            print(f"{count}. {audio}")
        try:
            key = keyboard.read_key()
            if key.isdigit():
                return int(key)
            elif key.lower() in ['q', 'm','l']:
                return key.lower()
        except KeyboardInterrupt:
            sys.exit()
        return key


while True:
    try:
        choice = Main.print_main()
    except KeyboardInterrupt:
        sys.exit()
    if choice == 'q':
        print("Exiting...")
        break
    if choice == 'l':
        LogAudio.print_summary()
    try:
        if type(choice) is int:
            if 1 <= choice <= len(AudioService.audios):
                selected_audio = AudioService.audios[choice - 1]
                print(f"Selected: {selected_audio.audio}")
                audio_path = os.path.join(AudioService.folder_path, selected_audio.audio)
                AudioService.run_music(audio_path)
                LogAudio.log_play(selected_audio.audio)
                while True:
                    print("Press SPACE to pause/resume, Q to quit, or M to go back to menu L Logs...")
                    key = keyboard.read_key()

                    if key.lower() == 'q':
                        print("Exiting...\n")
                        exit()

                    elif key.lower() == 'm':
                        AudioService.stop(selected_audio.audio)
                        break

                    elif key.lower() == 'l':
                        LogAudio.print_summary()

                    elif key == 'space':
                        AudioService.pause(selected_audio.audio)
                        print("Paused. Press SPACE again to resume...")
                        keyboard.wait('space')
                        while keyboard.is_pressed('space'):
                            pass
                        AudioService.resume(selected_audio.audio)
            else:
                print("Invalid input")
    except KeyboardInterrupt:
           print("Invalid choice")
