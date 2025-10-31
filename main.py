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
wheel_surf=pygame.transform.scale_by(pygame.image.load("images\wheel.png"),0.15)
info_surf=pygame.transform.scale_by(pygame.image.load("images\info.png"),0.5)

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
            self.position += self.offsett*0.002*(1/self.zoom)*dt
            
            if sprite not in self.original_images:
                self.original_images[sprite] = sprite.image.copy()
                
            if pygame.key.get_just_pressed()[pygame.K_i]:
                self.zoom+=0.1
            if pygame.key.get_just_pressed()[pygame.K_o]:
                self.zoom-=0.1 if self.zoom>0.2 else 0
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
                self.rect.centerx-body.rect.centerx-17,
                self.rect.centery-body.rect.centery-17))
                
                distance = grav_direction.magnitude()
                
                grav_direction = grav_direction.normalize() if grav_direction else grav_direction
                self.g = -G*((body.mass/((distance*PtM)**2)))/PtM if distance else 0
                self.velocity+=self.g*grav_direction*dt 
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
        self.info=""
        self.show_info=False
        self.mouse_pos=None
        self.display_surface=pygame.display.get_surface()
        self.font=pygame.font.Font(None,20)
        self.show_path=False
        
                
    def update(self,dt):
        current_time=pygame.time.get_ticks()
        self.gravitymechanic(dt)
        self.move(dt)
        self.info=(f"tangent velocity= {round(self.velocity*PtM,3)}\n speed= {round(self.velocity.magnitude()*PtM,3)}")
        self.mouse_pos=pygame.mouse.get_pos()
        if (self.rect.centerx-50<self.mouse_pos[0]<self.rect.centerx+50 and 
            self.rect.centery-50<self.mouse_pos[1]<self.rect.centery+50 and
            pygame.mouse.get_just_pressed()[0]):
            self.show_info = not self.show_info
        if self.show_info:
            text_surf=self.font.render(self.info,True,(0,0,0))
            self.display_surface.blit(text_surf,(self.rect.centerx+20,self.rect.centery-40))
        if pygame.key.get_just_pressed()[pygame.K_m]:
            self.show_path = not self.show_path
        if self.show_path and self.velocity.magnitude()>75/PtM:
            Dot(all_dots,dot_surf,self.rect.bottomright,10000)
            
            
        
class Dot(pygame.sprite.Sprite):
    def __init__(self, groups,surf,pos,lifetime):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(center=pos)
        self.spawntime=pygame.time.get_ticks()
        self.lifetime=lifetime
 
    def update(self):
        if pygame.time.get_ticks()-self.spawntime>self.lifetime:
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
        self.key=None
        self.show_path=True
            
    def update(self,dt,offset):
        self.key=pygame.key.get_just_pressed()
        self.mouse_pos=pygame.math.Vector2(pygame.mouse.get_pos())
        if self.key[pygame.K_c]:
            self.show_vectors= not self.show_vectors
            
        if self.key[pygame.K_p]:
            self.show_path = not self.show_path
            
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
            if self.show_path:
                for i in range(500):
                    for body in all_bodies:
                        if body!=self:
                            grav_direction=pygame.math.Vector2((
                            self.point.x-body.rect.centerx-17,
                            self.point.y-body.rect.centery-17))
                            
                            distance = grav_direction.magnitude()
                            
                            grav_direction = grav_direction.normalize() if grav_direction else grav_direction
                            g = -G*((body.mass/((distance*PtM)**2)))/PtM if distance else 0
                            self.velocity+=g*grav_direction*dt 
                            
                    self.point+=self.velocity*dt
                    Dot(all_dots,dot_surf,self.point,10)
           
            if pygame.mouse.get_just_pressed()[0]:
                Body(all_bodies,circle_surf,self.rect.topleft-offset,self.mass,(self.mouse_pos-self.rect.center)/PtM*10)
                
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
        self.show_info=False
        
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
        surf.blit(wheel_surf,(0,winy-70))
        if pygame.mouse.get_pos()[0]<(winx+70) and pygame.mouse.get_pos()[1]>(winy-70) and pygame.mouse.get_just_pressed()[0]:
            self.show_info = not self.show_info
        if self.show_info:
            surf.blit(info_surf,(0,600))
            
            
    
        
        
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
