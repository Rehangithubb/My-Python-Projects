import pygame, math

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((1300, 600))
        self.clock = pygame.time.Clock()
        self.new_game()

    def new_game(self):
        self.G_const = 0.2
        self.bodies = []

        self.zoom_factor = 0.3
        self.speed_factor = 0.1

        self.scr_o_d = 4
        self.scr_o_x, self.scr_o_y = 0, 0

        self.run_bool = True
        self.C_s1 = Body(800, 200000, (30000, 40000), (200, 100, 50), (3, -4))
        self.C_s2 = Body(2000, 10000000, (600, 300), (200, 100, 50), (0, 0))
        self.C_s3 = Body(740, 300000, (-20000, 30000), (200, 20, 20), (3, 2))

        self.rocket = Rocket((33000, 40000), (3, -4))

        self.bodies.append(self.C_s1)
        self.bodies.append(self.C_s2)
        self.bodies.append(self.C_s3)

        self.lock_in = False

    def draw(self):
        self.screen.fill((0, 0, 0))
        pygame.display.set_caption(f'{self.clock.get_fps() :.0f}, speed factor :- {self.speed_factor}')
        [body.draw(self.screen, (self.scr_o_x, self.scr_o_y), self.zoom_factor) for body in self.bodies]
        self.rocket.draw(self.screen, (self.scr_o_x, self.scr_o_y), self.zoom_factor)

    def update(self):
        pygame.display.update()
        self.clock.tick(30)
        dis = ((self.C_s1.x_pos - self.C_s2.x_pos)**2 + (self.C_s1.y_pos - self.C_s2.y_pos)**2)**0.5

        self.scr_o_d = 4 / self.zoom_factor

        if self.lock_in:
            self.scr_o_x = self.rocket.x_pos - 650
            self.scr_o_y = self.rocket.y_pos - 300

        [body.update(self.G_const, self.bodies, self.speed_factor) for body in self.bodies]
        self.rocket.update(self.G_const, self.bodies, self.speed_factor)

    def check_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.run_bool = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    self.speed_factor += 0.3
                if event.key == pygame.K_o:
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

            if key[pygame.K_n]:
                self.rocket.v_x -= 0.3 * math.sin(self.rocket.rot_a)
                self.rocket.v_y += 0.3 * math.cos(self.rocket.rot_a)
            if key[pygame.K_m]:
                self.rocket.v_x += 0.3 * math.sin(self.rocket.rot_a)
                self.rocket.v_y -= 0.3 * math.cos(self.rocket.rot_a)
                

            if key[pygame.K_k]:
                self.rocket.rot_a += 0.03
            if key[pygame.K_j]:
                self.rocket.rot_a -= 0.03

            if key[pygame.K_l]:
                self.lock_in = True
            if key[pygame.K_h]:
                self.lock_in = False
                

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

        self.trial = []
        self.t_counter = 0

    def draw(self, screen, screen_offset, zoom_factor):
        if not self.kill:
            pygame.draw.circle(screen, self.colour, self.get_rel_pos((self.x_pos, self.y_pos), 
                screen_offset, zoom_factor), self.radius * zoom_factor)

        for i in range(len(self.trial)):
            if i > 1:
                pygame.draw.line(screen, ([250 * i/len(self.trial)]*3), self.get_rel_pos(self.trial[i], 
            screen_offset, zoom_factor), self.get_rel_pos(self.trial[i - 1], screen_offset, zoom_factor), 1)

    def get_rel_pos(self, pos, screen_offset, zoom_factor):
        x_relc_pos = (pos[0] - screen_offset[0] - 650) * zoom_factor + 650
        y_relc_pos = (pos[1] - screen_offset[1] - 300) * zoom_factor + 300

        return (x_relc_pos, y_relc_pos)

    def update(self, const, bodies, speed_factor):
        if not self.kill:
            for body in bodies:
                if body != self and not body.kill:
                    a_net = const * body.mass/(
                        (self.x_pos - body.x_pos)**2 + (self.y_pos - body.y_pos)**2
                    ) * speed_factor

                    theta = math.atan2(self.y_pos - body.y_pos, self.x_pos - body.x_pos)

                    a_x = a_net * math.cos(theta)
                    a_y = a_net * math.sin(theta)

                    self.v_x -= a_x 
                    self.v_y -= a_y

                    self.x_pos += self.v_x * speed_factor
                    self.y_pos += self.v_y * speed_factor

                    if ((self.x_pos - body.x_pos) ** 2 + (self.y_pos - body.y_pos) ** 2) ** 0.5 < self.radius + body.radius:
                        if self.mass < body.mass:
                            self.kill = True

        self.t_counter += 0.01 * speed_factor

        if self.t_counter >= 0.5:
            self.trial.append((self.x_pos, self.y_pos))
            self.t_counter = 0



class Rocket:
    def __init__(self, posi, init_vel):
        self.x_pos = posi[0]
        self.y_pos = posi[1]
        self.v_x = init_vel[0]
        self.v_y = init_vel[1]
        self.kill = False
        self.rot_a = 0
        self.radius = 10

    def update(self, const, bodies, speed_factor):
            for body in bodies:
                if not body.kill:
                    a_net = const * body.mass/(
                        (self.x_pos - body.x_pos)**2 + (self.y_pos - body.y_pos)**2
                    ) * speed_factor

                    theta = math.atan2(self.y_pos - body.y_pos, self.x_pos - body.x_pos)

                    a_x = a_net * math.cos(theta)
                    a_y = a_net * math.sin(theta)

                    self.v_x -= a_x 
                    self.v_y -= a_y

                    self.x_pos += self.v_x * speed_factor
                    self.y_pos += self.v_y * speed_factor

                    
                            
    def draw(self, screen, screen_offset, zoom_factor):
        if not self.kill:
            x_relc_pos = (self.x_pos - screen_offset[0] - 650) * zoom_factor
            y_relc_pos = (self.y_pos - screen_offset[1] - 300) * zoom_factor
            pygame.draw.rect(screen, (233, 233, 233), 
                (x_relc_pos + 650, y_relc_pos + 300, 10 * zoom_factor, 20 * zoom_factor))
            pygame.draw.line(screen, (233, 233, 233), 
                (x_relc_pos + 650 + self.radius * 3 * math.sin(self.rot_a), 
                 y_relc_pos + 300 - self.radius * 3 * math.cos(self.rot_a)), (x_relc_pos + 650,y_relc_pos + 300))
            #pygame.draw.polygon(screen, (200, 200, 200), 
            #    [(self.radius * math.cos(math.pi/2 + self.rot_a), self.radius* math.sin(math.pi/2 + self.rot_a)), 
            #    (self.radius * math.cos(5*math.pi/6 + self.rot_a), self.radius * math.cos(5*math.pi/6 + self.rot_a)), 
            #    (self.radius * math.cos(7*math.pi/6 + self.rot_a), self.radius * math.sin(7*math.pi/6 + self.rot_a))])

    


if __name__ == '__main__':
    Game().run_game()
