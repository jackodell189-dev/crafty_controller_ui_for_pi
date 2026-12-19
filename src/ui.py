import pygame


def draw_background(screen):
    width, height = screen.get_size()

    # Sky and distant hills.
    pygame.draw.rect(screen, (113, 178, 224), (0, 0, width, height))
    draw_moving_clouds(screen)
    pygame.draw.rect(screen, (88, 145, 89), (0, 168, width, height - 168))

    # Distant blocky hills.
    hill_color = (63, 112, 73)
    pygame.draw.polygon(
        screen,
        hill_color,
        [(0, 168), (0, 135), (38, 135), (38, 118), (78, 118),
         (78, 145), (118, 145), (118, 128), (158, 128),
         (158, 155), (205, 155), (205, 132), (248, 132),
         (248, 150), (300, 150), (300, 120), (348, 120),
         (348, 145), (400, 145), (400, 126), (448, 126),
         (448, 150), (480, 150), (480, 168)],
    )

    # Pixel grass texture.
    grass_colors = ((92, 154, 63), (76, 137, 52), (118, 168, 74))
    for y in range(168, height, 8):
        for x in range((y // 8) % 2 * 4, width, 8):
            color = grass_colors[(x * 3 + y) // 8 % len(grass_colors)]
            pygame.draw.rect(screen, color, (x, y, 5, 5))

    # Dirt and exposed soil along the bottom.
    pygame.draw.rect(screen, (112, 77, 48), (0, 252, width, height - 252))
    for y in range(256, height, 12):
        for x in range((y // 12) % 2 * 6, width, 12):
            dirt = (133, 91, 54) if (x + y) % 24 == 0 else (91, 61, 38)
            pygame.draw.rect(screen, dirt, (x + 2, y + 3, 7, 5))

    # Blocky oak trees rooted at the grassline.
    draw_tree(screen, 18, 168, 1)
    draw_tree(screen, 412, 168, 1)
    draw_tree(screen, 448, 168, 0.75)


def draw_moving_clouds(screen):
    width = screen.get_width()
    elapsed = pygame.time.get_ticks()

    clouds = (
        (20 + ((elapsed // 45) % (width + 180)) - 90, 42, 1.0),
        (190 + ((elapsed // 65) % (width + 220)) - 110, 24, 0.75),
        (350 + ((elapsed // 55) % (width + 160)) - 80, 74, 0.55),
    )

    for base_x, base_y, scale in clouds:
        cloud_x = int(base_x)
        cloud_y = int(base_y)
        block = max(8, int(12 * scale))
        shadow = (205, 211, 211)
        white = (248, 248, 248)

        pygame.draw.rect(screen, shadow, (cloud_x, cloud_y + block, block * 5, block))
        pygame.draw.rect(screen, white, (cloud_x + block, cloud_y, block * 3, block))
        pygame.draw.rect(screen, white, (cloud_x - block, cloud_y + block, block * 5, block))
        pygame.draw.rect(screen, white, (cloud_x + block * 2, cloud_y - block, block * 2, block))


def draw_tree(screen, base_x, ground_y, scale):
    trunk_width = max(8, int(12 * scale))
    trunk_height = int(58 * scale)
    trunk_x = base_x
    trunk_top = ground_y - trunk_height

    pygame.draw.rect(
        screen,
        (91, 58, 31),
        (trunk_x, trunk_top + int(18 * scale), trunk_width, trunk_height - int(18 * scale)),
    )
    pygame.draw.rect(
        screen,
        (118, 76, 39),
        (trunk_x + 3, trunk_top + int(22 * scale), max(3, trunk_width - 7), trunk_height - int(24 * scale)),
    )

    leaf_color = (43, 103, 45)
    leaf_light = (66, 126, 54)
    leaf_dark = (31, 82, 38)

    if scale >= 1:
        canopy = (
            (trunk_x - 18, trunk_top + 8, 48, 20),
            (trunk_x - 10, trunk_top - 9, 36, 28),
            (trunk_x - 26, trunk_top + 20, 62, 18),
        )
    else:
        canopy = (
            (trunk_x - 12, trunk_top + 7, 36, 16),
            (trunk_x - 6, trunk_top - 7, 28, 22),
            (trunk_x - 17, trunk_top + 17, 44, 14),
        )

    for index, canopy_rect in enumerate(canopy):
        pygame.draw.rect(screen, leaf_dark, canopy_rect)
        inset = pygame.Rect(canopy_rect).inflate(-8, -8)
        pygame.draw.rect(screen, leaf_color, inset)
        pygame.draw.rect(screen, leaf_light, (inset.left + 4, inset.top + 2, 8, 6))
        if index == 1:
            pygame.draw.rect(screen, leaf_light, (inset.right - 10, inset.bottom - 7, 7, 5))


def draw_button(screen, font, rect, label, selected=False):
    # Minecraft-style stone button: thick black outline and evenly spaced stone texture.
    outer = rect.inflate(4, 4)
    pygame.draw.rect(screen, (16, 16, 16), outer)
    pygame.draw.rect(screen, (48, 48, 48), rect)

    if selected:
        fill = (89, 125, 62)
        highlight = (139, 170, 91)
        shadow = (45, 78, 38)
    else:
        fill = (132, 132, 132)
        highlight = (188, 188, 188)
        shadow = (72, 72, 72)

    pygame.draw.rect(screen, fill, rect.inflate(-4, -4))

    # Regular 10-pixel stone grid makes the texture consistent across every button.
    texture_rect = rect.inflate(-4, -4)
    texture_colors = (highlight, shadow, (104, 104, 104), (118, 118, 118))
    row = 0
    y = texture_rect.top + 3
    while y < texture_rect.bottom - 3:
        col = 0
        x = texture_rect.left + 3
        while x < texture_rect.right - 3:
            color = texture_colors[(row * 3 + col) % len(texture_colors)]
            pygame.draw.rect(screen, color, (x, y, 5, 4))
            x += 10
            col += 1
        y += 10
        row += 1

    inner = rect.inflate(-4, -4)
    pygame.draw.line(screen, highlight, inner.topleft, inner.topright, 2)
    pygame.draw.line(screen, highlight, inner.topleft, inner.bottomleft, 2)
    pygame.draw.line(screen, shadow, inner.bottomleft, inner.bottomright, 2)
    pygame.draw.line(screen, shadow, inner.topright, inner.bottomright, 2)

    pygame.draw.rect(screen, (224, 224, 224), rect, 1)

    text = font.render(label, True, (255, 255, 255))
    text_shadow = font.render(label, True, (35, 35, 35))
    text_rect = text.get_rect(center=(rect.centerx + 1, rect.centery + 2))
    shadow_rect = text_shadow.get_rect(center=(rect.centerx + 3, rect.centery + 4))
    screen.blit(text_shadow, shadow_rect)
    screen.blit(text, text_rect)


def draw_text(screen, font, label, center):
    text = font.render(label, True, (255, 255, 255))
    text_shadow = font.render(label, True, (24, 24, 24))
    text_rect = text.get_rect(center=center)
    shadow_rect = text_shadow.get_rect(center=(center[0] + 2, center[1] + 2))
    screen.blit(text_shadow, shadow_rect)
    screen.blit(text, text_rect)