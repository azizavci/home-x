#include "DHT.h"

#define DHTPIN 2
#define DHTTYPE DHT11
#define LDR_PIN A0  // LDR analog pin

DHT dht(DHTPIN, DHTTYPE);
int okumaNo = 0;

void setup() {
  Serial.begin(9600);
  Serial.println("DHT11+LDR CSV Modu Basladi!");
  dht.begin();
}

void loop() {
  delay(1000);

  float sicaklik = dht.readTemperature();
  float nem = dht.readHumidity();
  int isik = 1023 - analogRead(LDR_PIN);  // Tersle: 0=karanlık, 1023=aydınlık

  if (isnan(sicaklik) || isnan(nem)) {
    Serial.println("ERROR,0,0,0,0");
    return;
  }

  okumaNo++;

  // CSV: id,sicaklik,nem,isik,ms
  Serial.print(okumaNo);
  Serial.print(",");
  Serial.print(sicaklik);
  Serial.print(",");
  Serial.print(nem);
  Serial.print(",");
  Serial.print(isik);
  Serial.print(",");
  Serial.println(millis());
}
