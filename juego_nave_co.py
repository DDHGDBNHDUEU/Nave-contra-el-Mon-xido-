import pygame
import random
import sys
import os

# --- Configuración general ---
ANCHO, ALTO = 800, 600
FPS = 60
COLOR_FONDO = (10, 10, 30)

# --- Rutas de imágenes (opcional) ---
RUTA_IMG = "img"
RUTA_NAVE = os.path.join(RUTA_IMG, "nave.png")
RUTA_GAS = os.path.join(RUTA_IMG, "gas.png")
RUTA_BALA = os.path.join(RUTA_IMG, "bala.png")
RUTA_FONDO = os.path.join(RUTA_IMG, "fondo.png")

# --- Función para cargar imágenes ---
def cargar_imagen(ruta, tamaño=None):
    try:
        if not os.path.exists(ruta):
            return None
        img = pygame.image.load(ruta).convert_alpha()
        if tamaño:
            img = pygame.transform.scale(img, tamaño)
        return img
    except Exception:
        return None

# --- Inicialización ---
pygame.init()
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("🚀 Nave contra el Monóxido de Carbono")
clock = pygame.time.Clock()

# --- Cargar imágenes (si existen) ---
fondo = cargar_imagen(RUTA_FONDO, (ANCHO, ALTO))
nave_img = cargar_imagen(RUTA_NAVE, (60, 60))
bala_img = cargar_imagen(RUTA_BALA, (10, 20))
gas_img = cargar_imagen(RUTA_GAS, (50, 50))

# --- Variables del juego ---
nave_x = ANCHO // 2 - 30
nave_y = ALTO - 80
vel_nave = 7

balas = []
vel_bala = -10

gases = []
vel_gas = 4
spawn_timer = 0

vidas = 3
puntaje = 0
game_over = False

# --- Función mostrar ---
def mostrar():
    if fondo:
        pantalla.blit(fondo, (0, 0))
    else:
        pantalla.fill(COLOR_FONDO)

    # Dibujar nave
    if nave_img:
        pantalla.blit(nave_img, (nave_x, nave_y))
    else:
        pygame.draw.polygon(pantalla, (0, 200, 255),
                            [(nave_x+30, nave_y), (nave_x, nave_y+60), (nave_x+60, nave_y+60)])

    # Dibujar balas
    for bx, by in balas:
        if bala_img:
            pantalla.blit(bala_img, (bx, by))
        else:
            pygame.draw.rect(pantalla, (255, 255, 0), (bx, by, 5, 15))

    # Dibujar gases
    for gx, gy in gases:
        if gas_img:
            pantalla.blit(gas_img, (gx, gy))
        else:
            pygame.draw.circle(pantalla, (200, 80, 80), (gx+25, gy+25), 25)
            pygame.draw.circle(pantalla, (240, 100, 100), (gx+15, gy+15), 20)

    # HUD
    fuente = pygame.font.SysFont("arial", 24)
    texto = fuente.render(f"Vidas: {vidas}   Puntos: {puntaje}", True, (255, 255, 255))
    pantalla.blit(texto, (10, 10))

    if game_over:
        fuente2 = pygame.font.SysFont("arial", 40)
        msg = "¡GAME OVER! Presioná ENTER para reiniciar."
        texto2 = fuente2.render(msg, True, (255, 255, 255))
        pantalla.blit(texto2, (ANCHO//2 - texto2.get_width()//2, ALTO//2 - 20))

# --- Bucle principal ---
ejecutando = True
while ejecutando:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            ejecutando = False

    teclas = pygame.key.get_pressed()

    if not game_over:
        # Movimiento de la nave
        if teclas[pygame.K_LEFT] and nave_x > 0:
            nave_x -= vel_nave
        if teclas[pygame.K_RIGHT] and nave_x < ANCHO - 60:
            nave_x += vel_nave

        # Disparo
        if teclas[pygame.K_SPACE]:
            if len(balas) < 5:  # limitar cantidad de balas
                balas.append([nave_x + 27, nave_y])

        # Mover balas
        nuevas_balas = []
        for bx, by in balas:
            by += vel_bala
            if by > 0:
                nuevas_balas.append([bx, by])
        balas = nuevas_balas

        # Generar gases cada cierto tiempo
        spawn_timer += 1
        if spawn_timer > 40:
            gases.append([random.randint(0, ANCHO - 50), -50])
            spawn_timer = 0

        # Mover gases
        nuevas_gases = []
        for gx, gy in gases:
            gy += vel_gas
            if gy < ALTO:
                nuevas_gases.append([gx, gy])
            else:
                vidas -= 1
            # Colisión con nave
            nave_rect = pygame.Rect(nave_x, nave_y, 60, 60)
            gas_rect = pygame.Rect(gx, gy, 50, 50)
            if nave_rect.colliderect(gas_rect):
                vidas -= 1
                continue
            # Colisión con balas
            golpeado = False
            for b in balas:
                bala_rect = pygame.Rect(b[0], b[1], 5, 15)
                if bala_rect.colliderect(gas_rect):
                    puntaje += 10
                    golpeado = True
                    break
            if not golpeado:
                nuevas_gases.append([gx, gy])
        gases = nuevas_gases

        # Fin del juego
        if vidas <= 0:
            game_over = True

    else:
        # Reiniciar juego con Enter
        if teclas[pygame.K_RETURN]:
            vidas = 3
            puntaje = 0
            gases = []
            balas = []
            nave_x = ANCHO // 2 - 30
            game_over = False

    mostrar()
    pygame.display.flip()

pygame.quit()
sys.exit()
