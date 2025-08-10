import pygame #biblioteca para crear los juegos
import sys #para cerrar el juego

# Inicializar pygame
pygame.init()

# Tamaño de pantalla
ANCHO = 800
ALTO = 600
pantalla = pygame.display.set_mode((ANCHO, ALTO))  #crea la ventana del juego de ese tamaño
pygame.display.set_caption("martin game") #titulo de la ventana

# Colores
NEGRO = (0, 0, 0)  #formato rgb, color de fondo
BLANCO = (255, 255, 255) #formato rgb, color de fondo

# Propiedades de la pelota
x = ANCHO // 2  #para q inicie en el centro de la pantalla
y = ALTO // 2

#tamaño de la pelota
radio = 20
#velocidad en pixeles
vel_x = 5
vel_y = 5

# Propiedades de la barra 
barra_ancho = 100  #TAMAÑO DE BARRA
barra_alto = 10

barra_x = (ANCHO - barra_ancho) // 2  #PARA Q LA BARRA ARRANQUE EN EL MEDIO
barra_y = ALTO - 40   #UBICA LA ARRA ABAJO
velocidad_barra = 10 #cuantos px se mueve al teclear

# creo reloj para controlar los FPS
reloj = pygame.time.Clock()  #herramienta de pygame , se crea ahora, se aplica dsp

# Bucle principal del juego, infinito
while True:
    for evento in pygame.event.get(): #lista de eventos q ocurrieron al teclear cada cosa
        if evento.type == pygame.QUIT: #si el jugador cierra la ventana, el sys deja de andar y se cierra el juego
            pygame.quit()
            sys.exit()

    # Mover la barra con teclas
    teclas = pygame.key.get_pressed() #abre diccionario de teclas de pygame
    if teclas[pygame.K_LEFT] and barra_x > 0:  #flecha izquierda del teclado, verifica q no t pases del borde izq
        barra_x -= velocidad_barra #si cumple las condiciones, mueve la barra a la izquierda (resta su posición).

    if teclas[pygame.K_RIGHT] and barra_x < ANCHO - barra_ancho: # lo mismo q antes pero con el borde derecho
        barra_x += velocidad_barra

    # Mover pelota
    x += vel_x 
    y += vel_y

    # Rebote en bordes horizontales y parte superior
    if x - radio <= 0 or x + radio >= ANCHO:  #si x es la posicion horizontal d la bocha, radio es el tamaño(distancia desde el centro hasta el borde) y ancho, es el ancho de la pantalla. 
        #x - radio es la posición del borde izquierdo de la pelota.
        #si eso es <= 0 quiere decir q la pelota cruzo el borde izq(q esta en posicion 0)
        #x + radio es la posición del borde derecho de la pelota.
        #si eso es mayor o igual que ANCHO, la pelota tocó el borde derecho de la pantalla.

        vel_x *= -1 #vel_x es la velocidad horizontal de la pelota, al multiplicar *-1 cambia direccion y es como si rebotara

    if y - radio <= 0:  #se fia si toco arriba
        vel_y *= -1 #cambia direccion para q baje

    # Verificar si la pelota tocó la barra
    toque_vertical = y + radio >= barra_y #¿la pelota bajó hasta la altura de la barra?
    toque_horizontal = barra_x <= x <= barra_x + barra_ancho #¿la pelota está encima de la barra?

    if toque_vertical and toque_horizontal:
        vel_y *= -1  # Rebote hacia arriba


    # Si la pelota pasa la barra, termina el juego
    elif y + radio > ALTO:
        pygame.quit()
        sys.exit()

    # Dibujar todo
    pantalla.fill(NEGRO)  #limpia la pantalla de negro
    pygame.draw.circle(pantalla, BLANCO, (x, y), radio)  #crea un circulo en pantalla, ese color, esa poscion y ese tamaño
    pygame.draw.rect(pantalla, BLANCO, (barra_x, barra_y, barra_ancho, barra_alto)) #dibuja la barra
    pygame.display.flip() #muestra todos los dibujos a la vez

    # Controlar FPS
    reloj.tick(60)




