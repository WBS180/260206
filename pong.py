import pygame
import sys

# --- 1. 초기화 및 설정 ---
pygame.init()

WIDTH, HEIGHT = 1280, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pong - Custom Controls")

# 색상
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (100, 100, 100)
YELLOW = (255, 255, 0)
RED = (255, 50, 50)
CYAN = (0, 255, 255) # 키 입력 대기 색상

# 폰트
title_font = pygame.font.SysFont(None, 100)
menu_font = pygame.font.SysFont(None, 50) # 메뉴 항목이 많아져서 조금 줄임
score_font = pygame.font.SysFont(None, 80)
winner_font = pygame.font.SysFont(None, 120)

CLOCK = pygame.time.Clock()

# --- 게임 변수 ---
settings = {
    "paddle_speed": 10,
    "ball_speed": 7,
    "winning_score": 5
}

# ** 키 매핑 (기본값 설정) **
key_map = {
    "P1 Up": pygame.K_w,
    "P1 Down": pygame.K_s,
    "P2 Up": pygame.K_KP8,
    "P2 Down": pygame.K_KP2
}

game_state = "MENU" # MENU, SETTINGS, GAME, GAME_OVER

player1 = pygame.Rect(50, HEIGHT//2 - 60, 15, 120)
player2 = pygame.Rect(WIDTH - 65, HEIGHT//2 - 60, 15, 120)
ball = pygame.Rect(WIDTH//2 - 15, HEIGHT//2 - 15, 30, 30)

current_ball_speed_x = settings["ball_speed"]
current_ball_speed_y = settings["ball_speed"]
score1, score2 = 0, 0
winner_text = ""

menu_items = ["Start Game", "Settings", "Quit"]
menu_index = 0

# 설정 메뉴 항목들 (키 설정 포함)
settings_items = [
    "Paddle Speed", 
    "Ball Speed", 
    "Winning Score",
    "P1 Up Key",    # 3번 인덱스
    "P1 Down Key",  # 4번 인덱스
    "P2 Up Key",    # 5번 인덱스
    "P2 Down Key",  # 6번 인덱스
    "Back"          # 7번 인덱스
]
settings_index = 0
waiting_for_key = False # 키 입력을 기다리는 중인지 확인하는 플래그

# --- 함수 ---
def reset_game():
    global score1, score2
    score1 = 0
    score2 = 0
    reset_ball()

def reset_ball():
    global current_ball_speed_x, current_ball_speed_y
    ball.center = (WIDTH//2, HEIGHT//2)
    direction_x = 1 if current_ball_speed_x > 0 else -1
    current_ball_speed_x = settings["ball_speed"] * -direction_x
    current_ball_speed_y = settings["ball_speed"]

def draw_text_centered(text, font, color, y_offset):
    surf = font.render(text, True, color)
    rect = surf.get_rect(center=(WIDTH//2, HEIGHT//2 + y_offset))
    screen.blit(surf, rect)

# --- 2. 메인 루프 ---
while True:
    screen.fill(BLACK)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
            
        if event.type == pygame.KEYDOWN:
            # === [상태 1] 키 변경 대기 모드 (가장 우선순위 높음) ===
            if waiting_for_key:
                # ESC키는 취소 기능으로 사용
                if event.key == pygame.K_ESCAPE:
                    waiting_for_key = False
                else:
                    # 선택된 항목에 따라 키 변경
                    if settings_index == 3: key_map["P1 Up"] = event.key
                    elif settings_index == 4: key_map["P1 Down"] = event.key
                    elif settings_index == 5: key_map["P2 Up"] = event.key
                    elif settings_index == 6: key_map["P2 Down"] = event.key
                    waiting_for_key = False # 대기 모드 해제

            # === [상태 2] 메인 메뉴 ===
            elif game_state == "MENU":
                if event.key == pygame.K_UP:
                    menu_index = (menu_index - 1) % len(menu_items)
                elif event.key == pygame.K_DOWN:
                    menu_index = (menu_index + 1) % len(menu_items)
                elif event.key == pygame.K_RETURN:
                    if menu_index == 0:
                        game_state = "GAME"
                        reset_game()
                    elif menu_index == 1:
                        game_state = "SETTINGS"
                    elif menu_index == 2:
                        pygame.quit()
                        sys.exit()

            # === [상태 3] 설정 메뉴 ===
            elif game_state == "SETTINGS":
                if event.key == pygame.K_ESCAPE:
                    game_state = "MENU"
                    settings_index = 0

                elif event.key == pygame.K_UP:
                    settings_index = (settings_index - 1) % len(settings_items)
                elif event.key == pygame.K_DOWN:
                    settings_index = (settings_index + 1) % len(settings_items)
                
                # 값 조절 (속도 및 점수)
                elif event.key == pygame.K_LEFT:
                    if settings_index == 0: settings["paddle_speed"] = max(5, settings["paddle_speed"] - 1)
                    elif settings_index == 1: settings["ball_speed"] = max(3, settings["ball_speed"] - 1)
                    elif settings_index == 2: settings["winning_score"] = max(1, settings["winning_score"] - 1)

                elif event.key == pygame.K_RIGHT:
                    if settings_index == 0: settings["paddle_speed"] = min(25, settings["paddle_speed"] + 1)
                    elif settings_index == 1: settings["ball_speed"] = min(20, settings["ball_speed"] + 1)
                    elif settings_index == 2: settings["winning_score"] = min(20, settings["winning_score"] + 1)
                
                # 엔터키 (키 설정 진입 또는 뒤로가기)
                elif event.key == pygame.K_RETURN:
                    if 3 <= settings_index <= 6: # 키 설정 항목들
                        waiting_for_key = True
                    elif settings_index == 7: # Back
                        game_state = "MENU"

            # === [상태 4] 게임 중 ===
            elif game_state == "GAME":
                if event.key == pygame.K_ESCAPE:
                    game_state = "MENU"

            # === [상태 5] 게임 오버 ===
            elif game_state == "GAME_OVER":
                if event.key == pygame.K_RETURN:
                    game_state = "MENU"

    # --- 화면 그리기 ---
    
    if game_state == "MENU":
        draw_text_centered("PONG GAME", title_font, WHITE, -150)
        for i, item in enumerate(menu_items):
            color = YELLOW if i == menu_index else GRAY
            draw_text_centered(item, menu_font, color, i * 70)
            
    elif game_state == "SETTINGS":
        draw_text_centered("SETTINGS", title_font, WHITE, -180)
        
        # 현재 키 이름을 사람이 읽기 쉽게 변환
        p1_up_name = pygame.key.name(key_map["P1 Up"]).upper()
        p1_down_name = pygame.key.name(key_map["P1 Down"]).upper()
        p2_up_name = pygame.key.name(key_map["P2 Up"]).upper()
        p2_down_name = pygame.key.name(key_map["P2 Down"]).upper()

        # 표시할 텍스트 구성
        # 만약 키 입력 대기중이라면 해당 항목을 "PRESS KEY..."로 표시
        t_p1_up = "PRESS KEY..." if waiting_for_key and settings_index == 3 else f"P1 Up Key: [ {p1_up_name} ]"
        t_p1_down = "PRESS KEY..." if waiting_for_key and settings_index == 4 else f"P1 Down Key: [ {p1_down_name} ]"
        t_p2_up = "PRESS KEY..." if waiting_for_key and settings_index == 5 else f"P2 Up Key: [ {p2_up_name} ]"
        t_p2_down = "PRESS KEY..." if waiting_for_key and settings_index == 6 else f"P2 Down Key: [ {p2_down_name} ]"

        items_display = [
            f"Paddle Speed: < {settings['paddle_speed']} >",
            f"Ball Speed: < {settings['ball_speed']} >",
            f"Winning Score: < {settings['winning_score']} >",
            t_p1_up,
            t_p1_down,
            t_p2_up,
            t_p2_down,
            "Back"
        ]
        
        start_y = -80
        for i, text in enumerate(items_display):
            if waiting_for_key and i == settings_index:
                color = CYAN # 입력 대기 중일 때 색상 변경
            else:
                color = YELLOW if i == settings_index else GRAY
            draw_text_centered(text, menu_font, color, start_y + (i * 50))

    elif game_state == "GAME":
        keys = pygame.key.get_pressed()
        speed = settings["paddle_speed"]
        
        # *** 변경된 키 매핑 적용 ***
        if keys[key_map["P1 Up"]] and player1.top > 0: player1.y -= speed
        if keys[key_map["P1 Down"]] and player1.bottom < HEIGHT: player1.y += speed
        if keys[key_map["P2 Up"]] and player2.top > 0: player2.y -= speed
        if keys[key_map["P2 Down"]] and player2.bottom < HEIGHT: player2.y += speed

        # 물리 로직 (이하 동일)
        ball.x += current_ball_speed_x
        ball.y += current_ball_speed_y

        if ball.top <= 0 or ball.bottom >= HEIGHT:
            current_ball_speed_y *= -1
        if ball.colliderect(player1) or ball.colliderect(player2):
            current_ball_speed_x *= -1

        if ball.left <= 0:
            score2 += 1
            reset_ball()
        if ball.right >= WIDTH:
            score1 += 1
            reset_ball()

        target = settings["winning_score"]
        if score1 >= target:
            winner_text = "PLAYER 1 WINS!"
            game_state = "GAME_OVER"
        elif score2 >= target:
            winner_text = "PLAYER 2 WINS!"
            game_state = "GAME_OVER"

        # 그리기
        pygame.draw.rect(screen, WHITE, player1)
        pygame.draw.rect(screen, WHITE, player2)
        pygame.draw.ellipse(screen, WHITE, ball)
        pygame.draw.aaline(screen, GRAY, (WIDTH//2, 0), (WIDTH//2, HEIGHT))
        
        s1 = score_font.render(str(score1), True, WHITE)
        s2 = score_font.render(str(score2), True, WHITE)
        screen.blit(s1, (WIDTH//2 - 100, 30))
        screen.blit(s2, (WIDTH//2 + 60, 30))
        
        target_surf = menu_font.render(f"Target: {target}", True, GRAY)
        screen.blit(target_surf, (WIDTH//2 - 70, HEIGHT - 50))

    elif game_state == "GAME_OVER":
        draw_text_centered(winner_text, winner_font, RED, -50)
        draw_text_centered("Press Enter to Menu", menu_font, WHITE, 50)

    pygame.display.flip()
    CLOCK.tick(60)