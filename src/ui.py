import pygame

def draw_button(screen,font,rect,label,selected = False):
    fill = (70,120,70) if selected else (86,86,86)
    pygame.draw.rect(screen,(86,86,86),rect)
    pygame.draw.rect(screen, (255,255,255),rect,2)
    text = font.render(label,True,(255,255,255))
    text_rect = text.get_rect(center=rect.center)
    screen.blit(text,text_rect)
    

def draw_text(screen,font,label,center):
    text=font.render(label,True,(255,255,255))
    text_rect=text.get_rect(center=center)
    screen.blit(text, text_rect)