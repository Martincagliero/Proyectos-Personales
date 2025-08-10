import pygame  # Importa la biblioteca para crear juegos
import sys     # Permite salir del programa
import random  # Para elegir números al azar
import os      # Para manejar archivos (guardar récord)

pygame.init()  # Inicializa todos los módulos de pygame

# --- CONSTANTES DE PANTALLA ---
ANCHO = 800  # Ancho de la ventana
ALTO = 600   # Alto de la ventana
pantalla = pygame.display.set_mode((ANCHO, ALTO))  # Crea la ventana del juego
pygame.display.set_caption("martin_cagliero game avanzado")  # Título de la ventana

# --- COLORES ---
NEGRO = (0, 0, 0)           # Color negro para fondo
BLANCO = (255, 255, 255)    # Color blanco para objetos
ROJO = (255, 0, 0)          # Color rojo para corazones y efectos
VERDE = (0, 255, 0)         # Verde para efectos

# --- FUENTES ---
fuente = pygame.font.SysFont(None, 36)  # Fuente para textos normales
fuente_grande = pygame.font.SysFont(None, 72)  # Fuente para textos grandes

# --- RELOJ Y FPS ---
reloj = pygame.time.Clock()  # Reloj para controlar velocidad del juego
FPS = 60                     # Cuadros por segundo (60 es ideal para que se vea fluido)

# --- VARIABLES DE JUEGO INICIALES ---
vidas_p1 = 3  # Vidas del jugador 1
vidas_p2 = 3  # Vidas del jugador 2 (para multijugador)
puntos_p1 = 0  # Puntos jugador 1
puntos_p2 = 0  # Puntos jugador 2
nivel = 1      # Nivel inicial
powerup_tiempo = 0  # Tiempo restante para power-up activo
multiplicador_p1 = 1  # Multiplicador de puntos jugador 1
multiplicador_p2 = 1  # Multiplicador de puntos jugador 2

# --- CONTROLES POR DEFECTO ---
controles_p1 = {'izquierda': pygame.K_a, 'derecha': pygame.K_d}  # Teclas jugador 1: A y D
controles_p2 = {'izquierda': pygame.K_LEFT, 'derecha': pygame.K_RIGHT}  # Teclas jugador 2: flechas

# --- ESTADOS ---
en_juego = False
pausado = False
modo_multijugador = True  # True para 2 jugadores, False para 1 jugador

# --- BARRAS DE LOS JUGADORES ---
class Barra:
    def __init__(self, x_inicial, controles):  # Crea una barra con posición y controles
        self.ancho = 100        # Ancho de la barra
        self.alto = 10          # Alto de la barra
        self.x = x_inicial      # Posición horizontal inicial
        self.y = ALTO - 40      # Posición vertical fija (cerca del fondo)
        self.color = BLANCO     # Color de la barra
        self.velocidad = 10     # Velocidad a la que se mueve la barra
        self.controles = controles  # Diccionario con teclas para mover
        self.powerup_fin = 0    # Tiempo en que termina el power-up de ancho
        self.ancho_normal = 100 # Ancho base, para restaurar luego del power-up

    def mover(self, teclas):  # Mueve la barra según teclas presionadas
        if teclas[self.controles['izquierda']] and self.x > 0:
            self.x -= self.velocidad  # Mover izquierda si no sale de pantalla
        if teclas[self.controles['derecha']] and self.x < ANCHO - self.ancho:
            self.x += self.velocidad  # Mover derecha si no sale de pantalla

    def activar_powerup(self, tipo):  # Aplica power-up (por ahora sólo barra ancha)
        if tipo == 'barra_ancha':
            self.ancho = 200       # Barra se hace el doble de ancha
            self.powerup_fin = pygame.time.get_ticks() + 10000  # Dura 10 segundos

    def actualizar(self):  # Chequea si el power-up debe terminar
        if self.powerup_fin != 0 and pygame.time.get_ticks() > self.powerup_fin:
            self.ancho = self.ancho_normal  # Vuelve a ancho normal
            self.powerup_fin = 0

    def dibujar(self, pantalla):  # Dibuja la barra en la pantalla
        pygame.draw.rect(pantalla, self.color, (self.x, self.y, self.ancho, self.alto))

# --- PELOTA ---
class Pelota:
    def __init__(self):
        self.radio = 20                  # Tamaño de la pelota
        self.x = ANCHO // 2              # Posición horizontal inicial
        self.y = ALTO // 2               # Posición vertical inicial
        self.vel_x = random.choice([-5, 5])  # Velocidad horizontal inicial aleatoria
        self.vel_y = 5                   # Velocidad vertical inicial
        self.color = BLANCO              # Color blanco
        self.rebote_effect_timer = 0    # Para efecto visual
        self.velocidad_incremento = 0.5  # Incremento de velocidad por rebote

    def mover(self):
        self.x += self.vel_x            # Suma la velocidad al movimiento horizontal
        self.y += self.vel_y            # Suma la velocidad al movimiento vertical

        # Rebote en los bordes izquierdo y derecho
        if self.x - self.radio <= 0 or self.x + self.radio >= ANCHO:
            self.vel_x *= -1           # Cambia dirección horizontal
            self.rebote_effect_timer = 5  # Activa efecto visual de rebote

        # Rebote en el techo
        if self.y - self.radio <= 0:
            self.vel_y *= -1           # Cambia dirección vertical
            self.rebote_effect_timer = 5

    def dibujar(self, pantalla):
        color = VERDE if self.rebote_effect_timer > 0 else self.color  # Cambia color en rebote
        pygame.draw.circle(pantalla, color, (int(self.x), int(self.y)), self.radio)
        if self.rebote_effect_timer > 0:
            self.rebote_effect_timer -= 1  # Disminuye el tiempo del efecto

    def rebote_barra(self, barra):
        self.vel_y *= -1               # Rebota verticalmente
        # Aumenta velocidad para subir dificultad
        if self.vel_y < 0:
            self.vel_y -= self.velocidad_incremento
        else:
            self.vel_y += self.velocidad_incremento
        if self.vel_x < 0:
            self.vel_x -= self.velocidad_incremento
        else:
            self.vel_x += self.velocidad_incremento
        self.rebote_effect_timer = 5

        # Ajustar dirección horizontal según donde toque la barra
        diferencia_x = self.x - (barra.x + barra.ancho / 2)
        self.vel_x += diferencia_x * 0.05  # Cambia ángulo del rebote

    def fuera_de_pantalla(self):
        return self.y - self.radio > ALTO  # Si cae abajo de la pantalla

    def reset_pos(self):
        self.x = ANCHO // 2
        self.y = ALTO // 2
        self.vel_x = random.choice([-5, 5])
        self.vel_y = 5

# --- POWER-UPS ---
class PowerUp:
    def __init__(self):
        self.tipos = ['barra_ancha', 'vida_extra', 'multiplicador']  # Tipos de power-up
        self.tipo = random.choice(self.tipos)  # Elige uno al azar
        self.tamaño = 30
        self.x = random.randint(50, ANCHO - 50)
        self.y = -self.tamaño  # Aparece arriba de la pantalla
        self.vel_y = 3        # Velocidad con la que baja
        self.color = (0, 0, 255)  # Color azul por defecto
        if self.tipo == 'barra_ancha':
            self.color = (255, 255, 0)  # Amarillo para barra ancha
        elif self.tipo == 'vida_extra':
            self.color = (255, 0, 0)    # Rojo para vida extra
        elif self.tipo == 'multiplicador':
            self.color = (0, 255, 0)    # Verde para multiplicador

    def mover(self):
        self.y += self.vel_y  # Baja

    def dibujar(self, pantalla):
        pygame.draw.rect(pantalla, self.color, (self.x, self.y, self.tamaño, self.tamaño))

    def tocado_por_barra(self, barra):
        # Chequea si la barra toca el power-up (colisión simple)
        return (barra.x < self.x + self.tamaño and
                barra.x + barra.ancho > self.x and
                barra.y < self.y + self.tamaño and
                barra.y + barra.alto > self.y)

# --- PARTICULAS PARA EFECTOS ---
class Particula:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.tamaño = random.randint(2, 5)
        self.color = random.choice([ROJO, VERDE, BLANCO])
        self.vel_x = random.uniform(-2, 2)
        self.vel_y = random.uniform(-2, 2)
        self.tiempo_vida = 30  # Cuántos frames dura

    def mover(self):
        self.x += self.vel_x
        self.y += self.vel_y
        self.tiempo_vida -= 1

    def dibujar(self, pantalla):
        pygame.draw.circle(pantalla, self.color, (int(self.x), int(self.y)), self.tamaño)

# --- FUNCIONES AUXILIARES ---
def dibujar_vidas(pantalla, vidas, x_start, y_start):
    # Dibuja corazones para mostrar vidas
    corazon_img = pygame.Surface((30, 30), pygame.SRCALPHA)
    pygame.draw.polygon(corazon_img, ROJO, [(15,5), (28,12), (28,25), (15,29), (2,25), (2,12)])
    for i in range(vidas):
        x = x_start + i * 40
        pantalla.blit(corazon_img, (x, y_start))

def mostrar_texto_centrado(pantalla, texto, y, fuente_usar=fuente):
    render = fuente_usar.render(texto, True, BLANCO)
    x = (ANCHO - render.get_width()) // 2
    pantalla.blit(render, (x, y))

def guardar_record(puntos):
    try:
        with open("record.txt", "r") as f:
            record = int(f.read())
    except:
        record = 0
    if puntos > record:
        with open("record.txt", "w") as f:
            f.write(str(puntos))
        return puntos
    return record

def cargar_record():
    try:
        with open("record.txt", "r") as f:
            return int(f.read())
    except:
        return 0

# --- MENÚS ---
def menu_inicio():
    pantalla.fill(NEGRO)
    mostrar_texto_centrado(pantalla, "Presiona ENTER para empezar", ALTO // 2 - 60, fuente_grande)
    mostrar_texto_centrado(pantalla, "Flechas Izquierda/Derecha para mover (Jugador 2)", ALTO // 2 - 10)
    mostrar_texto_centrado(pantalla, "A y D para mover (Jugador 1)", ALTO // 2 + 20)
    mostrar_texto_centrado(pantalla, "P para pausar, M para cambiar modo jugador", ALTO // 2 + 50)
    record = cargar_record()
    mostrar_texto_centrado(pantalla, f"Récord: {record}", ALTO // 2 + 90)
    pygame.display.flip()

def menu_pausa():
    pantalla.fill(NEGRO)
    mostrar_texto_centrado(pantalla, "Juego pausado", ALTO // 2 - 20, fuente_grande)
    mostrar_texto_centrado(pantalla, "Presiona P para continuar", ALTO // 2 + 20)
    pygame.display.flip()

# --- INICIALIZACIÓN DE OBJETOS ---
barra1 = Barra(ANCHO // 4 - 50, controles_p1)  # Barra jugador 1
barra2 = Barra(3 * ANCHO // 4 - 50, controles_p2)  # Barra jugador 2
pelotas = [Pelota()]  # Lista de pelotas
powerups = []         # Lista de power-ups activos
particulas = []       # Lista de partículas para efectos

# --- MÚSICA DE FONDO ---
# Como no tenemos archivos, dejamos esta parte preparada para agregar luego música
musica_activada = False

# --- BUCLE PRINCIPAL ---
while True:
    if not en_juego:
        menu_inicio()  # Muestra menú de inicio
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_RETURN:
                    en_juego = True
                    pausado = False
                    vidas_p1 = 3
                    vidas_p2 = 3
                    puntos_p1 = 0
                    puntos_p2 = 0
                    nivel = 1
                    multiplicador_p1 = 1
                    multiplicador_p2 = 1
                    barra1 = Barra(ANCHO // 4 - 50, controles_p1)
                    barra2 = Barra(3 * ANCHO // 4 - 50, controles_p2)
                    pelotas = [Pelota()]
                    powerups = []
                    particulas = []
                elif evento.key == pygame.K_m:
                    modo_multijugador = not modo_multijugador  # Cambia modo entre 1 o 2 jugadores

        reloj.tick(FPS)
        continue

    if pausado:
        menu_pausa()  # Muestra pantalla de pausa
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_p:
                    pausado = False
        reloj.tick(FPS)
        continue

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_p:
                pausado = True

    teclas = pygame.key.get_pressed()
    barra1.mover(teclas)  # Mueve barra 1
    if modo_multijugador:
        barra2.mover(teclas)  # Mueve barra 2 solo si hay 2 jugadores

    # Actualiza barras (power-ups)
    barra1.actualizar()
    barra2.actualizar()

    # Mover pelotas y manejar colisiones
    for pelota in pelotas[:]:  # Copia para poder modificar lista dentro del loop
        pelota.mover()

        # Rebote con barra 1
        if (pelota.y + pelota.radio >= barra1.y and
            barra1.x <= pelota.x <= barra1.x + barra1.ancho and
            pelota.vel_y > 0):
            pelota.rebote_barra(barra1)
            puntos_p1 += 1 * multiplicador_p1
            # Cada 5 puntos sube el nivel y dificultad
            if puntos_p1 % 5 == 0:
                nivel += 1
                # Añade una pelota extra hasta 5 pelotas
                if len(pelotas) < 5:
                    pelotas.append(Pelota())

            # Generar partículas en rebote
            for _ in range(10):
                particulas.append(Particula(pelota.x, pelota.y))

        # Rebote con barra 2 (si modo multijugador)
        if modo_multijugador:
            if (pelota.y + pelota.radio >= barra2.y and
                barra2.x <= pelota.x <= barra2.x + barra2.ancho and
                pelota.vel_y > 0):
                pelota.rebote_barra(barra2)
                puntos_p2 += 1 * multiplicador_p2

                if puntos_p2 % 5 == 0:
                    nivel += 1
                    if len(pelotas) < 5:
                        pelotas.append(Pelota())

                for _ in range(10):
                    particulas.append(Particula(pelota.x, pelota.y))

        # Si la pelota se cae
        if pelota.fuera_de_pantalla():
            # Se cae la pelota, pierde vida jugador 1 o 2 según proximidad (más cercano)
            distancia_p1 = abs(pelota.x - (barra1.x + barra1.ancho / 2))
            distancia_p2 = abs(pelota.x - (barra2.x + barra2.ancho / 2))
            if modo_multijugador and distancia_p2 < distancia_p1:
                vidas_p2 -= 1
                jugador_perdida = 2
            else:
                vidas_p1 -= 1
                jugador_perdida = 1

            # Generar partículas de explosión en caída
            for _ in range(30):
                particulas.append(Particula(pelota.x, pelota.y))

            pelotas.remove(pelota)  # Eliminar pelota caída

            if vidas_p1 <= 0 or (modo_multijugador and vidas_p2 <= 0):
                # Fin del juego, mostrar pantalla de Game Over
                pantalla.fill(NEGRO)
                mostrar_texto_centrado(pantalla, "¡Game Over!", ALTO // 2 - 40, fuente_grande)
                mostrar_texto_centrado(pantalla, f"Puntos Jugador 1: {puntos_p1}", ALTO // 2 + 10)
                if modo_multijugador:
                    mostrar_texto_centrado(pantalla, f"Puntos Jugador 2: {puntos_p2}", ALTO // 2 + 50)
                record = guardar_record(max(puntos_p1, puntos_p2))
                mostrar_texto_centrado(pantalla, f"Récord: {record}", ALTO // 2 + 90)
                pygame.display.flip()
                pygame.time.delay(4000)
                en_juego = False
                pelotas = []
                powerups = []
                particulas = []
                continue

            else:
                pelotas.append(Pelota())  # Añade una nueva pelota para seguir jugando

    # Mover power-ups
    for powerup in powerups[:]:
        powerup.mover()
        # Chequear colisión con barras
        if powerup.tocado_por_barra(barra1):
            # Aplicar powerup a barra1 o jugador1
            if powerup.tipo == 'barra_ancha':
                barra1.activar_powerup('barra_ancha')
            elif powerup.tipo == 'vida_extra':
                vidas_p1 += 1
            elif powerup.tipo == 'multiplicador':
                multiplicador_p1 = 2
                powerup_tiempo = pygame.time.get_ticks() + 10000  # Dura 10 segundos
            powerups.remove(powerup)

        elif modo_multijugador and powerup.tocado_por_barra(barra2):
            # Aplicar powerup a barra2 o jugador2
            if powerup.tipo == 'barra_ancha':
                barra2.activar_powerup('barra_ancha')
            elif powerup.tipo == 'vida_extra':
                vidas_p2 += 1
            elif powerup.tipo == 'multiplicador':
                multiplicador_p2 = 2
                powerup_tiempo = pygame.time.get_ticks() + 10000
            powerups.remove(powerup)

        elif powerup.y > ALTO:
            powerups.remove(powerup)  # Quita power-up que ya cayó

    # Quitar multiplicador si ya pasó tiempo
    if powerup_tiempo != 0 and pygame.time.get_ticks() > powerup_tiempo:
        multiplicador_p1 = 1
        multiplicador_p2 = 1
        powerup_tiempo = 0

    # Generar power-ups aleatoriamente (cada cierto tiempo)
    if random.randint(1, 1000) < 10 and len(powerups) < 3:
        powerups.append(PowerUp())

    # Mover y dibujar partículas
    for particula in particulas[:]:
        particula.mover()
        if particula.tiempo_vida <= 0:
            particulas.remove(particula)

    # DIBUJADO EN PANTALLA
    pantalla.fill(NEGRO)  # Fondo negro

    # Dibujar pelotas
    for pelota in pelotas:
        pelota.dibujar(pantalla)

    # Dibujar barras
    barra1.dibujar(pantalla)
    if modo_multijugador:
        barra2.dibujar(pantalla)

    # Dibujar power-ups
    for powerup in powerups:
        powerup.dibujar(pantalla)

    # Dibujar partículas
    for particula in particulas:
        particula.dibujar(pantalla)

    # Mostrar puntos y vidas
    texto_p1 = fuente.render(f"Puntos P1: {puntos_p1} x{multiplicador_p1}", True, BLANCO)
    texto_v1 = fuente.render(f"Vidas: {vidas_p1}", True, BLANCO)
    pantalla.blit(texto_p1, (10, 10))
    pantalla.blit(texto_v1, (10, 40))
    dibujar_vidas(pantalla, vidas_p1, 10, 70)

    if modo_multijugador:
        texto_p2 = fuente.render(f"Puntos P2: {puntos_p2} x{multiplicador_p2}", True, BLANCO)
        texto_v2 = fuente.render(f"Vidas: {vidas_p2}", True, BLANCO)
        pantalla.blit(texto_p2, (ANCHO - 200, 10))
        pantalla.blit(texto_v2, (ANCHO - 200, 40))
        dibujar_vidas(pantalla, vidas_p2, ANCHO - 200, 70)

    # Mostrar nivel
    texto_nivel = fuente.render(f"Nivel: {nivel}", True, BLANCO)
    pantalla.blit(texto_nivel, ((ANCHO - texto_nivel.get_width()) // 2, 10))

    pygame.display.flip()  # Actualiza pantalla
    reloj.tick(FPS)        # Controla FPS




