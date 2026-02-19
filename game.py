import pygame
import random

# --- KONFIGURASI DASAR ---
WIDTH, HEIGHT = 800, 600
FPS = 60
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 50, 255)
YELLOW = (255, 215, 0)
GRAY = (50, 50, 50)

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Py Hunter: Level Up!")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 24)
        self.title_font = pygame.font.SysFont("Arial", 64, bold=True)
        
        self.state = "MENU" # MENU, PLAYING, CREDITS, SETTINGS
        self.level = 1
        self.reset_game()

    def reset_game(self):
        """Inisialisasi ulang karakter dan musuh saat ganti level atau mati"""
        self.player = Player()
        # Jumlah musuh bertambah sesuai level
        self.enemies = [Enemy(self.level) for _ in range(self.level + 1)]
        self.bullets = []

    def draw_text(self, text, font, color, x, y):
        img = font.render(text, True, color)
        self.screen.blit(img, (x, y))

    def run(self):
        running = True
        while running:
            self.clock.tick(FPS)
            
            # --- INPUT HANDLER ---
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    running = False
                
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = pygame.mouse.get_pos()
                    if self.state == "MENU":
                        if 300 < mx < 500 and 250 < my < 300: self.state = "PLAYING"
                        if 300 < mx < 500 and 320 < my < 370: self.state = "SETTINGS"
                        if 300 < mx < 500 and 390 < my < 440: self.state = "CREDITS"
                    elif self.state in ["SETTINGS", "CREDITS"]:
                        self.state = "MENU"

            # --- LOGIKA GAME ---
            if self.state == "PLAYING":
                self.player.update()
                
                # Player Attack (Space)
                keys = pygame.key.get_pressed()
                if keys[pygame.K_SPACE]:
                    self.player.attack(self.bullets)

                for b in self.bullets[:]:
                    b.update()
                    if b.x > WIDTH or b.x < 0: self.bullets.remove(b)

                for e in self.enemies[:]:
                    e.update(self.player.pos)
                    # Cek Tabrakan Peluru -> Musuh
                    for b in self.bullets[:]:
                        if e.rect.colliderect(pygame.Rect(b.x, b.y, 10, 10)):
                            e.hp -= 20
                            if b in self.bullets: self.bullets.remove(b)
                    
                    # Musuh Mati
                    if e.hp <= 0:
                        self.enemies.remove(e)
                    
                    # Cek Tabrakan Musuh -> Player
                    if e.rect.colliderect(self.player.rect):
                        self.player.hp -= 0.5 # Damage berkelanjutan

                # Menang Level?
                if not self.enemies:
                    self.level += 1
                    self.reset_game()
                
                # Kalah?
                if self.player.hp <= 0:
                    self.level = 1
                    self.state = "MENU"
                    self.reset_game()

            # --- GAMBAR KE LAYAR ---
            self.screen.fill(BLACK)
            
            if self.state == "MENU":
                self.draw_text("Py Hunter", self.title_font, GREEN, 150, 100)
                # Buttons
                pygame.draw.rect(self.screen, GRAY, (300, 250, 200, 50))
                self.draw_text("START", self.font, WHITE, 365, 260)
                pygame.draw.rect(self.screen, GRAY, (300, 320, 200, 50))
                self.draw_text("SETTINGS", self.font, WHITE, 350, 330)
                pygame.draw.rect(self.screen, GRAY, (300, 390, 200, 50))
                self.draw_text("CREDITS", self.font, WHITE, 355, 400)

            elif self.state == "PLAYING":
                self.player.draw(self.screen)
                for e in self.enemies: e.draw(self.screen)
                for b in self.bullets: pygame.draw.circle(self.screen, YELLOW, (int(b.x), int(b.y)), 5)
                
                # UI HUD
                pygame.draw.rect(self.screen, RED, (20, 20, 200, 20))
                pygame.draw.rect(self.screen, GREEN, (20, 20, self.player.hp * 2, 20))
                self.draw_text(f"Level: {self.level}", self.font, WHITE, 20, 50)
                self.draw_text("WASD to Move - SPACE to Shoot", self.font, WHITE, 20, 550)

            elif self.state == "CREDITS":
                self.draw_text("Created by: Andi Skylizer", self.font, WHITE, 250, 300)
                self.draw_text("Click anywhere to Back", self.font, GREEN, 300, 400)

            elif self.state == "SETTINGS":
                self.draw_text("Difficulty: Scales with Level", self.font, WHITE, 250, 300)
                self.draw_text("Click anywhere to Back", self.font, GREEN, 300, 400)

            pygame.display.flip()

        pygame.quit()

class Player:
    def __init__(self):
        self.pos = [100, 300]
        self.hp = 100
        self.speed = 5
        self.rect = pygame.Rect(self.pos[0], self.pos[1], 40, 40)
        self.anim_offset = 0 # Untuk efek "bernapas"

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_a]: self.pos[0] -= self.speed
        if keys[pygame.K_d]: self.pos[0] += self.speed
        if keys[pygame.K_w]: self.pos[1] -= self.speed
        if keys[pygame.K_s]: self.pos[1] += self.speed
        self.rect.topleft = self.pos
        
        # Animasi Sederhana (Styling Geometri)
        import math
        self.anim_offset = math.sin(pygame.time.get_ticks() * 0.01) * 5

    def draw(self, surf):
        # Gambar badan
        pygame.draw.rect(surf, BLUE, (self.pos[0], self.pos[1] + self.anim_offset, 40, 40), border_radius=5)
        # Gambar mata (biar kelihatan arah depan)
        pygame.draw.rect(surf, WHITE, (self.pos[0]+25, self.pos[1]+10 + self.anim_offset, 10, 10))

    def attack(self, bullets):
        if len(bullets) < 5: # Limit peluru di layar
            bullets.append(Bullet(self.pos[0] + 40, self.pos[1] + 20))

class Enemy:
    def __init__(self, level):
        self.x = random.randint(500, 750)
        self.y = random.randint(50, 550)
        self.hp = 40 + (level * 10)
        self.speed = 1 + (level * 0.2)
        self.rect = pygame.Rect(self.x, self.y, 40, 40)

    def update(self, player_pos):
        # AI Sederhana: Mengejar Player
        if self.x > player_pos[0]: self.x -= self.speed
        else: self.x += self.speed
        if self.y > player_pos[1]: self.y -= self.speed
        else: self.y += self.speed
        self.rect.topleft = (self.x, self.y)

    def draw(self, surf):
        pygame.draw.rect(surf, RED, self.rect, border_radius=8)
        # Gambar bar HP kecil di atas musuh
        pygame.draw.rect(surf, GRAY, (self.x, self.y - 10, 40, 5))
        pygame.draw.rect(surf, GREEN, (self.x, self.y - 10, self.hp // 2, 5))

class Bullet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 10

    def update(self):
        self.x += self.speed

if __name__ == "__main__":
    Game().run()