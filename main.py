import math
import random as ran
import pygame
from settings_and_conversions import *

pygame.init()

display_surface=pygame.display.set_mode((winx,winy))
circle_surf=pygame.transform.scale_by(pygame.image.load("images\Simple Circle.png"),0.02)
input_surf=pygame.transform.scale_by(pygame.image.load("images\inputbox.png"),0.5)
none_surf=pygame.image.load("images\\none.png")
dot_surf=pygame.image.load("images\dot.png")

class Group(pygame.sprite.Group):
    def __init__(self):
        super().__init__()
        self.display_surface=pygame.display.get_surface()
        
    def draw(self):
        for sprite in self:
             self.display_surface.blit(sprite.image, sprite.rect.center)
             
class CameraGroup(pygame.sprite.Group):
    def __init__(self):
        super().__init__()
        self.display_surface=pygame.display.get_surface()
        self.offsett=pygame.math.Vector2()
        self.position=pygame.math.Vector2()
        self.original_images={}
        self.zoom=1
        
    def draw(self,dt):
        for sprite in self:
            self.move_input=pygame.key.get_pressed()
            #shifting
            self.offsett.x=-self.move_input[pygame.K_RIGHT]+self.move_input[pygame.K_LEFT]
            self.offsett.y=-self.move_input[pygame.K_DOWN]+self.move_input[pygame.K_UP]
            self.position += self.offsett*0.004*(1/self.zoom)*dt
            
            if sprite not in self.original_images:
                self.original_images[sprite] = sprite.image.copy()
                
            if pygame.key.get_just_pressed()[pygame.K_i]:
                self.zoom+=0.1
            if pygame.key.get_just_pressed()[pygame.K_o]:
                self.zoom-=0.1
            sprite.image=pygame.transform.scale_by(self.original_images[sprite],self.zoom)
                
            self.display_surface.blit(sprite.image,sprite.rect.center+self.position)     
        return self.position
             
all_bodies=CameraGroup()
interface_non_statics=CameraGroup()
interface_statics=pygame.sprite.Group()

class Physics():
    def gravitymechanic(self,dt):
        for body in all_bodies:
            if body!=self:
                grav_direction=pygame.math.Vector2((
                self.rect.centerx-body.rect.centerx,
                self.rect.centery-body.rect.centery))
                
                distance = grav_direction.magnitude()
                
                grav_direction = grav_direction.normalize() if grav_direction else grav_direction
                g = -G*((body.mass/((distance*PtM)**2)))/PtM if distance else 0
                self.velocity+=g*grav_direction*dt 
        return self.velocity
    
    def move(self,dt):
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
        self.gravitymechanic(dt)
        self.move(dt)
        
class Dot(pygame.sprite.Sprite):
    def __init__(self, groups,surf,pos):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(center=pos)
        self.spawntime=pygame.time.get_ticks()
        
    def update(self):
        if pygame.time.get_ticks()-self.spawntime>10:
            self.kill()

all_dots=CameraGroup()

class FakeSprite(pygame.sprite.Sprite,Physics):
    def __init__(self, groups,surf,mass):
        super().__init__(groups)
        self.image=surf
        self.rect=self.image.get_frect(center=(0,0))
        self.is_frozen=False
        self.mass=mass
        self.display_surface=pygame.display.get_surface()
        self.show_vectors=False
        self.initvelocity=pygame.math.Vector2()
        self.velocity=pygame.math.Vector2()
        self.point=pygame.math.Vector2()
        
    def update(self,dt,offset):
        self.mouse_pos=pygame.math.Vector2(pygame.mouse.get_pos())
        if pygame.key.get_just_pressed()[pygame.K_c]:
            self.show_vectors= not self.show_vectors
            
        if not self.is_frozen:
          self.rect.topleft=self.mouse_pos
          self.current_pos=self.mouse_pos-offset
        
        if self.is_frozen:
            pygame.draw.line(self.display_surface,(0,0,0),self.rect.center,self.mouse_pos,4)
            if self.show_vectors:
                pygame.draw.line(self.display_surface,(0,200,0),self.rect.center,(self.mouse_pos.x,self.rect.centery),4)
                pygame.draw.line(self.display_surface,(0,0,200),(self.mouse_pos.x,self.rect.centery),(self.mouse_pos),4)
                
            self.velocity=(self.mouse_pos-self.rect.center)/PtM*10
            self.point.x=self.rect.centerx
            self.point.y=self.rect.centery
            
            for i in range(500):
                for body in all_bodies:
                    if body!=self:
                        grav_direction=pygame.math.Vector2((
                        self.point.x-body.rect.centerx,
                        self.point.y-body.rect.centery))
                        
                        distance = grav_direction.magnitude()
                        
                        grav_direction = grav_direction.normalize() if grav_direction else grav_direction
                        g = -G*((body.mass/((distance*PtM)**2)))/PtM if distance else 0
                        self.velocity+=g*grav_direction*dt 
                        
                self.point+=self.velocity*dt
                Dot(all_dots,dot_surf,self.point)
           
            if pygame.mouse.get_just_pressed()[0]:
                Body(all_bodies,circle_surf,self.rect.center,self.mass,(self.mouse_pos-self.rect.center)/PtM*10)
                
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
                    FakeSprite((interface_statics,interface_non_statics),circle_surf,self.mass)
                    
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
            offset=all_bodies.draw(dt)
            all_bodies.update(dt)
            interface_statics.draw(self.display_surface)
            interface_statics.update(dt,offset)
            all_dots.draw(dt)
            all_dots.update()
            interface.draw(self.display_surface)
            
            pygame.display.update()            
        
center_mass=5.972E24
test_mass=7.347E22
center_body=Body((all_bodies),circle_surf,(winx/2,winy/2), 5.972E24, (0,0))
test_body=Body((all_bodies),circle_surf,(center_body.rect.centerx+384,center_body.rect.centery),7.347E22,(0,1022/PtM))
# test_body2=Body((all_bodies),circle_surf,(center_body.rect.centerx-384,center_body.rect.centery),1,(0,-122/PtM))
Game(display_surface).run()
