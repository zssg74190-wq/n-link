#include <Servo.h>
#include <Wire.h>
#include <Adafruit_BMP280.h>

Servo wingsX, wingsY, parachute;
Adafruit_BMP280 bmp;

const int IGNITER = 12;
const int LAUNCH_BT = 7;

const unsigned long LAUNCH_HOLD = 2000;
const unsigned long IGNITE_TIME = 1000;
const unsigned long FAILSAFE_MS = 500;

static char buf[24];
static uint8_t bufLen = 0;

unsigned long lastCmd = 0;
unsigned long pressStart = 0;
unsigned long igniteStart = 0;
bool pressed = false;
bool igniting = false;
bool flying = false;
bool bmpOk = false;
float maxAlt = 0;

void setup() {
  Serial.begin(115200);
  wingsX.attach(9);
  wingsY.attach(6);
  parachute.attach(10);
  pinMode(IGNITER, OUTPUT);
  pinMode(LAUNCH_BT, INPUT_PULLUP);
  digitalWrite(IGNITER, LOW);
  bmpOk = bmp.begin(0x76);
  wingsX.write(90);
  wingsY.write(90);
  parachute.write(0);
}

void parse(const char* s) {
  char* end = nullptr;
  long ex = strtol(s, &end, 10);
  if (!end || *end == '\0') return;
  long ey = strtol(end, nullptr, 10);
  ex = constrain(ex, -180, 180);
  ey = constrain(ey, -180, 180);
  wingsX.write(map((int)ex, -180, 180, 60, 120));
  wingsY.write(map((int)ey, -180, 180, 60, 120));
  lastCmd = millis();
}

void loop() {
  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '\n') {
      buf[bufLen] = '\0';
      if (bufLen > 0) parse(buf);
      bufLen = 0;
    } else if (bufLen < sizeof(buf) - 1) {
      if (c == ' ' || c == '-' || (c >= '0' && c <= '9')) {
        buf[bufLen++] = c;
      }
    }
  }

  if (flying && (millis() - lastCmd > FAILSAFE_MS)) {
    wingsX.write(90);
    wingsY.write(90);
  }

  bool bt = (digitalRead(LAUNCH_BT) == LOW);
  if (bt && !pressed && !igniting && !flying) {
    pressed = true;
    pressStart = millis();
  } else if (!bt) {
    pressed = false;
  }

  if (pressed && !igniting && !flying && millis() - pressStart > LAUNCH_HOLD) {
    digitalWrite(IGNITER, HIGH);
    igniting = true;
    igniteStart = millis();
  }

  if (igniting && millis() - igniteStart > IGNITE_TIME) {
    digitalWrite(IGNITER, LOW);
    igniting = false;
    pressed = false;
    flying = true;
    maxAlt = 0;
    lastCmd = millis();
  }

  if (flying && bmpOk) {
    float alt = bmp.readAltitude(1013.25);
    if (!isnan(alt)) {
      if (alt > maxAlt) maxAlt = alt;
      if (maxAlt - alt > 2.0) {
        parachute.write(90);
        flying = false;
      }
    }
  }
}
