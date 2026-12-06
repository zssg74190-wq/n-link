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
const unsigned long MIN_FLIGHT_MS = 3000;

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

// Apogee detector: median filter + trend confirmation
static float altBuf[8];
static uint8_t altIdx = 0;
static uint8_t descentCount = 0;
static const uint8_t DESCENT_NEED = 4;
static const float APOGEE_DROP = 3.0;

static float medianAlt() {
    float s[8];
    for (uint8_t i = 0; i < 8; i++) s[i] = altBuf[i];
    for (uint8_t i = 0; i < 7; i++)
        for (uint8_t j = 0; j < 7 - i; j++)
            if (s[j] > s[j + 1]) {
                float t = s[j]; s[j] = s[j + 1]; s[j + 1] = t;
            }
    return (s[3] + s[4]) * 0.5f;
}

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
    for (uint8_t i = 0; i < 8; i++) altBuf[i] = 0;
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
            if (c == ' ' || c == '-' || (c >= '0' && c <= '9'))
                buf[bufLen++] = c;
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
        altIdx = 0;
        descentCount = 0;
        for (uint8_t i = 0; i < 8; i++) altBuf[i] = 0;
    }

    // Robust apogee detection: median filter + trend + min flight time
    if (flying && bmpOk && (millis() - igniteStart > MIN_FLIGHT_MS)) {
        float alt = bmp.readAltitude(1013.25);
        if (!isnan(alt)) {
            altBuf[altIdx++ & 7] = alt;
            float med = medianAlt();

            if (med > maxAlt) {
                maxAlt = med;
                descentCount = 0;
            } else if (maxAlt - med > APOGEE_DROP) {
                if (++descentCount >= DESCENT_NEED) {
                    parachute.write(90);
                    flying = false;
                }
            } else {
                descentCount = 0;
            }
        }
    }
}
