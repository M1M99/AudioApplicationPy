import os
import sys
import pygame
import keyboard
import time
import json
from abc import ABC, abstractmethod


class AbstractAudioPlayer(ABC):
    @abstractmethod
    def play(self): pass

    @abstractmethod
    def pause(self): pass

    @abstractmethod
    def resume(self): pass

    @abstractmethod
    def stop(self): pass


class Audio:
    def __init__(self, file_path):
        self.file_path = file_path
        self.file_name = os.path.basename(file_path)

    def __str__(self):
        return self.file_name


class MP3Audio(Audio, AbstractAudioPlayer):
    def play(self):
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        pygame.mixer.music.load(self.file_path)
        pygame.mixer.music.play()
        LogAudio.log_play(self.file_name)
        print(f"|> Playing MP3: {self.file_name}")

    def pause(self):
        pygame.mixer.music.pause()
        LogAudio.log_pause(self.file_name)

    def resume(self):
        pygame.mixer.music.unpause()
        LogAudio.log_resume(self.file_name)
        print("Resumed...")

    def stop(self):
        pygame.mixer.music.stop()
        LogAudio.log_stop(self.file_name)
        print("Stopped.")


class WAVAudio(Audio, AbstractAudioPlayer):
    def play(self):
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        pygame.mixer.music.load(self.file_path)
        pygame.mixer.music.play()
        LogAudio.log_play(self.file_name)
        print(f"|> Playing WAV: {self.file_name}")

    def pause(self):
        pygame.mixer.music.pause()
        LogAudio.log_pause(self.file_name)

    def resume(self):
        pygame.mixer.music.unpause()
        LogAudio.log_resume(self.file_name)
        print("Resumed...")

    def stop(self):
        pygame.mixer.music.stop()
        LogAudio.log_stop(self.file_name)
        print("Stopped.")


class AudioService:
    folder_path = 'Audios'
    audio_objects = []

    @classmethod
    def load_audios(cls):
        cls.audio_objects.clear()
        if not os.path.exists(cls.folder_path):
            print("Audios folder not found.")
            return []

        for file in os.listdir(cls.folder_path):
            file_path = os.path.join(cls.folder_path, file)
            if file.endswith('.mp3'):
                cls.audio_objects.append(MP3Audio(file_path))
            elif file.endswith('.wav'):
                cls.audio_objects.append(WAVAudio(file_path))
        return cls.audio_objects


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
    def log_pause(cls, audio_name):
        cls.load_logs()
        if audio_name in cls.logs:
            cls.logs[audio_name]['pause_start'] = time.time()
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
    def print_summary(cls):
        cls.load_logs()
        print("\nPlayback summary:")
        if cls.logs:
            for audio, data in cls.logs.items():
                print(f"{audio} -> Plays: {data['plays']}, Total time: {data['total_time']:.2f} seconds")

            max_plays = max(cls.logs.items(), key=lambda x: x[1]['plays'])
            max_time = max(cls.logs.items(), key=lambda x: x[1]['total_time'])
            print(f"\nMost played: {max_plays[0]} with {max_plays[1]['plays']} plays")
            print(f"Most listened duration: {max_time[0]} with {max_time[1]['total_time']:.2f} seconds")
        else:
            print("No playback data found.")
        input("Press Enter to return to menu...")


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


class Main:
    @staticmethod
    def print_main():
        clear_keyboard_buffer()
        print("\nSelect audio by number (1, 2, 3...) or press Q to quit or L for logs:")
        data = AudioService.load_audios()
        for idx, audio in enumerate(data, start=1):
            print(f"{idx}. {audio}")
        try:
            key = keyboard.read_key()
            if key.isdigit():
                return int(key)
            elif key.lower() in ['q', 'm', 'l']:
                return key.lower()
        except KeyboardInterrupt:
            sys.exit()


while True:
    try:
        choice = Main.print_main()
    except KeyboardInterrupt:
        sys.exit()

    if choice == 'q':
        print("Exiting...")
        break
    elif choice == 'l':
        LogAudio.print_summary()
    elif isinstance(choice, int):
        audio_list = AudioService.audio_objects
        if 1 <= choice <= len(audio_list):
            selected_audio = audio_list[choice - 1]
            selected_audio.play()

            while True:
                print("\nPress SPACE to pause/resume, Q to quit, M to menu, L for logs")
                key = keyboard.read_key()

                if key.lower() == 'q':
                    selected_audio.stop()
                    print("Exiting...\n")
                    exit()

                elif key.lower() == 'm':
                    selected_audio.stop()
                    break

                elif key.lower() == 'l':
                    LogAudio.print_summary()

                elif key == 'space':
                    selected_audio.pause()
                    print("Paused. Press SPACE to resume...")
                    keyboard.wait('space')
                    while keyboard.is_pressed('space'):
                        pass
                    selected_audio.resume()
        else:
            print("Invalid choice.")
