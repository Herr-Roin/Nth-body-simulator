import math
import random as ran
import pygame
from physics import * 
from settings_and_conversions import *

pygame.init()
#instances


class Game():
    def __init__(self):
        self.display_surface=pygame.display.set_mode((winx,winy))
        self.running = True
        self.clock=pygame.time.Clock()
        
    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type==pygame.QUIT:
                    self.running=False
        
            dt=(self.clock.tick(100)/1000)*time_boost
            self.display_surface.fill((190,190,190))
            all_bodies.draw(self.display_surface)
            
            all_bodies.update(dt)
            
            pygame.display.update()            
        
Game().run()