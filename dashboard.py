import serial
import json
import pygame
import math
import random
from datetime import datetime

# ----------- CHANGE YOUR COM PORT HERE ----------- #
PORT = "COM7"
BAUD = 115200
ser = serial.Serial(PORT, BAUD, timeout=1)

# ------------ RADAR WINDOW SETTINGS --------------- #
WIDTH, HEIGHT = 600, 600
CENTER = (WIDTH // 2, HEIGHT // 2)
RADIUS = 280

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pluto Drone Radar Scanner")

clock = pygame.time.Clock()
alert_sound = pygame.mixer.Sound("alert.wav")   # Put alert.wav in same folder

sweep_angle = 0
detections = []

def rssi_to_distance(rssi):
    return max(20, min(260, 300 + rssi * 3))

def draw_radar():
    screen.fill((0, 0, 0))

    pygame.draw.circle(screen, (0, 255, 0), CENTER, RADIUS, 1)
    pygame.draw.circle(screen, (0, 80, 0), CENTER, int(RADIUS * 0.66), 1)
    pygame.draw.circle(screen, (0, 80, 0), CENTER, int(RADIUS * 0.33), 1)

    pygame.draw.line(
        screen, (0, 255, 0),
        CENTER,
        (CENTER[0] + RADIUS * math.cos(math.radians(sweep_angle)),
         CENTER[1] + RADIUS * math.sin(math.radians(sweep_angle))),
        2
    )

    for det in detections:
        color = (255, 0, 0) if det["type"] == "pluto" else (0, 255, 0)
        pygame.draw.circle(screen, color, (det["x"], det["y"]), 6)

def update_sweep():
    global sweep_angle
    sweep_angle = (sweep_angle + 2) % 360

def read_serial():
    global detections

    try:
        line = ser.readline().decode().strip()

        if line.startswith("{") and line.endswith("}"):
            data = json.loads(line)

            rssi = data["rssi"]
            dist = rssi_to_distance(rssi)

            angle = random.randint(0, 360)
            x = int(CENTER[0] + dist * math.cos(math.radians(angle)))
            y = int(CENTER[1] + dist * math.sin(math.radians(angle)))

            det = {
                "type": data.get("type", "wifi"),
                "x": x,
                "y": y,
                "time": datetime.now().strftime("%H:%M:%S")
            }

            detections.append(det)

            if data["type"] == "pluto":
                alert_sound.play()   # Alert sound for Pluto drone

            if len(detections) > 50:
                detections.pop(0)

    except:
        pass

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    draw_radar()
    update_sweep()
    read_serial()

    pygame.display.update()
    clock.tick(60)

pygame.quit()
