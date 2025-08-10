import pygame  #biblioteca para crear los juegos
import sys     #para cerrar el juego

pygame.init()  #inicia pygame

# Tamaño de pantalla
ANCHO = 800
ALTO = 600
pantalla = pygame.display.set_mode((ANCHO, ALTO))  #crea la ventana del juego
pygame.display.set_caption("martin_cagliero game")  #título de la ventana

# Colores en formato RGB
NEGRO = (0, 0, 0)      #color de fondo
BLANCO = (255, 255, 255)  #color de los objetos

# Fuente para mostrar texto en pantalla (puntaje y vidas)
fuente = pygame.font.SysFont(None, 36)  #el número es el tamaño de letra

# Posición inicial de la pelota (centro de pantalla)
x = ANCHO // 2
y = ALTO // 2

# Propiedades de la pelota
radio = 20          #tamaño de la pelota
vel_x = 5           #velocidad horizontal
vel_y = 5           #velocidad vertical

# Propiedades de la barra (jugador)
barra_ancho = 100
barra_alto = 10
barra_x = (ANCHO - barra_ancho) // 2  #posición horizontal centrada
barra_y = ALTO - 40                   #posición vertical cerca del fondo
velocidad_barra = 10                  #cuánto se mueve la barra por tecla

# Contador de puntos y vidas
puntos = 0  #arranca en 0
vidas = 3   #arranca con 3 vidas

# Reloj para controlar FPS
reloj = pygame.time.Clock()

# Bucle principal del juego
while True:
    for evento in pygame.event.get():  #revisa eventos como cerrar ventana
        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    # Mover la barra con teclas
    teclas = pygame.key.get_pressed()
    if teclas[pygame.K_LEFT] and barra_x > 0:  #izquierda sin salir de la pantalla
        barra_x -= velocidad_barra
    if teclas[pygame.K_RIGHT] and barra_x < ANCHO - barra_ancho:  #derecha sin pasarse
        barra_x += velocidad_barra

    # Mover la pelota
    x += vel_x
    y += vel_y

    # Rebote en los bordes laterales
    if x - radio <= 0 or x + radio >= ANCHO:
        vel_x *= -1  #cambia dirección horizontal

    # Rebote en el borde superior
    if y - radio <= 0:
        vel_y *= -1  #cambia dirección vertical para que baje

    # Detectar si la pelota tocó la barra
    toque_vertical = y + radio >= barra_y  #llegó a la altura de la barra
    toque_horizontal = barra_x <= x <= barra_x + barra_ancho  #está sobre la barra

    if toque_vertical and toque_horizontal:
        vel_y *= -1  #rebota hacia arriba
        puntos += 1  #suma 1 punto cada vez que toca la barra

    # Si la pelota se cae (no tocó la barra)
    elif y + radio > ALTO:
        vidas -= 1  #pierde una vida
        if vidas == 0:  #si se quedó sin vidas
            texto = fuente.render("¡Game Over!", True, BLANCO)  #crea texto
            pantalla.blit(texto, ((ANCHO - texto.get_width()) // 2, ALTO // 2))  #lo muestra centrado
            pygame.display.flip()  #actualiza pantalla
            pygame.time.delay(2000)  #espera 2 segundos
            pygame.quit()  #sale del juego
            sys.exit()
        else:
            # Reiniciar posición de pelota al centro
            x = ANCHO // 2
            y = ALTO // 2
            vel_x = 5
            vel_y = 5

    # Dibujar todo
    pantalla.fill(NEGRO)  #fondo negro
    pygame.draw.circle(pantalla, BLANCO, (x, y), radio)  #pelota blanca
    pygame.draw.rect(pantalla, BLANCO, (barra_x, barra_y, barra_ancho, barra_alto))  #barra blanca

    # Mostrar texto de puntos y vidas en pantalla
    texto_puntos = fuente.render(f"Puntos: {puntos}", True, BLANCO)
    texto_vidas = fuente.render(f"Vidas: {vidas}", True, BLANCO)
    pantalla.blit(texto_puntos, (10, 10))  #parte superior izquierda
    pantalla.blit(texto_vidas, (ANCHO - 120, 10))  #parte superior derecha

    pygame.display.flip()  #actualiza todos los elementos en pantalla
    reloj.tick(60)  #60 FPS (cuadros por segundo)


