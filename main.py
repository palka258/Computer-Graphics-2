import glfw
import numpy as np
from OpenGL.GL import *
from OpenGL.GLU import *
import math
from enum import Enum
from typing import List, Optional, Tuple
import time
import random

#Constants
WIDTH = 1400
HEIGHT = 900
PI = math.pi

# Enums
class ShapeType(Enum):
    CUBE = 1
    SPHERE = 2
    TRI_PRISM = 3
    CYLINDER = 4
    HEX_NUT = 5
    RECT_PRISM = 6
    DECAGON_PRISM = 7

# Camera Class
class Camera:
    def __init__(self):
        self.distance = 18.0
        self.rotation_x = 20.0
        self.rotation_y = -30.0
        self.min_distance = 6.0
        self.max_distance = 50.0
        
    def rotate(self, dx: float, dy: float):
        self.rotation_y += dx * 0.3
        self.rotation_x += dy * 0.3
        self.rotation_x = max(-89.0, min(89.0, self.rotation_x))
        
    def zoom(self, delta: float):
        self.distance -= delta * 0.5
        self.distance = max(self.min_distance, min(self.max_distance, self.distance))
    
    def apply_transform(self):
        glTranslatef(0, 0, -self.distance)
        glRotatef(self.rotation_x, 1, 0, 0)
        glRotatef(self.rotation_y, 0, 1, 0)

# Object Class 
class GameObject:
    def __init__(self, shape_type: ShapeType, x: float, y: float, z: float, obj_id: int):
        self.shape_type = shape_type
        self.x = x
        self.y = y
        self.z = z
        self.rotation = 0.0
        self.scale = 1.0
        self.color = (0.3, 0.6, 0.9, 1.0)
        self.highlighted = False
        self.id = obj_id
        
    def apply_transform(self):
        glTranslatef(self.x, self.y, self.z)
        glRotatef(self.rotation, 0, 1, 0)
        glScalef(self.scale, self.scale, self.scale)
    
    def get_world_position(self):
        return np.array([self.x, self.y, self.z])

#Simple Object Picker 
class ObjectPicker:
    @staticmethod
    def get_screen_position(world_pos, camera, width, height):
        x, y, z = world_pos
        
        angle_y = math.radians(camera.rotation_y)
        x1 = x * math.cos(angle_y) + z * math.sin(angle_y)
        z1 = -x * math.sin(angle_y) + z * math.cos(angle_y)
        
        angle_x = math.radians(camera.rotation_x)
        y1 = y * math.cos(angle_x) - z1 * math.sin(angle_x)
        z2 = y * math.sin(angle_x) + z1 * math.cos(angle_x)
        
        z2 += camera.distance
        
        if z2 > 0.1:
            fov = 45.0
            aspect = width / height
            f = 1.0 / math.tan(math.radians(fov) / 2.0)
            
            x_proj = (f * x1) / (aspect * z2)
            y_proj = (f * y1) / z2
            
            screen_x = (x_proj + 1.0) * 0.5 * width
            screen_y = (1.0 - y_proj) * 0.5 * height
            
            return screen_x, screen_y
        
        return None, None

# Texture Generator 
class TextureGenerator:
    @staticmethod
    def create_wood_texture(width=256, height=256):
        texture_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture_id)
        
        data = np.zeros((height, width, 3), dtype=np.uint8)
        
        for y in range(height):
            for x in range(width):
                value = int(128 + 64 * math.sin(x * 0.05) * math.cos(y * 0.02))
                r = int(150 + value * 0.4)
                g = int(100 + value * 0.3)
                b = int(50 + value * 0.2)
                data[y, x] = [r, g, b]
        
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, width, height, 0, 
                    GL_RGB, GL_UNSIGNED_BYTE, data)
        
        TextureGenerator._set_texture_parameters()
        return texture_id
    
    @staticmethod
    def create_metal_texture(width=256, height=256):
        texture_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture_id)
        
        data = np.zeros((height, width, 3), dtype=np.uint8)
        
        for y in range(height):
            for x in range(width):
                value = int(128 + 64 * math.sin(x * 0.1 + y * 0.1) * 
                           math.cos(x * 0.05 - y * 0.05))
                r = g = b = value
                data[y, x] = [r, g, b]
        
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, width, height, 0, 
                    GL_RGB, GL_UNSIGNED_BYTE, data)
        
        TextureGenerator._set_texture_parameters()
        return texture_id
    
    @staticmethod
    def create_brick_texture(width=256, height=256):
        texture_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture_id)
        
        data = np.zeros((height, width, 3), dtype=np.uint8)
        brick_width = width // 8
        brick_height = height // 4
        mortar = 4
        
        for y in range(height):
            for x in range(width):
                brick_x = x % (brick_width + mortar)
                brick_y = y % (brick_height + mortar)
                
                if brick_x < brick_width and brick_y < brick_height:
                    if (x // brick_width) % 2 == 0:
                        offset = 0
                    else:
                        offset = brick_width // 2
                    
                    if (brick_x + offset) % (brick_width + mortar) < brick_width:
                        r, g, b = 180, 80, 60  
                    else:
                        r = g = b = 100  
                else:
                    r = g = b = 100  
                
                data[y, x] = [r, g, b]
        
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, width, height, 0, 
                    GL_RGB, GL_UNSIGNED_BYTE, data)
        
        TextureGenerator._set_texture_parameters()
        return texture_id
    
    @staticmethod
    def create_marble_texture(width=256, height=256):
        texture_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture_id)
        
        data = np.zeros((height, width, 3), dtype=np.uint8)
        
        for y in range(height):
            for x in range(width):
                noise = (math.sin(x * 0.02) * math.cos(y * 0.02) + 
                        math.sin(x * 0.01 + y * 0.01) * 0.5)
                value = int(128 + 64 * noise)
                r = int(200 + value * 0.2)
                g = int(200 + value * 0.2)
                b = int(180 + value * 0.3)
                data[y, x] = [r, g, b]
        
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, width, height, 0, 
                    GL_RGB, GL_UNSIGNED_BYTE, data)
        
        TextureGenerator._set_texture_parameters()
        return texture_id
    
    @staticmethod
    def create_checker_texture(width=256, height=256):
        texture_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture_id)
        
        data = np.zeros((height, width, 3), dtype=np.uint8)
        checker_size = 32
        
        for y in range(height):
            for x in range(width):
                if ((x // checker_size) + (y // checker_size)) % 2 == 0:
                    data[y, x] = [200, 200, 200]
                else:
                    data[y, x] = [50, 50, 50]
        
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, width, height, 0, 
                    GL_RGB, GL_UNSIGNED_BYTE, data)
        
        TextureGenerator._set_texture_parameters()
        return texture_id
    
    @staticmethod
    def create_gradient_texture(width=256, height=256):
        texture_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture_id)
        
        data = np.zeros((height, width, 3), dtype=np.uint8)
        
        for y in range(height):
            for x in range(width):
                r = int((x / width) * 255)
                g = int((y / height) * 255)
                b = 128
                data[y, x] = [r, g, b]
        
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, width, height, 0, 
                    GL_RGB, GL_UNSIGNED_BYTE, data)
        
        TextureGenerator._set_texture_parameters()
        return texture_id
    
    @staticmethod
    def create_noise_texture(width=256, height=256):
        texture_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture_id)
        
        data = np.zeros((height, width, 3), dtype=np.uint8)
        
        for y in range(height):
            for x in range(width):
                value = random.randint(0, 255)
                data[y, x] = [value, value, value]
        
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, width, height, 0, 
                    GL_RGB, GL_UNSIGNED_BYTE, data)
        
        TextureGenerator._set_texture_parameters()
        return texture_id
    
    @staticmethod
    def _set_texture_parameters():
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)

# ---------- Main Application ----------
class Application:
    def __init__(self):
        self.window = None
        self.camera = Camera()
        self.objects: List[GameObject] = []
        self.selected_object: Optional[GameObject] = None
        self.mouse_pressed = False
        self.last_mouse_x = 0
        self.last_mouse_y = 0
        self.last_click_time = 0
        self.click_delay = 0.3
        
        self.textures = {}
        
        self.shape_colors = {
            ShapeType.CUBE: (0.8, 0.3, 0.3, 1.0),
            ShapeType.SPHERE: (0.3, 0.3, 0.8, 1.0),
            ShapeType.TRI_PRISM: (0.3, 0.8, 0.3, 1.0),
            ShapeType.CYLINDER: (0.8, 0.8, 0.3, 1.0),
            ShapeType.HEX_NUT: (0.8, 0.5, 0.2, 1.0),
            ShapeType.RECT_PRISM: (0.5, 0.3, 0.8, 1.0),
            ShapeType.DECAGON_PRISM: (0.2, 0.8, 0.8, 1.0)
        }
        
        self.shape_names = {
            ShapeType.CUBE: "Cube",
            ShapeType.SPHERE: "Sphere", 
            ShapeType.TRI_PRISM: "Triangular Prism",
            ShapeType.CYLINDER: "Cylinder",
            ShapeType.HEX_NUT: "Hex Nut",
            ShapeType.RECT_PRISM: "Rectangular Prism",
            ShapeType.DECAGON_PRISM: "Decagonal Prism"
        }
    
    def initialize(self):
        if not glfw.init():
            raise RuntimeError("Failed to initialize GLFW")
        
        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 2)
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 1)
        
        self.window = glfw.create_window(WIDTH, HEIGHT, "3D Textured Objects - Use WASD/EQ/RT to control", None, None)
        if not self.window:
            glfw.terminate()
            raise RuntimeError("Failed to create window")
        
        glfw.make_context_current(self.window)
        
        glfw.set_mouse_button_callback(self.window, self.mouse_button_callback)
        glfw.set_cursor_pos_callback(self.window, self.mouse_move_callback)
        glfw.set_scroll_callback(self.window, self.scroll_callback)
        glfw.set_key_callback(self.window, self.key_callback)
        
        self.setup_opengl()
        self.load_textures()
        self.create_objects()
    
    def setup_opengl(self):
        glClearColor(0.08, 0.08, 0.12, 1.0)
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_NORMALIZE)
        glEnable(GL_TEXTURE_2D)
        
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
        
        glLightfv(GL_LIGHT0, GL_POSITION, [5.0, 10.0, 5.0, 1.0])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [1.0, 1.0, 1.0, 1.0])
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.4, 0.4, 0.4, 1.0])
        
        glLightfv(GL_LIGHT1, GL_POSITION, [-5.0, 5.0, -5.0, 1.0])
        glLightfv(GL_LIGHT1, GL_DIFFUSE, [0.6, 0.6, 0.6, 1.0])
        glEnable(GL_LIGHT1)
    
    def load_textures(self):
        print("Generating procedural textures...")
        self.textures['wood'] = TextureGenerator.create_wood_texture()
        self.textures['metal'] = TextureGenerator.create_metal_texture()
        self.textures['brick'] = TextureGenerator.create_brick_texture()
        self.textures['marble'] = TextureGenerator.create_marble_texture()
        self.textures['checker'] = TextureGenerator.create_checker_texture()
        self.textures['gradient'] = TextureGenerator.create_gradient_texture()
        self.textures['noise'] = TextureGenerator.create_noise_texture()
        print("Textures generated successfully!")
    
    def create_objects(self):
        self.objects.append(GameObject(ShapeType.CUBE, -6.0, 0.5, -2.0, 1))
        self.objects.append(GameObject(ShapeType.SPHERE, -3.5, 0.5, -2.0, 2))
        self.objects.append(GameObject(ShapeType.TRI_PRISM, -1.0, 0.0, -2.0, 3))
        self.objects.append(GameObject(ShapeType.CYLINDER, 1.5, 0.5, -2.0, 4))
        self.objects.append(GameObject(ShapeType.HEX_NUT, -4.5, 0.0, 2.0, 5))
        self.objects.append(GameObject(ShapeType.RECT_PRISM, -1.5, 0.0, 2.0, 6))
        self.objects.append(GameObject(ShapeType.DECAGON_PRISM, 1.5, 0.0, 2.0, 7))
        
        for obj in self.objects:
            obj.color = self.shape_colors[obj.shape_type]
            if obj.shape_type == ShapeType.SPHERE:
                obj.scale = 0.8
            elif obj.shape_type == ShapeType.HEX_NUT:
                obj.scale = 0.7
            elif obj.shape_type == ShapeType.DECAGON_PRISM:
                obj.scale = 0.9
    
    def simple_pick_object(self, mouse_x: float, mouse_y: float):
        current_time = time.time()
        if current_time - self.last_click_time < self.click_delay:
            return None
        
        self.last_click_time = current_time
        
        best_match = None
        min_distance = float('inf')
        
        for obj in self.objects:
            world_pos = obj.get_world_position()
            screen_x, screen_y = ObjectPicker.get_screen_position(
                world_pos, self.camera, WIDTH, HEIGHT
            )
            
            if screen_x is not None and screen_y is not None:
                distance = math.sqrt(
                    (mouse_x - screen_x) ** 2 + 
                    (mouse_y - screen_y) ** 2
                )
                
                threshold = 120.0
                
                if distance < threshold and distance < min_distance:
                    min_distance = distance
                    best_match = obj
        
        return best_match
    
    def mouse_button_callback(self, window, button, action, mods):
        if button == glfw.MOUSE_BUTTON_LEFT:
            if action == glfw.PRESS:
                self.mouse_pressed = True
                self.last_mouse_x, self.last_mouse_y = glfw.get_cursor_pos(window)
                
                x, y = glfw.get_cursor_pos(window)
                
                selected = self.simple_pick_object(x, y)
                
                if selected:
                    print(f"Selected: {self.shape_names[selected.shape_type]} (ID: {selected.id})")
                    
                    if self.selected_object == selected:
                        self.selected_object = None
                        selected.highlighted = False
                    else:
                        if self.selected_object:
                            self.selected_object.highlighted = False
                        
                        self.selected_object = selected
                        selected.highlighted = True
                else:
                    if self.selected_object:
                        self.selected_object.highlighted = False
                    self.selected_object = None
                    
            elif action == glfw.RELEASE:
                self.mouse_pressed = False
    
    def mouse_move_callback(self, window, x, y):
        if self.mouse_pressed:
            dx = x - self.last_mouse_x
            dy = y - self.last_mouse_y
            self.camera.rotate(dx, dy)
            self.last_mouse_x, self.last_mouse_y = x, y
    
    def scroll_callback(self, window, x_offset, y_offset):
        self.camera.zoom(y_offset)
    
    def key_callback(self, window, key, scancode, action, mods):
        if action == glfw.PRESS or action == glfw.REPEAT:
            # Камера
            if key == glfw.KEY_UP:
                self.camera.distance = max(6.0, self.camera.distance - 0.5)
            elif key == glfw.KEY_DOWN:
                self.camera.distance = min(50.0, self.camera.distance + 0.5)
            elif key == glfw.KEY_LEFT:
                self.camera.rotation_y -= 5.0
            elif key == glfw.KEY_RIGHT:
                self.camera.rotation_y += 5.0
            elif key == glfw.KEY_PAGE_UP:
                self.camera.rotation_x -= 5.0
            elif key == glfw.KEY_PAGE_DOWN:
                self.camera.rotation_x += 5.0
            
            # Объект
            if self.selected_object:
                speed = 0.2
                
                if key == glfw.KEY_A:
                    self.selected_object.x -= speed
                elif key == glfw.KEY_D:
                    self.selected_object.x += speed
                elif key == glfw.KEY_W:
                    self.selected_object.y += speed
                elif key == glfw.KEY_S:
                    self.selected_object.y -= speed
                elif key == glfw.KEY_R:
                    self.selected_object.rotation += 10.0
                elif key == glfw.KEY_T:
                    self.selected_object.rotation -= 10.0
                elif key == glfw.KEY_E:
                    self.selected_object.z += speed
                elif key == glfw.KEY_Q:
                    self.selected_object.z -= speed
                elif key == glfw.KEY_1:
                    self.selected_object.x = 0
                    self.selected_object.y = 0
                    self.selected_object.z = 0
                elif key == glfw.KEY_2:
                    self.selected_object.rotation = 0.0
                elif key == glfw.KEY_3:
                    self.selected_object.scale = 1.0
                elif key == glfw.KEY_4:
                    self.selected_object.scale += 0.1
                elif key == glfw.KEY_5:
                    self.selected_object.scale = max(0.1, self.selected_object.scale - 0.1)
    
    # Drawing Methods with Textures
    
    def draw_cube(self):
        vertices = [
            [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1],
            [1, -1, -1], [-1, -1, -1], [-1, 1, -1], [1, 1, -1],
            [-1, -1, -1], [-1, -1, 1], [-1, 1, 1], [-1, 1, -1],
            [1, -1, 1], [1, -1, -1], [1, 1, -1], [1, 1, 1],
            [-1, 1, 1], [1, 1, 1], [1, 1, -1], [-1, 1, -1],
            [-1, -1, -1], [1, -1, -1], [1, -1, 1], [-1, -1, 1]
        ]
        
        normals = [
            [0, 0, 1], [0, 0, 1], [0, 0, 1], [0, 0, 1],
            [0, 0, -1], [0, 0, -1], [0, 0, -1], [0, 0, -1],
            [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0],
            [1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0],
            [0, 1, 0], [0, 1, 0], [0, 1, 0], [0, 1, 0],
            [0, -1, 0], [0, -1, 0], [0, -1, 0], [0, -1, 0]
        ]
        
        tex_coords = [
            [0, 0], [1, 0], [1, 1], [0, 1],
            [0, 0], [1, 0], [1, 1], [0, 1],
            [0, 0], [1, 0], [1, 1], [0, 1],
            [0, 0], [1, 0], [1, 1], [0, 1],
            [0, 0], [1, 0], [1, 1], [0, 1],
            [0, 0], [1, 0], [1, 1], [0, 1]
        ]
        
        glBegin(GL_QUADS)
        for i in range(len(vertices)):
            glNormal3fv(normals[i])
            glTexCoord2fv(tex_coords[i])
            glVertex3fv(vertices[i])
        glEnd()
    
    def draw_sphere(self, radius=1.0):
        slices = 20
        stacks = 20
        
        for i in range(stacks):
            lat0 = PI * (-0.5 + i / stacks)
            lat1 = PI * (-0.5 + (i + 1) / stacks)
            
            glBegin(GL_QUAD_STRIP)
            for j in range(slices + 1):
                lng = 2 * PI * j / slices
                x = math.cos(lng)
                y = math.sin(lng)
                
                u = j / slices
                v0 = i / stacks
                v1 = (i + 1) / stacks
                
                nx = x * math.cos(lat0)
                ny = y * math.cos(lat0)
                nz = math.sin(lat0)
                glNormal3f(nx, ny, nz)
                glTexCoord2f(u, v0)
                glVertex3f(radius * nx, radius * ny, radius * nz)
                
                nx = x * math.cos(lat1)
                ny = y * math.cos(lat1)
                nz = math.sin(lat1)
                glNormal3f(nx, ny, nz)
                glTexCoord2f(u, v1)
                glVertex3f(radius * nx, radius * ny, radius * nz)
            glEnd()
    
    def draw_triangular_prism(self):
        # Передний треугольник
        glBegin(GL_TRIANGLES)
        glNormal3f(0, 0, 1)
        glTexCoord2f(0.5, 1.0); glVertex3f(0, 1, 1)
        glTexCoord2f(0.0, 0.0); glVertex3f(-1, -1, 1)
        glTexCoord2f(1.0, 0.0); glVertex3f(1, -1, 1)
        glEnd()
        
        # Задний треугольник
        glBegin(GL_TRIANGLES)
        glNormal3f(0, 0, -1)
        glTexCoord2f(0.5, 1.0); glVertex3f(0, 1, -1)
        glTexCoord2f(1.0, 0.0); glVertex3f(1, -1, -1)
        glTexCoord2f(0.0, 0.0); glVertex3f(-1, -1, -1)
        glEnd()
        
        # Боковые грани
        glBegin(GL_QUADS)
        glNormal3f(-1, 0, 0)
        glTexCoord2f(0, 1); glVertex3f(0, 1, 1)
        glTexCoord2f(1, 1); glVertex3f(0, 1, -1)
        glTexCoord2f(1, 0); glVertex3f(-1, -1, -1)
        glTexCoord2f(0, 0); glVertex3f(-1, -1, 1)
        
        glNormal3f(1, 0, 0)
        glTexCoord2f(0, 1); glVertex3f(0, 1, 1)
        glTexCoord2f(1, 1); glVertex3f(1, -1, 1)
        glTexCoord2f(1, 0); glVertex3f(1, -1, -1)
        glTexCoord2f(0, 0); glVertex3f(0, 1, -1)
        
        glNormal3f(0, -1, 0)
        glTexCoord2f(0, 1); glVertex3f(-1, -1, 1)
        glTexCoord2f(1, 1); glVertex3f(-1, -1, -1)
        glTexCoord2f(1, 0); glVertex3f(1, -1, -1)
        glTexCoord2f(0, 0); glVertex3f(1, -1, 1)
        glEnd()
    
    def draw_cylinder(self, radius=0.8, height=2.0):
        segments = 32
        half_height = height / 2
        
        # Боковая поверхность
        glBegin(GL_QUAD_STRIP)
        for i in range(segments + 1):
            angle = 2 * PI * i / segments
            x = math.cos(angle) * radius
            z = math.sin(angle) * radius
            
            u = i / segments
            nx = math.cos(angle)
            nz = math.sin(angle)
            
            glNormal3f(nx, 0, nz)
            glTexCoord2f(u, 1); glVertex3f(x, half_height, z)
            glTexCoord2f(u, 0); glVertex3f(x, -half_height, z)
        glEnd()
        
        # Верхняя крышка
        glBegin(GL_TRIANGLE_FAN)
        glNormal3f(0, 1, 0)
        glTexCoord2f(0.5, 0.5); glVertex3f(0, half_height, 0)
        for i in range(segments + 1):
            angle = 2 * PI * i / segments
            x = math.cos(angle) * radius
            z = math.sin(angle) * radius
            glTexCoord2f(0.5 + 0.5 * math.cos(angle), 0.5 + 0.5 * math.sin(angle))
            glVertex3f(x, half_height, z)
        glEnd()
        
        # Нижняя крышка
        glBegin(GL_TRIANGLE_FAN)
        glNormal3f(0, -1, 0)
        glTexCoord2f(0.5, 0.5); glVertex3f(0, -half_height, 0)
        for i in range(segments, -1, -1):
            angle = 2 * PI * i / segments
            x = math.cos(angle) * radius
            z = math.sin(angle) * radius
            glTexCoord2f(0.5 + 0.5 * math.cos(angle), 0.5 + 0.5 * math.sin(angle))
            glVertex3f(x, -half_height, z)
        glEnd()
    
    def draw_hex_nut(self, outer_radius=1.0, inner_radius=0.5, height=1.0):
        segments = 6
        half_height = height / 2
        
        # Внешние боковые грани
        glBegin(GL_QUADS)
        for i in range(segments):
            angle1 = 2 * PI * i / segments
            angle2 = 2 * PI * (i + 1) / segments
            
            x1 = math.cos(angle1) * outer_radius
            z1 = math.sin(angle1) * outer_radius
            x2 = math.cos(angle2) * outer_radius
            z2 = math.sin(angle2) * outer_radius
            
            u1 = i / segments
            u2 = (i + 1) / segments
            
            nx = math.cos(angle1 + PI/segments)
            nz = math.sin(angle1 + PI/segments)
            
            glNormal3f(nx, 0, nz)
            glTexCoord2f(u1, 1); glVertex3f(x1, half_height, z1)
            glTexCoord2f(u2, 1); glVertex3f(x2, half_height, z2)
            glTexCoord2f(u2, 0); glVertex3f(x2, -half_height, z2)
            glTexCoord2f(u1, 0); glVertex3f(x1, -half_height, z1)
        glEnd()
        
        # Внутренняя поверхность
        glBegin(GL_QUAD_STRIP)
        for i in range(segments * 2 + 1):
            angle = 2 * PI * i / (segments * 2)
            x = math.cos(angle) * inner_radius
            z = math.sin(angle) * inner_radius
            
            u = i / (segments * 2)
            nx = -math.cos(angle)
            nz = -math.sin(angle)
            
            glNormal3f(nx, 0, nz)
            glTexCoord2f(u, 1); glVertex3f(x, half_height, z)
            glTexCoord2f(u, 0); glVertex3f(x, -half_height, z)
        glEnd()
    
    def draw_rectangular_prism(self, width=1.5, height=1.0, depth=0.8):
        half_width = width / 2
        half_height = height / 2
        half_depth = depth / 2
        
        vertices = [
            [-half_width, -half_height, half_depth],
            [half_width, -half_height, half_depth],
            [half_width, half_height, half_depth],
            [-half_width, half_height, half_depth],
            
            [half_width, -half_height, -half_depth],
            [-half_width, -half_height, -half_depth],
            [-half_width, half_height, -half_depth],
            [half_width, half_height, -half_depth],
            
            [-half_width, -half_height, -half_depth],
            [-half_width, -half_height, half_depth],
            [-half_width, half_height, half_depth],
            [-half_width, half_height, -half_depth],
            
            [half_width, -half_height, half_depth],
            [half_width, -half_height, -half_depth],
            [half_width, half_height, -half_depth],
            [half_width, half_height, half_depth],
            
            [-half_width, half_height, half_depth],
            [half_width, half_height, half_depth],
            [half_width, half_height, -half_depth],
            [-half_width, half_height, -half_depth],
            
            [-half_width, -half_height, -half_depth],
            [half_width, -half_height, -half_depth],
            [half_width, -half_height, half_depth],
            [-half_width, -half_height, half_depth]
        ]
        
        normals = [
            [0, 0, 1], [0, 0, 1], [0, 0, 1], [0, 0, 1],
            [0, 0, -1], [0, 0, -1], [0, 0, -1], [0, 0, -1],
            [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0],
            [1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0],
            [0, 1, 0], [0, 1, 0], [0, 1, 0], [0, 1, 0],
            [0, -1, 0], [0, -1, 0], [0, -1, 0], [0, -1, 0]
        ]
        
        tex_coords = [
            [0, 0], [1, 0], [1, 1], [0, 1],
            [0, 0], [1, 0], [1, 1], [0, 1],
            [0, 0], [1, 0], [1, 1], [0, 1],
            [0, 0], [1, 0], [1, 1], [0, 1],
            [0, 0], [1, 0], [1, 1], [0, 1],
            [0, 0], [1, 0], [1, 1], [0, 1]
        ]
        
        glBegin(GL_QUADS)
        for i in range(len(vertices)):
            glNormal3fv(normals[i])
            glTexCoord2fv(tex_coords[i])
            glVertex3fv(vertices[i])
        glEnd()
    
    def draw_decagon_prism(self, radius=1.0, height=1.5):
        segments = 10
        half_height = height / 2
        
        # Боковые грани
        glBegin(GL_QUADS)
        for i in range(segments):
            angle1 = 2 * PI * i / segments
            angle2 = 2 * PI * (i + 1) / segments
            
            x1 = math.cos(angle1) * radius
            z1 = math.sin(angle1) * radius
            x2 = math.cos(angle2) * radius
            z2 = math.sin(angle2) * radius
            
            u1 = i / segments
            u2 = (i + 1) / segments
            
            nx = math.cos(angle1 + PI/segments)
            nz = math.sin(angle1 + PI/segments)
            
            glNormal3f(nx, 0, nz)
            glTexCoord2f(u1, 1); glVertex3f(x1, half_height, z1)
            glTexCoord2f(u2, 1); glVertex3f(x2, half_height, z2)
            glTexCoord2f(u2, 0); glVertex3f(x2, -half_height, z2)
            glTexCoord2f(u1, 0); glVertex3f(x1, -half_height, z1)
        glEnd()
        
        # Верхняя крышка
        glBegin(GL_TRIANGLE_FAN)
        glNormal3f(0, 1, 0)
        glTexCoord2f(0.5, 0.5); glVertex3f(0, half_height, 0)
        for i in range(segments + 1):
            angle = 2 * PI * i / segments
            x = math.cos(angle) * radius
            z = math.sin(angle) * radius
            glTexCoord2f(0.5 + 0.5 * math.cos(angle), 0.5 + 0.5 * math.sin(angle))
            glVertex3f(x, half_height, z)
        glEnd()
        
        # Нижняя крышка
        glBegin(GL_TRIANGLE_FAN)
        glNormal3f(0, -1, 0)
        glTexCoord2f(0.5, 0.5); glVertex3f(0, -half_height, 0)
        for i in range(segments, -1, -1):
            angle = 2 * PI * i / segments
            x = math.cos(angle) * radius
            z = math.sin(angle) * radius
            glTexCoord2f(0.5 + 0.5 * math.cos(angle), 0.5 + 0.5 * math.sin(angle))
            glVertex3f(x, -half_height, z)
        glEnd()
    
    def draw_object_outline(self, obj):
        glPushMatrix()
        obj.apply_transform()
        
        glDisable(GL_LIGHTING)
        glDisable(GL_TEXTURE_2D)
        glPolygonMode(GL_FRONT_AND_BACK, GL_LINE)
        glLineWidth(3.0)
        glColor3f(1.0, 1.0, 0.0)
        
        if obj.shape_type == ShapeType.CUBE:
            self.draw_cube()
        elif obj.shape_type == ShapeType.SPHERE:
            self.draw_sphere()
        elif obj.shape_type == ShapeType.TRI_PRISM:
            self.draw_triangular_prism()
        elif obj.shape_type == ShapeType.CYLINDER:
            self.draw_cylinder()
        elif obj.shape_type == ShapeType.HEX_NUT:
            self.draw_hex_nut()
        elif obj.shape_type == ShapeType.RECT_PRISM:
            self.draw_rectangular_prism()
        elif obj.shape_type == ShapeType.DECAGON_PRISM:
            self.draw_decagon_prism()
        
        glPolygonMode(GL_FRONT_AND_BACK, GL_FILL)
        glEnable(GL_TEXTURE_2D)
        glEnable(GL_LIGHTING)
        
        glPopMatrix()
    
    def draw_object(self, obj):
        glPushMatrix()
        obj.apply_transform()

        glEnable(GL_TEXTURE_2D)
        glTexEnvi(GL_TEXTURE_ENV, GL_TEXTURE_ENV_MODE, GL_MODULATE)
        
        if obj.shape_type == ShapeType.CUBE:
            glBindTexture(GL_TEXTURE_2D, self.textures['wood'])  # Дерево
        elif obj.shape_type == ShapeType.SPHERE:
            glBindTexture(GL_TEXTURE_2D, self.textures['metal'])  # Металл
        elif obj.shape_type == ShapeType.TRI_PRISM:
            glBindTexture(GL_TEXTURE_2D, self.textures['brick'])  # Кирпич
        elif obj.shape_type == ShapeType.CYLINDER:
            glBindTexture(GL_TEXTURE_2D, self.textures['marble'])  # Мрамор
        elif obj.shape_type == ShapeType.HEX_NUT:
            glBindTexture(GL_TEXTURE_2D, self.textures['checker'])  # Шахматка
        elif obj.shape_type == ShapeType.RECT_PRISM:
            glBindTexture(GL_TEXTURE_2D, self.textures['gradient'])  # Градиент
        elif obj.shape_type == ShapeType.DECAGON_PRISM:
            glBindTexture(GL_TEXTURE_2D, self.textures['noise'])  # Шум
        
        if obj.highlighted:
            emission = [0.4, 0.4, 0.0, 1.0]
            glMaterialfv(GL_FRONT, GL_EMISSION, emission)
            glColor4f(1.0, 1.0, 0.8, 1.0)  # Светло-желтый при выделении
        else:
            emission = [0.0, 0.0, 0.0, 1.0]
            glMaterialfv(GL_FRONT, GL_EMISSION, emission)
            glColor4f(1.0, 1.0, 1.0, 1.0)  # Белый для правильного отображения текстуры
        
        glMaterialfv(GL_FRONT, GL_DIFFUSE, [1.0, 1.0, 1.0, 1.0])
        glMaterialfv(GL_FRONT, GL_AMBIENT, [0.3, 0.3, 0.3, 1.0])
        
        if obj.shape_type == ShapeType.CUBE:
            self.draw_cube()
        elif obj.shape_type == ShapeType.SPHERE:
            self.draw_sphere()
        elif obj.shape_type == ShapeType.TRI_PRISM:
            self.draw_triangular_prism()
        elif obj.shape_type == ShapeType.CYLINDER:
            self.draw_cylinder()
        elif obj.shape_type == ShapeType.HEX_NUT:
            self.draw_hex_nut()
        elif obj.shape_type == ShapeType.RECT_PRISM:
            self.draw_rectangular_prism()
        elif obj.shape_type == ShapeType.DECAGON_PRISM:
            self.draw_decagon_prism()
        
        glDisable(GL_TEXTURE_2D)
        glPopMatrix()
    
    def draw_grid(self):
        glDisable(GL_LIGHTING)
        glDisable(GL_TEXTURE_2D)
        glColor3f(0.3, 0.3, 0.3)
        glLineWidth(1.0)
        
        glBegin(GL_LINES)
        size = 15
        for i in range(-size, size + 1):
            glVertex3f(i, 0, -size)
            glVertex3f(i, 0, size)
            glVertex3f(-size, 0, i)
            glVertex3f(size, 0, i)
        glEnd()
        
        glEnable(GL_TEXTURE_2D)
        glEnable(GL_LIGHTING)
    
    def draw_axes(self):
        glDisable(GL_LIGHTING)
        glDisable(GL_TEXTURE_2D)
        glLineWidth(2.0)
        
        # X - красный
        glColor3f(1.0, 0.0, 0.0)
        glBegin(GL_LINES)
        glVertex3f(0, 0, 0)
        glVertex3f(3, 0, 0)
        glEnd()
        
        # Y - зеленый
        glColor3f(0.0, 1.0, 0.0)
        glBegin(GL_LINES)
        glVertex3f(0, 0, 0)
        glVertex3f(0, 3, 0)
        glEnd()
        
        # Z - синий
        glColor3f(0.0, 0.0, 1.0)
        glBegin(GL_LINES)
        glVertex3f(0, 0, 0)
        glVertex3f(0, 0, 3)
        glEnd()
        
        glEnable(GL_TEXTURE_2D)
        glEnable(GL_LIGHTING)
    
    def perspective(self, fov, aspect, near, far):
        f = 1.0 / math.tan(math.radians(fov) / 2.0)
        
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        
        m = [0] * 16
        m[0] = f / aspect
        m[5] = f
        m[10] = (far + near) / (near - far)
        m[11] = -1.0
        m[14] = (2.0 * far * near) / (near - far)
        
        glLoadMatrixf(m)
    
    def render(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        # Настройка проекции
        self.perspective(45.0, WIDTH / HEIGHT, 0.1, 100.0)
        
        # Настройка вида
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        self.camera.apply_transform()
        
        self.draw_grid()
        self.draw_axes()
        
        for obj in self.objects:
            self.draw_object(obj)
        
        if self.selected_object:
            self.draw_object_outline(self.selected_object)
        
        self.print_selected_info()
    
    def print_selected_info(self):
        if self.selected_object:
            info = f"Selected: {self.shape_names[self.selected_object.shape_type]} | " \
                   f"Pos: ({self.selected_object.x:.2f}, {self.selected_object.y:.2f}, {self.selected_object.z:.2f}) | " \
                   f"Rot: {self.selected_object.rotation:.1f}° | " \
                   f"Scale: {self.selected_object.scale:.2f}"
            # Очищаем строку и выводим новую
            print("\r" + " " * 100, end="")
            print(f"\r{info}", end="")
    
    def run(self):
        print("=" * 80)
        print("3D TEXTURED OBJECTS DEMO")
        print("=" * 80)
        print("\nSCENE INFO:")
        print("- 7 different 3D objects with procedural textures")
        print("- Wood, Metal, Brick, Marble, Checker, Gradient, Noise textures")
        print("- Grid and coordinate axes for orientation")
        
        print("\nCAMERA CONTROLS:")
        print("  Mouse drag - Rotate camera")
        print("  Scroll wheel - Zoom in/out")
        print("  Arrow keys - Additional camera control")
        print("  Page Up/Down - Tilt camera")
        
        print("\nOBJECT CONTROLS (select object first by clicking):")
        print("  W/S - Move up/down (Y axis)")
        print("  A/D - Move left/right (X axis)")
        print("  Q/E - Move forward/backward (Z axis)")
        print("  R/T - Rotate object")
        print("  4/5 - Scale object up/down")
        print("  1 - Move object to center")
        print("  2 - Reset rotation")
        print("  3 - Reset scale")
        
        print("\nOBJECT TEXTURES:")
        print("  1. Cube - Wood texture")
        print("  2. Sphere - Metal texture")
        print("  3. Triangular Prism - Brick texture")
        print("  4. Cylinder - Marble texture")
        print("  5. Hex Nut - Checker texture")
        print("  6. Rectangular Prism - Gradient texture")
        print("  7. Decagonal Prism - Noise texture")
        
        print("\n" + "=" * 80)
        print("Click on any object to select it. Selected object info appears below.")
        print("=" * 80 + "\n")
        
        while not glfw.window_should_close(self.window):
            self.render()
            glfw.swap_buffers(self.window)
            glfw.poll_events()
        
        print("\n")  
        glfw.terminate()

# Main
if __name__ == "__main__":
    try:
        app = Application()
        app.initialize()
        app.run()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        glfw.terminate()