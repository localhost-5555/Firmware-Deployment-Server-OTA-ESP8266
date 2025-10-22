#include <Arduino.h>

#include <ESP8266WiFi.h>
#include <ESP8266WiFiMulti.h>

#include <ESP8266HTTPClient.h>

#include <WiFiClient.h>
#include <ArduinoJson.h>

#include "secrets.h"

const char* firmwareVersionUrl = FIRMWARE_VERSION_URL;
const char* firmwareUrl = FIRMWARE_URL;
const String currentVersion = "1.0.1";

const char* ssid = SECRET_SSID;
const char* password = SECRET_PSWD;

ESP8266WiFiMulti WiFiMulti;

WiFiClient client;

HTTPClient http;

void performOTAUpdate() {
    Serial.println("Starting update");
    HTTPClient http;
    http.begin(client, firmwareUrl);
    
    int httpCode = http.GET();
    if (httpCode == 200) {
        Serial.println("Package ready?");
        int contentLength = http.getSize();
        Serial.println("Package size?:");
        Serial.println(contentLength);

        bool canBegin = Update.begin(contentLength);
        Serial.println("Can begin?:");
        Serial.println(canBegin);
        
        if (canBegin) {
            Serial.println("Beginning?:");

            // Get pointer to the HTTP response stream
            WiFiClient * stream = http.getStreamPtr();
            // Write incoming firmware data from stream to device flash memory
            size_t written = Update.writeStream(*stream);
            
            if (Update.end()) {
                if (Update.isFinished()) {
                    Serial.println("Restarting ESP:");

                    ESP.restart();
                }
            }
        }
    }
    http.end();
}

void checkForUpdates() {
    HTTPClient http;
    http.begin(client, firmwareVersionUrl);
    Serial.println("Check for updates at:");
    Serial.println(firmwareVersionUrl);

    if (http.GET() == 200) {
        String jsonResponse = http.getString();
        Serial.println("HTTP RESPONSE?:");
        Serial.println(jsonResponse);

        // Define the size for the JSON document
        JsonDocument doc;

        // Parse the JSON string
        DeserializationError error = deserializeJson(doc, jsonResponse);

        if (error) {
            Serial.print(F("deserializeJson() failed: "));
            Serial.println(error.f_str());
            http.end();
            return; // Exit if parsing fails
        }

        // Extract the version value as a String
        // The .as<String>() converts the JsonVariant to a String object
        String newVersion = doc["version"].as<String>(); 
        
        Serial.print("Extracted new version: ");
        Serial.println(newVersion);

        // Now, compare the extracted version string with the currentVersion string
        if (newVersion.length() > 0 && newVersion != currentVersion) {
            Serial.println("New version available");
            Serial.print("New version: ");
            Serial.println(newVersion);
            Serial.print("Current version: ");
            Serial.println(currentVersion);
            performOTAUpdate();
        } else if (newVersion.length() == 0) {
            Serial.println("Error: Could not find 'version' key in JSON.");
        } else {
            Serial.println("Firmware is up to date.");
        }

    } else {
        Serial.print("HTTP GET failed, error code: ");
        Serial.println(http.GET());
    }
    http.end();
}

void setup() {
  // Set builtin led for testing
  pinMode(LED_BUILTIN, OUTPUT);

  Serial.begin(115200);
  // Serial.setDebugOutput(true);

  for (uint8_t t = 4; t > 0; t--) {
    Serial.printf("[SETUP] WAIT %d...\n", t);
    Serial.flush();
    delay(1000);
  }

  WiFi.mode(WIFI_STA);
  WiFiMulti.addAP(ssid, password);
}

void loop() {
  // wait for WiFi connection
  if ((WiFiMulti.run() == WL_CONNECTED)) {

    Serial.print("[HTTP] begin...\n");
    if (http.begin(client, firmwareVersionUrl)) {


      Serial.print("[HTTP] GET...\n");
      // start connection and send HTTP header
      int httpCode = http.GET();

      // httpCode will be negative on error
      if (httpCode > 0) {
        // HTTP header has been send and Server response header has been handled
        Serial.printf("[HTTP] GET... code: %d\n", httpCode);

        // file found at server
        if (httpCode == HTTP_CODE_OK || httpCode == HTTP_CODE_MOVED_PERMANENTLY) {
          String payload = http.getString();
          Serial.println(payload);
        }
      } else {
        Serial.printf("[HTTP] GET... failed, error: %s\n", http.errorToString(httpCode).c_str());
      }

      http.end();
    } else {
      Serial.println("[HTTP] Unable to connect");
    }
  }
  
  checkForUpdates();

  int wait = 1000;
  digitalWrite(LED_BUILTIN, HIGH);  // turn the LED on
  delay(wait);                    
  digitalWrite(LED_BUILTIN, LOW);   // turn the LED off
  delay(wait);                      
}

