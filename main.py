import math
import random as ran
import pygame
from settings_and_conversions import *



display_surface=pygame.display.set_mode((winx,winy))
circle_surf=pygame.transform.scale_by(pygame.image.load("images\Simple Circle.png"),0.02)

class Group(pygame.sprite.Group):
    def __init__(self):
        super().__init__()
        self.display_surface=pygame.display.get_surface()
        
    def draw(self):
        for sprite in self:
             self.display_surface.blit(sprite.image, sprite.rect.center)
             
all_bodies=Group()

class Physics():
    def gravityvector(self):
        for body in all_bodies:
            if body!=self:
                self.grav_direction=pygame.math.Vector2((
                self.rect.centerx-body.rect.centerx,
                self.rect.centery-body.rect.centery))
                
                self.distance = self.grav_direction.magnitude()
               
    
    def movement(self,dt):
        self.g = -G*((self.mass/((self.distance*PtM)**2)))/PtM if self.distance else 0
        self.grav_direction = self.grav_direction.normalize() if self.grav_direction else self.grav_direction
        for body in all_bodies:
            if body!=self:
             self.velocity+=body.g*self.grav_direction*dt
             
        self.rect.center+=self.velocity*dt
    
class Body(pygame.sprite.Sprite,Physics):
    def __init__(self, groups,surf,pos, mass, initveloc):
        super().__init__(groups)
        self.image=surf
        self.rect=self.image.get_frect(center=pos)
        self.mass = mass
        self.velocity=pygame.math.Vector2(initveloc)
        self.g=0
        
        
                
    def update(self,dt):
        self.gravityvector()
        self.movement(dt)



class Game():
    def __init__(self,screen):
        self.display_surface=screen
        self.running = True
        self.clock=pygame.time.Clock()
        
        
    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type==pygame.QUIT:
                    self.running=False
        
            dt=(self.clock.tick(100)/1000)*time_boost
            self.display_surface.fill((190,190,190))
            all_bodies.draw()
            all_bodies.update(dt)
            
            pygame.display.update()            
        
center_body=Body(all_bodies,circle_surf,(winx/2,winy/2), 5.972E24, (0,0))
test_body=Body(all_bodies,circle_surf,(center_body.rect.centerx+384,center_body.rect.centery),7.347E22,(0,1022/PtM))
Game(display_surface).run()
