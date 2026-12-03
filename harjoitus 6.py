# Nicholas Qvick
# INTKM26A2
# Harjoitus 6 FoCar integraatio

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
import focar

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



# Kun langatonta yhteyttä ei saada muodostettua lopettaa toiminnon
while not wlan.isconnected():
    # Printti verkkoon yhdistämiselle
    print("Yhdistetään verkkoon...")
    # LED blink kun yhdistetään verkkoon 
    focar.led_blink()

# ifconfig hakee verkon tiedot
ip = wlan.ifconfig()[0]
print("Yhdistetty! IP-osoite:", ip)
# LED varmuuden vuoksi kiinni yhdistyksen jälkeen
led.off()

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
                <p><a href="/led/on"><button>SUORAAN</button></a></p>
                
            </body>
        </html>
        """
    conn.send("HTTP/1.1 200 OK\r\n")
    conn.send("Content-Type: text/html\r\n\r\n")
    conn.send(html)
    # HTML osoitteessa olevan napin toiminto if komennolla 
    if "GET /led/on" in request:
        # Tähän eteenpäin functio nappia painatessa!
        focar.eteenpain(aika=3)

    # Sulkee yhteyden kun kaikki tieto on lähetetty loppukäyttäjälle
    conn.close()



