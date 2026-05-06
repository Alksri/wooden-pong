import pygame
import sys
import asyncio
import os

# Initialize Pygame and Mixer
pygame.init()
pygame.font.init()
pygame.mixer.init() # Initialize the audio system

# Setup Display Constants
WIDTH, HEIGHT = 900, 600
FLOOR_BASE = (160, 82, 45)
FLOOR_LINE = (110, 38, 14)
PADDLE_WOOD = (222, 184, 135)
PADDLE_EDGE = (139, 69, 19)
BALL_BASE = (205, 133, 63)
BALL_HIGHLIGHT = (244, 164, 96)
SHADOW_COLOR = (50, 20, 0, 100)
TEXT_COLOR = (255, 235, 205)

PADDLE_WIDTH, PADDLE_HEIGHT = 18, 100
BALL_RADIUS = 12

# Load Sounds (with safety check so the game doesn't crash if missing)
try:
    hit_sound = pygame.mixer.Sound("hit.ogg")
    miss_sound = pygame.mixer.Sound("miss.ogg")
except Exception as e:
    print("Audio files not found. Game will run silently.")
    hit_sound = None
    miss_sound = None

def play_sfx(sound):
    """Helper function to play sounds safely"""
    if sound is not None:
        sound.play()

def draw_wooden_floor(surface):
    """Draws a procedural hardwood floor pattern."""
    surface.fill(FLOOR_BASE)
    plank_width = 60
    plank_length = 150
    
    for x in range(0, WIDTH, plank_width):
        pygame.draw.line(surface, FLOOR_LINE, (x, 0), (x, HEIGHT), 2)
        
    for x in range(0, WIDTH, plank_width):
        offset = (x // plank_width % 2) * (plank_length // 2)
        for y in range(offset, HEIGHT, plank_length):
            pygame.draw.line(surface, FLOOR_LINE, (x, y), (x + plank_width, y), 2)

def draw_shadow(surface, rect_or_pos, is_circle=False, radius=0):
    """Draws a drop shadow to make wooden elements pop off the floor."""
    shadow_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    if is_circle:
        pygame.draw.circle(shadow_surface, SHADOW_COLOR, (rect_or_pos[0] + 5, rect_or_pos[1] + 5), radius)
    else:
        shadow_rect = pygame.Rect(rect_or_pos.x + 5, rect_or_pos.y + 5, rect_or_pos.width, rect_or_pos.height)
        pygame.draw.rect(shadow_surface, SHADOW_COLOR, shadow_rect, border_radius=3)
    surface.blit(shadow_surface, (0, 0))

async def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Wooden Pong - Web Edition")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("impact", 60)

    # --- PERFORMANCE FIX: PRE-RENDER THE BACKGROUND ---
    # We draw the background once here, instead of every frame in the loop!
    bg_surface = pygame.Surface((WIDTH, HEIGHT))
    draw_wooden_floor(bg_surface)
    for y in range(0, HEIGHT, 30):
        pygame.draw.rect(bg_surface, (200, 200, 200), (WIDTH//2 - 2, y, 4, 15))

    # Variables
    left_score, right_score = 0, 0
    left_paddle = pygame.Rect(30, HEIGHT//2 - PADDLE_HEIGHT//2, PADDLE_WIDTH, PADDLE_HEIGHT)
    right_paddle = pygame.Rect(WIDTH - 30 - PADDLE_WIDTH, HEIGHT//2 - PADDLE_HEIGHT//2, PADDLE_WIDTH, PADDLE_HEIGHT)
    ball = pygame.Rect(WIDTH//2 - BALL_RADIUS, HEIGHT//2 - BALL_RADIUS, BALL_RADIUS*2, BALL_RADIUS*2)

    left_speed, right_speed = 0, 0
    paddle_speed = 7
    ball_speed_x, ball_speed_y = 5, 5

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w: left_speed = -paddle_speed
                if event.key == pygame.K_s: left_speed = paddle_speed
                if event.key == pygame.K_UP: right_speed = -paddle_speed
                if event.key == pygame.K_DOWN: right_speed = paddle_speed
            
            if event.type == pygame.KEYUP:
                if event.key in (pygame.K_w, pygame.K_s): left_speed = 0
                if event.key in (pygame.K_UP, pygame.K_DOWN): right_speed = 0

        # Move paddles
        left_paddle.y += left_speed
        right_paddle.y += right_speed
        left_paddle.clamp_ip(screen.get_rect())
        right_paddle.clamp_ip(screen.get_rect())

        # Move ball
        ball.x += ball_speed_x
        ball.y += ball_speed_y

        # Top and Bottom Wall Collision
        if ball.top <= 0 or ball.bottom >= HEIGHT:
            ball_speed_y *= -1
            play_sfx(hit_sound) # Sound for wall bounce

        # Paddle Collision
        if ball.colliderect(left_paddle) and ball_speed_x < 0:
            ball_speed_x *= -1.05 
            play_sfx(hit_sound) # Sound for paddle hit
        elif ball.colliderect(right_paddle) and ball_speed_x > 0:
            ball_speed_x *= -1.05 
            play_sfx(hit_sound) # Sound for paddle hit
            
        # Scoring Logic
        if ball.left <= 0:
            right_score += 1
            play_sfx(miss_sound) # Sound for miss
            ball.center = (WIDTH//2, HEIGHT//2)
            ball_speed_x = 5
            ball_speed_y = 5 if ball_speed_y > 0 else -5
            
        elif ball.right >= WIDTH:
            left_score += 1
            play_sfx(miss_sound) # Sound for miss
            ball.center = (WIDTH//2, HEIGHT//2)
            ball_speed_x = -5
            ball_speed_y = 5 if ball_speed_y > 0 else -5

        # --- DRAWING ---
        
        # 1. Blit the pre-rendered background instantly
        screen.blit(bg_surface, (0, 0))

        # 2. Draw Scores
        score_text = font.render(f"{left_score}    {right_score}", True, TEXT_COLOR)
        shadow_text = font.render(f"{left_score}    {right_score}", True, (50, 25, 0))
        screen.blit(shadow_text, (WIDTH//2 - score_text.get_width()//2 + 3, 23))
        screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, 20))

        # 3. Draw Shadows
        draw_shadow(screen, left_paddle)
        draw_shadow(screen, right_paddle)
        draw_shadow(screen, ball.center, is_circle=True, radius=BALL_RADIUS)

        # 4. Draw Paddles
        pygame.draw.rect(screen, PADDLE_WOOD, left_paddle, border_radius=3)
        pygame.draw.rect(screen, PADDLE_EDGE, left_paddle, width=3, border_radius=3)
        pygame.draw.rect(screen, PADDLE_WOOD, right_paddle, border_radius=3)
        pygame.draw.rect(screen, PADDLE_EDGE, right_paddle, width=3, border_radius=3)

        # 5. Draw Ball
        pygame.draw.circle(screen, BALL_BASE, ball.center, BALL_RADIUS)
        pygame.draw.circle(screen, BALL_HIGHLIGHT, (ball.centerx - 3, ball.centery - 3), BALL_RADIUS - 4)
        pygame.draw.circle(screen, PADDLE_EDGE, ball.center, BALL_RADIUS, width=2)

        pygame.display.flip()
        clock.tick(60)
        
        await asyncio.sleep(0) 

if __name__ == "__main__":
    asyncio.run(main())