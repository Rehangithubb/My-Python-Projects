import pygame, math

class Sim_3D:
    def __init__(self):
        self.screen = pygame.display.set_mode((1300, 600))
        self.clock = pygame.time.Clock()
        self.new_game()

    def new_game(self):
        self.run_bool = True

        self.Pm_coor = [1, 1, 1]
        #(Planemaster_coordinates -> Pm_coor)

        self.Pv_comp = [1, 0, 0]
        #(Planevec_components -> Pv_comp)
        self.Pv_ucomp = Unit_comp(self.Pv_comp)
        #(Planevec_unitcomponents -> Pv_ucomp)
        self.Pp_comp = [0, 1, 0]
        #(Plane_reference_components -> Pp_comp)

        self.t = 0
        #(Plane_rotation_angle -> t)

        self.ortho_i = Vector((0, 0, 0), (10000, 0, 0))
        self.ortho_j = Vector((0, 0, 0), (0, 10000, 0))
        self.example_vec_1 = Vector((2, 300, 10), (19000, 1203, 100))
        self.example_vec_2 = Vector((2, 300, 10), (5000, 200, 3100))
        self.example_vec_3 = Vector((2, 300, 10), (200, 3000, 3000))

        self.example_vec_1.color = (220, 220, 220)
        self.example_vec_2.color = (255, 180, 50)
        self.example_vec_3.color = (70, 180, 255)

    def update(self):
        pygame.display.flip()
        self.clock.tick(60)
        self.update_plane()

    def update_plane(self):
        self.Pv_comp = [math.cos(self.t), math.sin(self.t), 0]
        self.Pv_ucomp = Unit_comp(self.Pv_comp)
        self.Pp_comp = [math.sin(self.t), -math.cos(self.t), 0]

    def draw(self):
        self.screen.fill((0, 0, 0))

        cx = 650
        cy = 300

        pygame.draw.line(self.screen, (55, 55, 55), (0, cy), (1300, cy), 1)
        pygame.draw.line(self.screen, (55, 55, 55), (cx, 0), (cx, 600), 1)
        pygame.draw.circle(self.screen, (255, 255, 255), (cx, cy), 4)
        
        self.example_vec_1.draw(self.Pv_ucomp, self.Pm_coor, self.Pp_comp, self.screen)
        self.example_vec_2.draw(self.Pv_ucomp, self.Pm_coor, self.Pp_comp, self.screen)
        self.example_vec_3.draw(self.Pv_ucomp, self.Pm_coor, self.Pp_comp, self.screen)


        

    def check_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.run_bool = False

        key = pygame.key.get_pressed()

        speed = 2
        rotation = 0.004

        if key[pygame.K_w]:
            self.Pm_coor[0] -= speed
        if key[pygame.K_s]:
            self.Pm_coor[0] += speed

        if key[pygame.K_a]:
            self.Pm_coor[2] -= speed
        if key[pygame.K_d]:
            self.Pm_coor[2] += speed

        if key[pygame.K_p]:
            self.t += rotation
        if key[pygame.K_l]:
            self.t -= rotation

    def run_Sim_3D(self):
        while self.run_bool:
            self.check_events()
            self.draw()
            self.update()

class Vector:
    def __init__(self, Vr_coor, V_comp):
        self.Vr_coor = list(Vr_coor)
        #(Vector(real)_coordinates -> Vr_coor)

        self.V_comp = list(V_comp)
        #(Vector_components -> V_comp)

        self.color = (200, 200, 200)

    def update(self, Vr_coor, V_comp):
        self.Vr_coor = list(Vr_coor)
        self.V_comp = list(V_comp)

    def draw(self, Pv_ucomp, Pm_coor, Pp_comp, screen):
        self.projection(Pv_ucomp, Pm_coor, Pp_comp, screen)

    def projection(self, Pv_ucomp, Pm_coor, Pp_comp, screen):

        self.Vp_e1_coor = Vec_arithmetic(self.Vr_coor, Pm_coor, -1)
        #(Vector(pseudo)_emergencepoint_coordinates -> Vp_e1_coor)

        self.Vp_e2_coor = Vec_arithmetic(self.Vr_coor, self.V_comp, 1)
        self.Vp_e2_coor = Vec_arithmetic(self.Vp_e2_coor, Pm_coor, -1)
        #(Vector(pseudo)_endpoint_coordinates -> Vp_e2_coor)

        self.Vp_p1_coor = Vec_FOP(self.Vp_e1_coor, Pv_ucomp)
        self.Vp_p2_coor = Vec_FOP(self.Vp_e2_coor, Pv_ucomp)

        #Constructing the coordinate system of the plane

        right = Vec_FOP(Pp_comp, Pv_ucomp)
        right = Unit_comp(right)

        up = Cross_product(right, Pv_ucomp)
        up = Unit_comp(up)

        #Converting the projected points into 2D coordinates

        self.Mod_2D_coor1 = [Dot_product(self.Vp_p1_coor, right), Dot_product(self.Vp_p1_coor, up)]
        self.Mod_2D_coor2 = [Dot_product(self.Vp_p2_coor, right), Dot_product(self.Vp_p2_coor, up)]

        scale = 0.15
        cx = 650
        cy = 300

        self.Screen_coor1 = [int(cx + self.Mod_2D_coor1[0] * scale), int(cy - self.Mod_2D_coor1[1] * scale)]
        self.Screen_coor2 = [int(cx + self.Mod_2D_coor2[0] * scale), int(cy - self.Mod_2D_coor2[1] * scale)]

        pygame.draw.line(screen, self.color, self.Screen_coor1, self.Screen_coor2, 2)
        pygame.draw.circle(screen, (255, 70, 70), self.Screen_coor1, 4)
        pygame.draw.circle(screen, (70, 255, 100), self.Screen_coor2, 4)

def Vec_arithmetic(V_1, V_2, arith_factor):
    new_v = [0, 0, 0]
    for i in range(0, 3):
        new_v[i] = V_1[i] + arith_factor * V_2[i]

    return new_v

def V_Mag(V_comp):
    V_mag_sq = 0
    for i in range(0, 3):
        V_mag_sq += V_comp[i] ** 2

    return V_mag_sq ** 0.5

def Unit_comp(V_comp):
    V_ucomp = [0, 0, 0]
    mag = V_Mag(V_comp)

    if mag < 0.0001:
        raise ValueError("Error")

    for j in range(0, 3):
        V_ucomp[j] = V_comp[j] / mag

    return V_ucomp

def Dot_product(V_1, V_2):
    dot_p = 0
    for i in range(0, 3):
        dot_p += V_1[i] * V_2[i]

    return dot_p

def Cross_product(V_1, V_2):
    return [V_1[1] * V_2[2] - V_1[2] * V_2[1],
            V_1[2] * V_2[0] - V_1[0] * V_2[2],
            V_1[0] * V_2[1] - V_1[1] * V_2[0]]


def Vec_FOP(Coor_1, Pv_ucomp):
    FOP_coor = [0, 0, 0]
    d = Dot_product(Coor_1, Pv_ucomp)

    for i in range(0, 3):
        FOP_coor[i] = Coor_1[i] - (Pv_ucomp[i] * d)

    return FOP_coor


if __name__ == '__main__':
    Sim_3D().run_Sim_3D()
