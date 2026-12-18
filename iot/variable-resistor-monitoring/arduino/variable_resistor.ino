int lastValue = -1;
unsigned long lastChangeTime = 0;
bool waitingSave = false;

void setup() {
    Serial.begin(9600);
}
void loop()
{
    int value = analogRead(A0);

    if(lastValue == -1 || abs(value - lastValue) >= 5){
        lastValue = value;
        lastChangeTime = millis();
        waitingSave = true;
    }

    if(waitingSave &&
       millis() - lastChangeTime >= 300){
        if(lastValue >= 500)
            Serial.println(String(lastValue)+",ON");
        else
            Serial.println(String(lastValue)+",OFF");

        waitingSave = false;
    }
}
