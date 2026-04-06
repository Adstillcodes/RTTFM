#include <Servo.h>

Servo servoIndexPinky;
Servo servoMiddleRing;

const int PIN_INDEX_PINKY =5;
const int PIN_MIDDLE_RING = 6;

const int FINGER_OPEN   = 0;
const int FINGER_CLOSED = 90;

void setup() {
  Serial.begin(9600);
  servoIndexPinky.attach(PIN_INDEX_PINKY);
  servoMiddleRing.attach(PIN_MIDDLE_RING);
  setFist(); // default position
}

void loop() {
  if (Serial.available() > 0) {
    char cmd = Serial.read();

    if (cmd == '1') {
      setYoSign();  // yo detected
    } else if (cmd == '0') {
      setFist();    // no yo
    }
  }
}

void setYoSign() {
  servoIndexPinky.write(FINGER_OPEN);
  servoMiddleRing.write(FINGER_CLOSED);
}

void setFist() {
  servoIndexPinky.write(FINGER_CLOSED);
  servoMiddleRing.write(FINGER_CLOSED);
}