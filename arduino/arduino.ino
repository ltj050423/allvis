#include <Servo.h>

Servo pan;
Servo tilt; 

const int pan_io = 5;
const int tilt_io = 7;

void setup() {
    pan.attach(pan_io);
    pan.write(90);
    tilt.attach(tilt_io);
    tilt.write(90);
    Serial.begin(9600);


}

void loop() {
    if(Serial.available()){

        char input = Serial.read();
    }
}
