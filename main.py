import math
import random as ran
import pygame
from settings_and_conversions import *

pygame.init()

display_surface=pygame.display.set_mode((winx,winy))
circle_surf=pygame.transform.scale_by(pygame.image.load("images\Simple Circle.png"),0.02)
input_surf=pygame.transform.scale_by(pygame.image.load("images\inputbox.png"),0.5)
none_surf=pygame.image.load("images\\none.png")

class Group(pygame.sprite.Group):
    def __init__(self):
        super().__init__()
        self.display_surface=pygame.display.get_surface()
        
    def draw(self):
        for sprite in self:
             self.display_surface.blit(sprite.image, sprite.rect.center)
             

             
all_bodies=Group()
interface_colliders=pygame.sprite.Group()
interface_statics=pygame.sprite.Group()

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

# class MouseFollow(pygame.sprite.Sprite):
#     def __init__(self, groups,surf):
#         super().__init__(groups)
#         self.image=surf
#         self.rect=self.image.get_frect(center=pygame.mouse.get_pos())

class FakeSprite(pygame.sprite.Sprite):
    def __init__(self, groups,surf,mass):
        super().__init__(groups)
        self.image=surf
        self.rect=self.image.get_frect(center=(0,0))
        self.is_frozen=False
        self.mass=mass
        self.velocity=pygame.math.Vector2()
        self.display_surface=pygame.display.get_surface()
        
        
    def update(self,dt):
        self.mouse_pos=pygame.math.Vector2(pygame.mouse.get_pos())
        if not self.is_frozen:
          self.rect.center=self.mouse_pos
          self.current_pos=self.mouse_pos
          
        if self.is_frozen:
            pygame.draw.line(self.display_surface,(0,0,0),self.rect.center,self.mouse_pos,4)
            self.velocity=self.mouse_pos-self.rect.center
            if pygame.mouse.get_just_pressed()[0]:
                Body(all_bodies,circle_surf,self.current_pos,self.mass,(self.velocity/PtM)*10)
                self.kill()
        if pygame.mouse.get_just_pressed()[0]:
            self.is_frozen=True
            

class Interface(pygame.sprite.Sprite):
    def __init__(self,groups):
        super().__init__(groups)
        self.image=input_surf
        self.rect=self.image.get_frect(topleft=(0,0))
        self.is_typing=False
        self.text=""
        self.pos=(20,60)
        self.font=pygame.font.Font(None,50)
        self.mass=0
        
    def return_mass(self):
        try:
            mass=float(self.text)
            return mass
        except ValueError:
            return 0
                   
    def inp(self,event):
        if pygame.mouse.get_pos()<=self.rect.topright and pygame.mouse.get_just_pressed()[0]:
            self.is_typing=True
        if event.type==pygame.KEYDOWN:
            if self.is_typing:
                if event.key == pygame.K_RETURN:
                    self.is_typing = False
                    #Building process
                    self.mass=self.return_mass()
                    FakeSprite(interface_statics,circle_surf,self.mass)
                    
                elif event.key == pygame.K_BACKSPACE:
                    self.text=self.text[:-1]
                else:
                    if event.unicode.isdigit() or event.unicode == '.' or event.unicode == "E":
                            self.text += event.unicode
                
    def draw(self,surf):
        text_surface=self.font.render(self.text,True,(0,0,0))
        surf.blit(text_surface,self.pos)
    
        
        
interface=Interface(interface_statics)


        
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
                interface.inp(event)
        
            dt=(self.clock.tick(100)/1000)*time_boost
            self.display_surface.fill((190,190,190))
            all_bodies.draw()
            all_bodies.update(dt)
            interface_statics.draw(self.display_surface)
            interface_statics.update(dt)
            interface.draw(self.display_surface)
            pygame.display.update()            
        
center_body=Body(all_bodies,circle_surf,(winx/2,winy/2), 5.972E24, (0,0))
test_body=Body(all_bodies,circle_surf,(center_body.rect.centerx+384,center_body.rect.centery),7.347E22,(0,1022/PtM))
Game(display_surface).run()
