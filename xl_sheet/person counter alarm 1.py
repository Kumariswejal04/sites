import cv2
import pygame  # Using pygame instead of playsound for better control
import threading
import time

# Initialize pygame mixer for sound control
pygame.mixer.init()

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
cap = cv2.VideoCapture(0)

alarm_playing = False
alarm_thread = None
stop_alarm = False


def play_alarm_loop():
    global alarm_playing, stop_alarm

    # Load the sound file
    try:
        pygame.mixer.music.load("C:\\Users\\Swejal\\Downloads\\civil-defense-siren-128262 (1).mp3")

        while not stop_alarm:
            if alarm_playing:
                pygame.mixer.music.play(-1)  # Play indefinitely
                while alarm_playing and not stop_alarm:
                    time.sleep(0.1)  # Small delay to prevent high CPU usage
                pygame.mixer.music.stop()
            else:
                time.sleep(0.1)
    except pygame.error as e:
        print(f"Error loading sound file: {e}")


def start_alarm():
    global alarm_playing, alarm_thread, stop_alarm
    if not alarm_playing:
        alarm_playing = True
        if alarm_thread is None or not alarm_thread.is_alive():
            stop_alarm = False
            alarm_thread = threading.Thread(target=play_alarm_loop)
            alarm_thread.daemon = True
            alarm_thread.start()


def stop_alarm_func():
    global alarm_playing
    if alarm_playing:
        alarm_playing = False
        pygame.mixer.music.stop()


# Variables for face detection timing
no_face_counter = 0
no_face_threshold = 10  # Stop alarm after 10 frames without face detection

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 5)

        if len(faces) > 0:
            # Face detected - start alarm and reset counter
            start_alarm()
            no_face_counter = 0

            # Draw rectangles around detected faces
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

            # Add status text
            cv2.putText(frame, "FACE DETECTED - ALARM ON", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        else:
            # No face detected - increment counter
            no_face_counter += 1

            # Stop alarm if no face for threshold frames
            if no_face_counter >= no_face_threshold:
                stop_alarm_func()
                cv2.putText(frame, "NO FACE - ALARM OFF", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            else:
                cv2.putText(frame, f"NO FACE - STOPPING IN {no_face_threshold - no_face_counter}",
                            (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

        cv2.imshow('Face Detection - Press Q to Quit', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

except KeyboardInterrupt:
    print("Interrupted by user")

finally:
    # Cleanup
    stop_alarm = True
    stop_alarm_func()
    cap.release()
    cv2.destroyAllWindows()
    pygame.mixer.quit()
    print("Cleanup completed")