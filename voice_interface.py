import speech_recognition as sr
import subprocess
import threading
import queue
import time
import os

class VoiceInterface:
    def __init__(self, wake_word="hey assistant"):
        self.recognizer = sr.Recognizer()
        self.wake_word = wake_word.lower()
        self.is_listening = False
        self.command_queue = queue.Queue()
        
        # Check available TTS engines
        self.tts_engine = self._detect_tts_engine()
        print(f"✓ Using TTS engine: {self.tts_engine}")
        
        # Adjust for ambient noise
        try:
            with sr.Microphone() as source:
                print("🎤 Calibrating microphone for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=2)
                print("✓ Microphone calibrated")
        except Exception as e:
            print(f"⚠️  Microphone setup warning: {e}")
    
    def _detect_tts_engine(self):
        """Detect which TTS engine is available on the system"""
        # Check for espeak
        if os.system("which espeak > /dev/null 2>&1") == 0:
            return "espeak"
        # Check for flite
        elif os.system("which flite > /dev/null 2>&1") == 0:
            return "flite"
        # Check for festival
        elif os.system("which festival > /dev/null 2>&1") == 0:
            return "festival"
        else:
            return "none"
    
    def speak(self, text):
        """Convert text to speech using system TTS"""
        try:
            print(f"🔊 Speaking: {text}")
            
            if self.tts_engine == "espeak":
                # Use espeak directly (more reliable on Pi)
                subprocess.run(
                    ['espeak', '-v', 'en-us', '-s', '150', text],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
            elif self.tts_engine == "flite":
                subprocess.run(
                    ['flite', '-t', text],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
            elif self.tts_engine == "festival":
                process = subprocess.Popen(
                    ['festival', '--tts'],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                process.communicate(input=text.encode())
            else:
                print(f"⚠️  No TTS engine available. Would say: {text}")
                
        except Exception as e:
            print(f"Speech error: {e}")
    
    def listen(self, timeout=5, phrase_time_limit=10):
        """Listen for voice input"""
        try:
            with sr.Microphone() as source:
                print("🎤 Listening...")
                audio = self.recognizer.listen(
                    source, 
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )
                
                try:
                    text = self.recognizer.recognize_google(audio)
                    print(f"👂 Heard: {text}")
                    return text.lower()
                except sr.UnknownValueError:
                    print("❓ Could not understand audio")
                    return None
                except sr.RequestError as e:
                    print(f"❌ Recognition error: {e}")
                    return None
                    
        except sr.WaitTimeoutError:
            return None
        except Exception as e:
            print(f"Listen error: {e}")
            return None
    
    def listen_for_wake_word(self):
        """Continuously listen for wake word"""
        print(f"👂 Listening for wake word: '{self.wake_word}'")
        
        while True:
            try:
                with sr.Microphone() as source:
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=3)
                    
                    try:
                        text = self.recognizer.recognize_google(audio).lower()
                        
                        if self.wake_word in text:
                            print(f"✓ Wake word detected!")
                            self.speak("Yes? How can I help?")
                            
                            # Now listen for the actual command
                            command = self.listen(timeout=10, phrase_time_limit=15)
                            if command:
                                self.command_queue.put(command)
                    
                    except sr.UnknownValueError:
                        pass  # Ignore unrecognized audio
                    except sr.RequestError:
                        time.sleep(1)
                        
            except sr.WaitTimeoutError:
                pass  # Normal timeout, keep listening
            except Exception as e:
                print(f"Wake word detection error: {e}")
                time.sleep(1)
    
    def start_wake_word_detection(self):
        """Start wake word detection in background thread"""
        self.is_listening = True
        thread = threading.Thread(target=self.listen_for_wake_word, daemon=True)
        thread.start()
        print(f"🎤 Wake word detection started (say '{self.wake_word}')")
        return thread
    
    def get_command(self, timeout=0.1):
        """Get command from queue (non-blocking)"""
        try:
            return self.command_queue.get(timeout=timeout)
        except queue.Empty:
            return None


# Test voice interface
if __name__ == "__main__":
    print("Testing Voice Interface")
    print("=" * 60)
    
    voice = VoiceInterface(wake_word="hey assistant")
    
    print("\nTest 1: Text-to-Speech")
    voice.speak("Hello! I am your household AI assistant. Voice interface is working!")
    
    print("\nTest 2: Speech Recognition (say something)")
    result = voice.listen(timeout=5)
    if result:
        voice.speak(f"You said: {result}")
    
    print("\nTest 3: Wake Word Detection")
    print(f"Say '{voice.wake_word}' followed by a command...")
    print("Press Ctrl+C to stop")
    
    # Start wake word detection
    voice.start_wake_word_detection()
    
    try:
        while True:
            command = voice.get_command(timeout=1)
            if command:
                print(f"\n✓ Command received: {command}")
                voice.speak(f"I heard: {command}")
    except KeyboardInterrupt:
        print("\n👋 Stopping voice interface...")