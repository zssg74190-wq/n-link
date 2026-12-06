#include <Servo.h>
#include <Wire.h>
#include <Adafruit_BMP280.h>

Servo wingsX, wingsY, parachute;
Adafruit_BMP280 bmp;

const int IGNITER = 12;
const int LAUNCH_BT = 7;

const unsigned long LAUNCH_HOLD = 2000;
const unsigned long IGNITE_TIME = 1000;
const unsigned long FAILSAFE = 500;

String buf = "";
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

void parse(String s) {
  int sp = s.indexOf(' ');
  if (sp <= 0) return;
  int ex = s.substring(0, sp).toInt();
  int ey = s.substring(sp + 1).toInt();
  ex = constrain(ex, -180, 180);
  ey = constrain(ey, -180, 180);
  wingsX.write(map(ex, -180, 180, 60, 120));
  wingsY.write(map(ey, -180, 180, 60, 120));
  lastCmd = millis();
}

void loop() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '\n') {
      parse(buf);
      buf = "";
    } else if (c == ' ' || c == '-' || isDigit(c)) {
      buf += c;
    }
  }

  if (flying && millis() - lastCmd > FAILSAFE) {
    wingsX.write(90);
    wingsY.write(90);
  }

  bool bt = digitalRead(LAUNCH_BT) == LOW;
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
    if (alt > maxAlt) maxAlt = alt;
    if (maxAlt - alt > 2.0) {
      parachute.write(90);
      flying = false;
    }
  }
}
