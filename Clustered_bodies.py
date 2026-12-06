import pygame, math

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((1300, 600))
        self.clock = pygame.time.Clock()
        self.new_game()

    def new_game(self):
        self.G_const = 0.5
        self.bodies = []

        self.zoom_factor = 1
        self.speed_factor = 0.02

        self.scr_o_d = 4
        self.scr_o_x, self.scr_o_y = 0, 0

        self.run_bool = True
        #self.C_s1 = Body(10, 400, (600, 200), (200, 100, 50), (1.5, 0))
        self.C_s2 = Body(20000, 3000, (20000, 10000), (200, 100, 50), (0, 0))
        self.C_s3 = Body(4000, 1000, (600, 300), (10, 100, 200), (0, 0))

        #self.bodies.append(self.C_s1)
        self.bodies.append(self.C_s2)
        self.bodies.append(self.C_s3)

    def draw(self):
        self.screen.fill((0, 0, 0))
        pygame.display.set_caption(f'{self.clock.get_fps() :.0f}, speed factor :- {self.speed_factor}')
        [body.draw(self.screen, (self.scr_o_x, self.scr_o_y), self.zoom_factor) for body in self.bodies]

    def update(self):
        pygame.display.update()
        self.clock.tick(30)

        self.scr_o_d = 4 / self.zoom_factor

        [body.update(self.G_const, self.bodies, self.speed_factor) for body in self.bodies]

    def check_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.run_bool = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    self.speed_factor += 0.3
                if event.key == pygame.K_l:
                    self.speed_factor -= 0.3

            key = pygame.key.get_pressed()

            if key[pygame.K_a]:
                self.scr_o_x -= self.scr_o_d
            if key[pygame.K_d]:
                self.scr_o_x += self.scr_o_d
            if key[pygame.K_w]:
                self.scr_o_y -= self.scr_o_d
            if key[pygame.K_s]:
                self.scr_o_y += self.scr_o_d

            if key[pygame.K_q]:
                self.zoom_factor *= 0.95
            if key[pygame.K_e]:
                self.zoom_factor *= 1/0.95

    def run_game(self):
        while self.run_bool:
            self.update()
            self.draw()
            self.check_events()


class Body:
    def __init__(self, radius, mass, pos, colour, init_vel):
        self.radius = radius
        self.mass = mass
        self.x_pos, self.y_pos = pos[0], pos[1]
        self.colour = colour
        self.v_x, self.v_y = init_vel[0], init_vel[1]
        self.kill = False
        self.create_self()

    def create_self(self):
        self.elements = []
        self.get_elements()

    def get_elements(self): # have to redefine and refine the process
        for y in range(1, round(self.mass ** 0.25)):
            for x in range(1, round(self.mass ** 0.25)):
                self.elements.append(Element((self.x_pos + (((self.mass ** 0.25)/2 - x) * self.radius / (self.mass ** 0.5)), 
                        self.y_pos + (((self.mass ** 0.25)/2 - y) * self.radius / (self.mass ** 0.5))), self.colour,
                          (self.v_x, self.v_y), self.radius / (self.mass ** 0.5), self.mass ** 0.5))

    def draw(self, screen, screen_offset, zoom_factor):
        [element.draw(screen, screen_offset, zoom_factor) for element in self.elements]

    def update(self, const, bodies, speed_factor):
        [element.update(const, bodies, speed_factor) for element in self.elements]


class Element:
    def __init__(self, pos, colour, init_vel, radius, mass):
        self.x_pos, self.y_pos = pos[0], pos[1]
        self.v_x, self.v_y = init_vel[0], init_vel[1]
        self.colour = colour
        self.radius = radius
        self.mass = mass

    def draw(self, screen, screen_offset, zoom_factor):
        x_relc_pos = (self.x_pos - screen_offset[0] - 650) * zoom_factor
        y_relc_pos = (self.y_pos - screen_offset[1] - 300) * zoom_factor
        pygame.draw.circle(screen, self.colour, 
            (x_relc_pos + 650, y_relc_pos + 300), self.radius * zoom_factor)

    def update(self, const, bodies, speed_factor):
        for body in bodies:
            for element in body.elements:
                if element != self:
                        dist_sq = (self.x_pos - element.x_pos)**2 + (self.y_pos - element.y_pos)**2

                        if dist_sq ** 0.5 > self.radius + element.radius:
                            a_net = const * element.mass / dist_sq * speed_factor

                            theta = math.atan2(self.y_pos - body.y_pos, self.x_pos - body.x_pos)

                            a_x = a_net * math.cos(theta)
                            a_y = a_net * math.sin(theta)

                            self.v_x -= a_x 
                            self.v_y -= a_y

                            self.x_pos += self.v_x * speed_factor
                            self.y_pos += self.v_y * speed_factor




if __name__ == '__main__':
    Game().run_game()