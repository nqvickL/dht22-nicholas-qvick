# Nicholas Qvick
# INTKM26A2
# Harjoitus 5 HTML tehtävä


import dht
import machine
import time
from umqtt.simple import MQTTClient
import network
import socket


led = machine.Pin("LED", machine.Pin.OUT)

# Hotspot nimi
SSID = "Slop"

# Super turvallinen salasana
PASSWORD = "12345678"

# Komennot wlan moduulin aloittamiseksi
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(SSID, PASSWORD)



# Kun langatonta yhteyttä ei saada muodostettua lopettaa toiminnon
while not wlan.isconnected():
    # Printti verkkoon yhdistämiselle
    print("Yhdistetään verkkoon...")
    led.on()
    time.sleep(1)


# ifconfig hakee verkon tiedot
ip = wlan.ifconfig()[0]
print("Yhdistetty! IP-osoite:", ip)
led.off()

# DHT22 sensori on pinnissä 22 (ohjeessa 15)
sensor = dht.DHT22(machine.Pin(21))


addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
server = socket.socket()
server.bind(addr)
server.listen(1)

while True:
    conn,addr = server.accept()
    request = conn.recv(1024).decode()

    html = """
        <html>
            <body>
                <h1>Pico W</h1>
                <p>IP address: """ + ip + """</p>
                <p><a href="/led/on"><button>LED on</button></a></p>
                <p><a href="/led/off"><button>LED off</button></a></p>
            </body>
        </html>
        """
    conn.send("HTTP/1.1 200 OK\r\n")
    conn.send("Content-Type: text/html\r\n\r\n")
    conn.send(html)
    if "GET /led/on" in request:
        led.on()
    elif "GET /led/off" in request:
        led.off()
    conn.close()

"""
# Tämän hetkinen syöte "ei mitään"
cur_value = None

# MQTT osoite ja laitteen nimi
client = MQTTClient(
    b"picow",
    "iot.research.hamk.fi",
    # Katkaisee yhteyden minutin kuluttua
    keepalive=60
)
# Yhdistää MQTT
client.connect()


while True:
    # DHT22 anturi mittaa
    sensor.measure()
    # Tuple lämpötilalle ja kosteudelle
    new_data = (sensor.temperature(), sensor.humidity())
    # If jos data muuttuu ottaa lukeman
    if (cur_value != new_data):
        # vanha value ja uusi value
        cur_value = new_data
        # printtaa lämpötilan
        print(cur_value[0],"*C")
        # printtaa kosteuden
        print(cur_value[1], "%RH")
        # julkaisu mqtt palvelimelle
        client.publish(
            # Osoite lämpötilalle
            b"HAMK/Fo/DHT22/2604983/lampotila",
            # Encode muuttaa arvon biteiksi
            f'{cur_value[0]}'.encode()
        )
        client.publish(
            # Osoite kosteudelle
            b"HAMK/Fo/DHT22/2604983/kosteus",
            # Encode muuttaa arvon biteiksi
            f'{cur_value[1]}'.encode()
        )
    # Sensori lukee 10 sekunnin välein
    time.sleep(10)

# Katkaise yhteys
client.disconnect()
"""