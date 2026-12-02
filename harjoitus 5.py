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

def led_blink():
    led.on()
    time.sleep(0.5)
    led.off()
    time.sleep(0.25)

# Kun langatonta yhteyttä ei saada muodostettua lopettaa toiminnon
while not wlan.isconnected():
    # Printti verkkoon yhdistämiselle
    print("Yhdistetään verkkoon...")
    # LED blink kun yhdistetään verkkoon 
    led_blink()





# ifconfig hakee verkon tiedot
ip = wlan.ifconfig()[0]
print("Yhdistetty! IP-osoite:", ip)
# LED varmuuden vuoksi kiinni yhdistyksen jälkeen
led.off()

# DHT22 sensori on pinnissä 22 (ohjeessa 15)
sensor = dht.DHT22(machine.Pin(21))


addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
server = socket.socket()
server.bind(addr)
server.listen(1)

# Looppi nettisivujen pyörittämiseksi
while True:
    conn,addr = server.accept()
    request = conn.recv(1024).decode()

    html = """
        <html>
            <body>
                <h1>Pico W</h1>
                <p>IP address: """ + ip + """</p>
                <p><a href="/led/on"><button>Lähetä dataa</button></a></p>
                
            </body>
        </html>
        """
    conn.send("HTTP/1.1 200 OK\r\n")
    conn.send("Content-Type: text/html\r\n\r\n")
    conn.send(html)

    if "GET /led/on" in request:
        # MQTT osoite ja laitteen nimi
        client = MQTTClient(
            b"picow",
            "iot.research.hamk.fi",
            # Katkaisee yhteyden minutin kuluttua 
            # (ei toiminu ilman, kysy petriltä????)
            keepalive=60
        )
        # Yhdistää MQTT
        client.connect()
        # DHT22 anturi mittaa        
        sensor.measure()
        # Tuple lämpötilalle ja kosteudelle
        new_data = (sensor.temperature(), sensor.humidity())

        # LED vilkkuu indikaatioksi että nyt lähtee dataa
        led_blink()
        client.publish(
            # Osoite lämpötilalle ja kosteudelle
            b"HAMK/Fo/DHT22/2604983/statsit",
            # Encode muuttaa arvon biteiksi
            f'{"Celsius:",new_data[0],"Kosteus:", new_data[1]}'.encode()
        )
        """
        client.publish(
            # Osoite kosteudelle
            b"HAMK/Fo/DHT22/2604983/kosteus",
            # Encode muuttaa arvon biteiksi
            f'{new_data[1]}'.encode()
        )"""
        client.disconnect()


    conn.close()



