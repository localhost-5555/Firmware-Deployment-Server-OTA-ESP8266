# Firmware Deployment Server OTA Esp8266

This project includes a Flask server with an interface for upload a binary file which will be available in a route to be download. The other part is the code for an Esp8266 to check the version available on the server and if it's different from the current version running on the Esp8266, it will download the binary and update the firmware.

![App Screenshot](./docs/screenshots/interface.png)


## Tech Stack
**Board:** Esp8266 WEMOS D1 mini clone

**Client:** Html, TailwindCSS

**Server:** Python, Flask

## Run Locally

Clone the project

```bash
  git clone https://github.com/localhost-5555/Firmware-Deployment-Server-OTA-Esp8266.git
```
**Run server**

Go to the project directory

```bash
  cd server
```

Install dependencies, to run the server you need to install libraries from requirements.txt file, in this case the installation is globally since we didn't set a virtual environment.

```bash
  pip install -r requirements.txt
```

Start the server

```bash
  python3 app.py
```
The console will show some information about the server including the IP where the server is running, something like "192.168.0...". You'll need this for the Esp8266 code.

**Esp8266**

To upload the code for the Esp8266 we'll be using PlatformIO. Assuming that you know how to upload the project to the board and install the required libraries.

Open the project with PlatformIO, and make the following changes: 

Rename the file **"secrets_example.h"** to **"secrets.h"** in the path *Esp8266/include/*. Inside this file replace the wifi credentials with your own, and the server host with the IP address mentioned before.
If you're using a different development board make sure to do the necessary changes, the PlatformIO project is set to work with Esp8266 WEMOS D1 mini clone.
Once the server is running and the code for the Esp8266 is uploaded to the board it will star trying to check the route ***/version*** on the server, if the version on the server is different from the variable ***currentVersion*** in the code for the board, it will perform the update.

## Upload firmware with web interface

The code for Esp8266 is mainly for getting the binary from the server to perform the update in the microcontroller. A few lines were added to turn the built-in LED on and off.

Upload a new binary selecting a different version from **binaries** directory.

![App Screenshot](./docs/screenshots/upload.png) 

The version in this repository is 1.0.1.

![App Screenshot](./docs/screenshots/code1.png)

There's three example binaries, the only difference is the delay for turning on/off the led, delay for **version 1.0.1** is 1 second, **version 1.0.3** is 3 seconds, and **version 1.0.5** is 5 seconds. You can find binaries in the **binaries** directory, if you want to try them out.

![App Screenshot](./docs/screenshots/code2.png)

Once the file loads successfully, it's ready to deploy, click on "Deploy New Firmware", this will change the firmware on the **firmware** directory and change the version on **config.json** file. The name of the binary file will be used as the name of the version.
