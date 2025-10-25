import pygame
from settings_and_conversions import *
all_bodies = pygame.sprite.Group()
circle_surf=pygame.transform.scale_by(pygame.image.load("images\Simple Circle.png"),0.02)

class Physics():
    def gravityvector(self):
        for body in all_bodies:
            if body!=self:
                self.grav_direction=pygame.math.Vector2((
                self.rect.centerx-body.rect.centerx,
                self.rect.centery-body.rect.centery))
                
                self.distance = self.grav_direction.magnitude()
               
    
    def movement(self,dt):
        self.g = -self.mass/(self.distance**2) if self.distance else 0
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
        
        
center_body=Body(all_bodies,circle_surf,(winx/2,winy/2), 1000000, (0,0))
test_body=Body(all_bodies,circle_surf,(center_body.rect.centerx+300,center_body.rect.centery),200000,(0,-80))
test_body2=Body(all_bodies,circle_surf,(center_body.rect.centerx-300,center_body.rect.centery),400000,(0,49))


        


        
            
        