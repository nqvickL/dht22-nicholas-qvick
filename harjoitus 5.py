# Nicholas Qvick
# INTKM26A2
# Harjoitus 5 HTML tehtävä

# Lämpötila anturin kirjasto
import dht
import machine
# Ajan kirjasto
import time
# kerätään mqtt palvelun data picosta
from umqtt.simple import MQTTClient
# Kirjasto verkko moduulille
import network
# Tarkista !
import socket

# LED olio
led = machine.Pin("LED", machine.Pin.OUT)

# Hotspot nimi
SSID = "Slop"

# Super turvallinen salasana
PASSWORD = "12345678"

# Komennot wlan moduulin aloittamiseksi
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(SSID, PASSWORD)

# Funktio LED vilkuttamiselle / indikoimiseksi 
def led_blink():
    led.on()
    time.sleep(0.5)
    led.off()
    time.sleep(0.25)
    led.on()
    time.sleep(0.5)
    led.off()
    time.sleep(1)    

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

# Määritellään alkio osoite lämpötilalle ja kosteudelle
osoite = "HAMK/Fo/DHT22/2604983/statsit"

addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
server = socket.socket()
server.bind(addr)
server.listen(1)

# Looppi nettisivujen pyörittämiseksi
while True:
    # Avaa yhteyden ja syötteen loppu käyttäjälle
    conn,addr = server.accept()
    request = conn.recv(1024).decode()

    # HTML koodin pätkä nappulalla
    html = """
        <html>
            <body>
                <h1>Pico W</h1>
                <p>IP address: """ + ip + """</p>
                <p><a href="/led/on"><button>SEND DATA</button></a></p>
                
            </body>
        </html>
        """
    conn.send("HTTP/1.1 200 OK\r\n")
    conn.send("Content-Type: text/html\r\n\r\n")
    conn.send(html)
    # HTML osoitteessa olevan napin toiminto if komennolla 
    if "GET /led/on" in request:
        # MQTT osoite ja laitteen nimi
        client = MQTTClient(
            # Tunniste (ei toiminu jostai syyst ilman tutki!)
            b"picowNQ",
            # Brokerin osoite
            "iot.research.hamk.fi",
            # Katkaisee yhteyden minutin kuluttua 
            # löytyy simple.py __init__ määriteltynä, siksi täytyy olla mukana
            keepalive=60 # Ilmeisesti HAMKin MQTT ei toimi keepalive=0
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
            osoite.encode(),
            # Encode muuttaa arvon biteiksi
            f'{new_data[0], new_data[1]}'.encode()
        )
        # Kaikki avatut yhteydet on katkaistava
        client.disconnect()
    # Sulkee yhteyden kun kaikki tieto on lähetetty loppukäyttäjälle
    conn.close()



