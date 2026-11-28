import pygame
import ui


pygame.init()
screen =  pygame.display.set_mode((480,320))
pygame.display.set_caption('Pi_Contoller')
clock=pygame.time.Clock()
font = pygame.font.SysFont(None, 28)



current_screen = 'home'

selected_type = None


back_rect = pygame.Rect(20,240,120,50)
button_rect = pygame.Rect(140,130,200,60)
servers_rect = pygame.Rect(140,210,200,60)

vanilla_rect = pygame.Rect(140,210,200,60)
paper_rect = pygame.Rect(140,130,200,60)
fabric_rect = pygame.Rect(140,50,200,60)

running = True
while  running:
    for event in pygame.event.get():
        if event.type==pygame.MOUSEBUTTONDOWN:
            if current_screen =='home':
                if button_rect.collidepoint(event.pos):
                    print('Created Server')
                    current_screen = 'create'
                if servers_rect.collidepoint(event.pos):
                    print('My Servers clicked')
                    current_screen = 'server'
                if back_rect.collidepoint(event.pos):
                    print('back button')
                    current_screen='home'

#Server Creation ui
            elif current_screen =='create':
                if back_rect.collidepoint(event.pos):
                    current_screen = 'home'
                if  vanilla_rect.collidepoint(event.pos):
                    print('Vanilla Server')
                    selected_type ='Vanilla'
                    
                if fabric_rect.collidepoint(event.pos):
                    print('Fabric Server')
                    selected_type = 'Fabric'

                if paper_rect.collidepoint(event.pos):
                    print('Paper Server')
                    selected_type = 'Paper'
                




            elif current_screen == 'server':
                if back_rect.collidepoint(event.pos):
                    current_screen = 'home'

            




        if event.type == pygame.QUIT:
            running = False
    screen.fill((32,32,32))




    if current_screen == 'home':
        ui.draw_button(screen,font,button_rect,'Create Server')
        ui.draw_button(screen,font, servers_rect,'My Servers')
    elif current_screen =='create':
        ui.draw_button(screen,font,back_rect,'Back')
        ui.draw_text(screen,font,'Create Server', (240,40))
        ui.draw_button(screen,font,vanilla_rect,'Vanilla', selected_type=='Vanilla')
        ui.draw_button(screen,font,paper_rect,'Paper', selected_type == 'Paper')
        ui.draw_button(screen,font,fabric_rect,'Fabric', selected_type == 'Fabric')
    elif current_screen =='server':
        ui.draw_button(screen,font,back_rect,'Back')
        ui.draw_text(screen,font,'My Servers',(240,40))



    pygame.display.flip()
    clock.tick(30)

pygame.quit()
