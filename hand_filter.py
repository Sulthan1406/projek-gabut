import cv2
import mediapipe as mp
import math
import random

# Inisialisasi MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

print("Program 3 Custom Filters Berjalan! Tekan 'q' untuk keluar.")

# List untuk menyimpan posisi tetesan hujan (Gaya 👎)
raindrops = []

while cap.isOpened():
    success, img = cap.read()
    if not success:
        print("Gagal membaca frame dari kamera.")
        break

    img = cv2.flip(img, 1)
    h, w, c = img.shape
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    filter_status = "Normal Mode (Tunjukkan Tanganmu)"

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(
                img, hand_landmarks, mp_hands.HAND_CONNECTIONS,
                mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                mp_draw.DrawingSpec(color=(255, 0, 0), thickness=2, circle_radius=2)
            )

            # Ambil koordinat penting untuk pengecekan gestur
            y4 = hand_landmarks.landmark[4].y    # Jempol
            y8 = hand_landmarks.landmark[8].y    # Telunjuk
            y12 = hand_landmarks.landmark[12].y  # Tengah
            y16 = hand_landmarks.landmark[16].y  # Manis
            y20 = hand_landmarks.landmark[20].y  # Kelingking
            
            y6 = hand_landmarks.landmark[6].y    # Buku telunjuk
            y14 = hand_landmarks.landmark[14].y  # Buku jari manis

            # --- CEK GESTUR 1: 👎 (Jempol ke Bawah / Hujan Turun) ---
            # Cirikan jempol mengarah ke bawah (koordinat y jempol > pergelangan/buku jari)
            is_thumb_down = (y4 > hand_landmarks.landmark[3].y) and (y8 > y6)

            # --- CEK GESTUR 2: 🫶 (Love Korea - Jari jempol & telunjuk bersilang di atas) ---
            # Deteksi jarak jempol (4) dan telunjuk (8) yang rapat di dekat tengah/atas
            x4 = int(hand_landmarks.landmark[4].x * w)
            y4_px = int(y4 * h)
            x8 = int(hand_landmarks.landmark[8].x * w)
            y8_px = int(y8 * h)
            jarak_love_korea = math.hypot(x8 - x4, y8_px - y4_px)
            is_korea_love = jarak_love_korea < 35

            # --- CEK GESTUR 3: 🤟 (DJ Party Lights) ---
            is_telunjuk_keatas = y8 < y6
            is_kelingking_keatas = y20 < hand_landmarks.landmark[18].y
            is_tengah_tekuk = y12 > y14
            is_manis_tekuk = y16 > hand_landmarks.landmark[14].y
            is_dj_style = is_telunjuk_keatas and is_kelingking_keatas and is_tengah_tekuk and is_manis_tekuk

            # --- LOGIKA PILIHAN EFEK ---
            if is_thumb_down:
                filter_status = "Efek 1: 👎 Efek Hujan Turun 🌧️"
                # Tambahkan tetesan hujan baru secara acak di atas layar
                if len(raindrops) < 100:
                    raindrops.append([random.randint(0, w), random.randint(0, h)])
                
                # Gambar dan gerakkan tetesan hujan ke bawah
                for drop in raindrops:
                    cv2.line(img, (drop[0], drop[1]), (drop[0], drop[1] + 15), (255, 200, 100), 2)
                    drop[1] += 15 # Kecepatan jatuh
                    # Reset ke atas jika sudah lewat batas bawah layar
                    if drop[1] > h:
                        drop[1] = 0
                        drop[0] = random.randint(0, w)
                        
            elif is_korea_love:
                filter_status = "Efek 2: 🫶 Love Bertebaran dari Tengah! 💖"
                # Munculkan banyak simbol/lingkaran love warna pink di tengah layar
                center_x, center_y = w // 2, h // 2
                for _ in range(12):
                    lx = center_x + random.randint(-150, 150)
                    ly = center_y + random.randint(-150, 150)
                    cv2.circle(img, (lx, ly), random.randint(10, 25), (255, 105, 180), cv2.FILLED)
                    
            elif is_dj_style:
                filter_status = "Efek 3: 🤟 DJ PARTY LIGHTS ACTIVE! 🪩"
                # Munculkan lampu disko acak
                for _ in range(15):
                    rx = random.randint(0, w)
                    ry = random.randint(0, h)
                    r_color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
                    cv2.circle(img, (rx, ry), random.randint(6, 20), r_color, cv2.FILLED)
            else:
                filter_status = "Tracking Tangan (Coba Gaya 👎, 🫶, atau 🤟)"
                cv2.circle(img, (x8, y8), 10, (0, 255, 255), cv2.FILLED)

    # Tampilkan teks status di pojok kiri atas video
    cv2.putText(img, filter_status, (20, 50), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2, cv2.LINE_AA)

    # Tampilkan jendela video
    cv2.imshow("3 Custom Hand Filters", img)

    # Tekan 'q' untuk keluar
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
