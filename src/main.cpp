/*
 * SG90 360° 连续旋转舵机 + 串口终端键盘控制（仅顺时针）
 * 舵机信号线 -> D15 (GPIO15)
 *
 * 360° 舵机不能设定绝对角度，只能通过「方向 + 转动时间」近似转角。
 * 请根据实际舵机微调 SERVO_CW_US / MS_PER_DEGREE。
 *
 * 终端操作（115200 波特率）：
 *   d / →  顺时针 270°
 *   h      显示帮助
 */

#include <Arduino.h>
#include <ESP32Servo.h>

#define SERVO_PIN      15

#define SERVO_STOP_US  1500
#define SERVO_CW_US    2000

#define ROTATE_DEG     270
#define MS_PER_DEGREE  3.3f

Servo servo;

bool rotating = false;
uint8_t escState = 0;

void printHelp() {
  Serial.println();
  Serial.println(F("=== SG90 360 终端控制 ==="));
  Serial.println(F("  d 或 →  顺时针 270°"));
  Serial.println(F("  h       显示本帮助"));
  Serial.println();
}

void stopServo() {
  servo.writeMicroseconds(SERVO_STOP_US);
}

void rotateCw() {
  if (rotating) {
    return;
  }

  rotating = true;
  unsigned long duration = (unsigned long)(ROTATE_DEG * MS_PER_DEGREE);

  servo.writeMicroseconds(SERVO_CW_US);
  delay(duration);
  stopServo();
  rotating = false;
}

void handleKey(char key) {
  switch (key) {
    case 'd':
    case 'D':
      Serial.println(F("CW 270 deg"));
      rotateCw();
      break;
    case 'h':
    case 'H':
      printHelp();
      break;
    default:
      break;
  }
}

void handleArrow(char arrow) {
  if (arrow == 'C') {
    Serial.println(F("CW 270 deg (->)"));
    rotateCw();
  }
}

void handleSerialInput() {
  while (Serial.available()) {
    char c = Serial.read();

    if (escState == 0) {
      if (c == 0x1B) {
        escState = 1;
      } else if (c != '\r' && c != '\n') {
        handleKey(c);
      }
      continue;
    }

    if (escState == 1) {
      escState = (c == 0x5B) ? 2 : 0;
      continue;
    }

    handleArrow(c);
    escState = 0;
  }
}

void setup() {
  Serial.begin(115200);
  delay(500);

  servo.attach(SERVO_PIN);
  stopServo();

  printHelp();
}

void loop() {
  handleSerialInput();
}
