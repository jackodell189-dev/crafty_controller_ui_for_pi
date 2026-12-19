import pygame
import ui
import server_manager

MC_VERSION = '26.4'
servers = []

pygame.init()
screen = pygame.display.set_mode((480, 320))
pygame.display.set_caption('Pi_Controller')
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 28)
title_font = pygame.font.SysFont(None, 24)
option_font = pygame.font.SysFont(None, 24)

current_screen = 'home'
selected_type = None
selected_server = None
error_message = ''
server_name = 'Server 1'
name_editing = True

back_rect = pygame.Rect(8, 240, 76, 50)
button_rect = pygame.Rect(140, 130, 200, 60)
servers_rect = pygame.Rect(140, 210, 200, 60)

create_rect = pygame.Rect(396, 262, 76, 50)
create_back_rect = pygame.Rect(8, 262, 76, 50)
name_rect = pygame.Rect(90, 42, 300, 38)
vanilla_rect = pygame.Rect(8, 218, 150, 42)
paper_rect = pygame.Rect(165, 218, 150, 42)
fabric_rect = pygame.Rect(322, 218, 150, 42)

start_rect = pygame.Rect(140, 150, 200, 50)
stop_rect = pygame.Rect(140, 215, 200, 50)
delete_rect = pygame.Rect(396, 240, 76, 50)


VISIBLE_ROWS = 4
scroll_offset = 0
drag_start_y = None
drag_start_offset = 0
dragged_list = False

KEYBOARD_ROWS = (
    ('QWERTYUIOP',),
    ('ASDFGHJKL',),
    ('ZXCVBNM',),
)


def add_name_character(character):
    global server_name
    if len(server_name) < 24 and character.isprintable():
        server_name += character


def keyboard_key_rects():
    rects = {}

    for row_index, row in enumerate(KEYBOARD_ROWS):
        letters = row[0]
        key_width = 38
        key_height = 30
        spacing = 5
        row_width = len(letters) * key_width + (len(letters) - 1) * spacing
        left = (480 - row_width) // 2
        y = 82 + row_index * 34
        for key_index, letter in enumerate(letters):
            rects[letter] = pygame.Rect(
                left + key_index * (key_width + spacing), y, key_width, key_height
            )

    rects['BACK'] = pygame.Rect(78, 184, 84, 30)
    rects['SPACE'] = pygame.Rect(167, 184, 246, 30)
    rects['DONE'] = pygame.Rect(418, 184, 54, 30)
    return rects


def server_row_rect(index):
    return pygame.Rect(90, 75 + index * 42, 300, 34)


def clamp_scroll():
    global scroll_offset
    max_offset = max(0, len(servers) - VISIBLE_ROWS)
    scroll_offset = max(0, min(scroll_offset, max_offset))


def refresh_servers(selected_id=None):
    global servers, selected_server, error_message

    try:
        servers = server_manager.list_servers()
        error_message = ''
    except Exception as error:
        servers = []
        selected_server = None
        error_message = str(error)[:42]
        clamp_scroll()
        return

    if selected_id is not None:
        selected_server = next(
            (server for server in servers if server.get('id') == selected_id), None
        )
    elif selected_server is not None:
        selected_server = next(
            (server for server in servers if server.get('id') == selected_server.get('id')),
            None,
        )

    clamp_scroll()


refresh_servers()

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if current_screen == 'create' and name_editing:
                if event.key == pygame.K_BACKSPACE:
                    server_name = server_name[:-1]
                elif event.key == pygame.K_SPACE:
                    add_name_character(' ')
                elif event.key == pygame.K_RETURN:
                    name_editing = False
                elif event.unicode and event.unicode.isprintable():
                    add_name_character(event.unicode)

        if event.type == pygame.TEXTINPUT:
            if current_screen == 'create' and name_editing:
                for character in event.text:
                    add_name_character(character)

        if event.type == pygame.MOUSEWHEEL and current_screen == 'server':
            scroll_offset -= event.y
            clamp_scroll()

        if event.type == pygame.MOUSEMOTION and current_screen == 'server':
            if drag_start_y is not None:
                drag_distance = event.pos[1] - drag_start_y
                if abs(drag_distance) > 8:
                    dragged_list = True
                scroll_offset = drag_start_offset - int(drag_distance / 42)
                clamp_scroll()

        if event.type == pygame.MOUSEBUTTONUP and current_screen == 'server':
            if drag_start_y is not None and not dragged_list:
                visible_servers = servers[scroll_offset:scroll_offset + VISIBLE_ROWS]
                for visible_index, server in enumerate(visible_servers):
                    if server_row_rect(visible_index).collidepoint(event.pos):
                        selected_server = server
                        current_screen = 'details'
                        break
            drag_start_y = None
            dragged_list = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if current_screen == 'home':
                if button_rect.collidepoint(event.pos):
                    selected_type = None
                    server_name = f'Server {len(servers) + 1}'
                    name_editing = True
                    current_screen = 'create'
                elif servers_rect.collidepoint(event.pos):
                    refresh_servers()
                    selected_server = None
                    scroll_offset = 0
                    current_screen = 'server'

            elif current_screen == 'create':
                if create_back_rect.collidepoint(event.pos):
                    current_screen = 'home'
                elif name_rect.collidepoint(event.pos):
                    name_editing = True
                elif name_editing:
                    key_rects = keyboard_key_rects()
                    for label, key_rect in key_rects.items():
                        if key_rect.collidepoint(event.pos):
                            if label == 'BACK':
                                server_name = server_name[:-1]
                            elif label == 'SPACE':
                                add_name_character(' ')
                            elif label == 'DONE':
                                name_editing = False
                            else:
                                add_name_character(label)
                elif vanilla_rect.collidepoint(event.pos):
                    selected_type = 'Vanilla'
                elif fabric_rect.collidepoint(event.pos):
                    selected_type = 'Fabric'
                elif paper_rect.collidepoint(event.pos):
                    selected_type = 'Paper'
                elif create_rect.collidepoint(event.pos):
                    if selected_type is not None:
                        try:
                            new_server = server_manager.create_server(
                                server_name.strip() or f'Server {len(servers) + 1}',
                                selected_type,
                                version=MC_VERSION,
                            )
                            refresh_servers()
                            selected_server = None
                            selected_type = None
                            current_screen = 'server'
                        except Exception as error:
                            error_message = str(error)[:42]

            elif current_screen == 'server':
                if back_rect.collidepoint(event.pos):
                    current_screen = 'home'
                else:
                    drag_start_y = event.pos[1]
                    drag_start_offset = scroll_offset
                    dragged_list = False

            elif current_screen == 'details':
                if back_rect.collidepoint(event.pos):
                    selected_server = None
                    current_screen = 'server'
                elif selected_server is not None and start_rect.collidepoint(event.pos):
                    try:
                        server_manager.start_server(selected_server['id'])
                        refresh_servers(selected_server['id'])
                    except Exception as error:
                        error_message = str(error)[:42]
                elif selected_server is not None and stop_rect.collidepoint(event.pos):
                    try:
                        server_manager.stop_server(selected_server['id'])
                        refresh_servers(selected_server['id'])
                    except Exception as error:
                        error_message = str(error)[:42]
                elif selected_server is not None and delete_rect.collidepoint(event.pos):
                    try:
                        server_manager.delete_server(selected_server['id'])
                        selected_server = None
                        refresh_servers()
                        current_screen = 'server'
                    except Exception as error:
                        error_message = str(error)[:42]

    ui.draw_background(screen)

    if current_screen == 'home':
        ui.draw_button(screen, font, button_rect, 'Create Server')
        ui.draw_button(screen, font, servers_rect, 'My Servers')

    elif current_screen == 'create':
        ui.draw_button(screen, option_font, create_back_rect, 'Back')
        ui.draw_text(screen, title_font, 'Create Server', (240, 18))
        pygame.draw.rect(screen, (16, 16, 16), name_rect.inflate(4, 4))
        pygame.draw.rect(
            screen,
            (210, 210, 210) if name_editing else (150, 150, 150),
            name_rect,
        )
        ui.draw_text(screen, option_font, server_name or 'Tap to name server', name_rect.center)

        if name_editing:
            for label, key_rect in keyboard_key_rects().items():
                ui.draw_button(screen, option_font, key_rect, label)

        ui.draw_button(screen, option_font, vanilla_rect, 'Vanilla', selected_type == 'Vanilla')
        ui.draw_button(screen, option_font, paper_rect, 'Paper', selected_type == 'Paper')
        ui.draw_button(screen, option_font, fabric_rect, 'Fabric', selected_type == 'Fabric')
        ui.draw_button(screen, option_font, create_rect, 'Create')

    elif current_screen == 'server':
        ui.draw_button(screen, font, back_rect, 'Back')
        ui.draw_text(screen, font, 'My Servers', (240, 40))

        if len(servers) == 0:
            ui.draw_text(screen, font, 'No servers yet', (240, 120))
        else:
            visible_servers = servers[scroll_offset:scroll_offset + VISIBLE_ROWS]
            for visible_index, server in enumerate(visible_servers):
                ui.draw_button(
                    screen,
                    font,
                    server_row_rect(visible_index),
                    f"{server['name']} - {server['type']}",
                )
            if len(servers) > VISIBLE_ROWS:
                ui.draw_text(screen, font, 'Scroll', (430, 120))

    elif current_screen == 'details':
        ui.draw_button(screen, font, back_rect, 'Back')

        if selected_server is None:
            ui.draw_text(screen, font, 'No server selected', (240, 120))
        else:
            ui.draw_text(screen, font, selected_server['name'], (240, 40))
            ui.draw_text(screen, font, f"Type: {selected_server['type']}", (240, 75))
            ui.draw_text(screen, font, f"Status: {selected_server['status']}", (240, 100))
            ui.draw_text(
                screen, font, f"Join: {selected_server.get('join', 'unknown')}", (240, 125)
            )
            ui.draw_button(screen, font, start_rect, 'Start')
            ui.draw_button(screen, font, stop_rect, 'Stop')
            ui.draw_button(screen, font, delete_rect, 'Delete')

    if error_message:
        ui.draw_text(screen, font, error_message, (240, 305))

    pygame.display.flip()
    clock.tick(30)

pygame.quit()
