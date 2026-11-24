"""description"""

import itertools
import math
import random
import pygame
from constants import *
from state import State
import nea

def draw_rect(surface, colour, rect):
        pygame.draw.rect(surface, colour, rect)


def points_to_rect(point_a, point_b):
        start = (
                min(point_a[0], point_b[0]),
                min(point_a[1], point_b[1]),
        )
        end = (
                max(point_a[0], point_b[0]),
                max(point_a[1], point_b[1]),
        )
        dimentions = (end[0] - start[0], end[1] - start[1])
        return pygame.Rect(start, dimentions)


class Ant:
        x = 0
        y = 0
        wait_max = 0
        wait_left = wait_max
        flag = (0,0)
        flag_timer = 0
        state = nea.AntState.SearchingForFood

        # negative as normal ants should move away
        trail_conc = 1.0
        
        def __init__(self, x:float, y:float):
                self.x = float(x)
                self.y = float(y)
                #self.x = 20.5
                #self.y = 20.0
                

                angle = random.random()*2*math.pi
                #angle = math.pi/180*45
                self.vx = math.cos(angle)
                self.vy = math.sin(angle)
                #self.vx = 0.0
                #self.vy = 1.0
                #self.trail_conc = float(1.0)
        
        """Converts a dictionary into an ant. Assumes valid inputs."""
        def into(dictionary: dict):
                ant = Ant(0.0,0.0)
                ant.__dict__.update(dictionary)
                return ant


        def draw(self, surface):
                screen_width, screen_height = SCREEN_DIMENTIONS
                width = screen_width / WIDTH
                height = screen_height / HEIGHT
                rect = pygame.Rect(
                        width * self.x + SMALL,
                        height * self.y + SMALL,
                        width - 3 * SMALL,
                        height - 3 * SMALL,
                )
                draw_rect(surface, BROWN, rect)

        def __eq__(self, other):
                return (self.x == other.x) and (self.y == other.y)


class Wall:
        def __init__(self, *args):
                if len(args) == 1:
                        self.x = args[0][0]
                        self.y = args[0][1]
                elif len(args) == 2:
                        self.x = args[0]
                        self.y = args[1]
                else:
                        raise TypeError(
                                "invalid number of arguments"
                        )

        def draw(self, surface):
                screen_width, screen_height = SCREEN_DIMENTIONS
                width = screen_width / WIDTH
                height = screen_height / HEIGHT
                rect = pygame.Rect(
                        width * self.x - SMALL,
                        height * self.y - SMALL,
                        width + SMALL,
                        height + SMALL,
                )
                draw_rect(surface, DARK_GREY, rect)

        def to_raw(self):
                return (self.x, self.y)

        def __eq__(self, other):
                return (self.x == other.x) and (self.y == other.y)


class RenderState(State):
        def __init__(self, program):
                # todo
                self.tool = 0
                self.settings = program.settings
                program.walls = [
                        Wall(wall) for wall in program.walls
                ]

        def tick(self, program):
                self.draw(program)
                for event in program.events:
                        self.process_event(program, event)

                if self.tool == 0:
                        if pygame.mouse.get_pressed()[0]:
                                self.tick_draw_tool(program)
                        elif pygame.mouse.get_pressed()[2]:
                                self.tick_erase_tool(program)
                elif self.tool == 1:
                        if pygame.mouse.get_pressed()[0]:
                                self.tick_draw_ant_tool(program)
                        elif pygame.mouse.get_pressed()[2]:
                                self.tick_erase_ant_tool(program)
                return
                if pygame.mouse.get_pressed()[0]:
                        if self.tool == 1:
                                self.tick_draw_tool(program)
                        elif self.tool == 2:
                                self.tick_erase_tool(program)

        def process_event(self, program, event):
                if event.type == pygame.MOUSEWHEEL:
                        self.tool = max(
                                min(1, self.tool - event.y), 0
                        )
                elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_EQUALS:
                                program.settings.set_by_name(
                                        "radius",
                                        program.settings.get_by_name(
                                                "radius"
                                        )
                                        + 1,
                                )
                        elif event.key == pygame.K_MINUS:
                                program.settings.set_by_name(
                                        "radius",
                                        program.settings.get_by_name(
                                                "radius"
                                        )
                                        - 1,
                                )

        def get_affected_by_tool(self, program):
                x, y = self.get_mouse_grid_ref()
                radius = program.settings.get_by_name("radius")
                lower_x = x - math.floor(radius / 2)
                upper_x = x + math.ceil(radius / 2)
                lower_y = y - math.floor(radius / 2)
                upper_y = y + math.ceil(radius / 2)

                x_list = range(lower_x, upper_x)
                y_list = range(
                        lower_y,
                        upper_y,
                )
                return itertools.product(x_list, y_list)

        def get_mouse_grid_ref(self):
                x, y = pygame.mouse.get_pos()
                box_x = round(x / SCREEN_DIMENTIONS[0] * WIDTH)
                box_y = round(y / SCREEN_DIMENTIONS[1] * HEIGHT)
                return box_x, box_y

        def tick_draw_tool(self, program):
                for x, y in self.get_affected_by_tool(program):
                        wall = Wall(x, y)
                        if wall not in program.walls:
                                program.walls.append(wall)

        def tick_erase_tool(self, program):
                for x, y in self.get_affected_by_tool(program):
                        wall = Wall(x, y)
                        if wall in program.walls:
                                program.walls.remove(wall)

        def tick_draw_ant_tool(self, program):
                x, y = self.get_mouse_grid_ref()
                ant = Ant(x, y)
                if ant not in program.ants:
                        program.ants.append(ant)

        def tick_erase_ant_tool(self, program):
                x, y = self.get_mouse_grid_ref()
                ant = Ant(x, y)
                if ant in program.ants:
                        program.ants.remove(ant)

        def draw(self, program):
                # background
                program.screen.fill((255, 255, 255))

                for wall in program.walls:
                        wall.draw(program.screen)

                for ant in program.ants:
                        ant.draw(program.screen)

                self.draw_preview(program)

                pygame.display.flip()

        def draw_preview(self, program):
                surface = program.screen
                x, y = self.get_mouse_grid_ref()

                radius = program.settings.get_by_name("radius")

                if self.tool == 1:
                        radius = 1

                screen_width, screen_height = SCREEN_DIMENTIONS
                width = screen_width / WIDTH
                height = screen_height / HEIGHT
                lower_x = max(x - math.floor(radius / 2), 0) * width
                upper_x = (
                        min(x + math.ceil(radius / 2), WIDTH) * width
                )
                lower_y = max(y - math.floor(radius / 2), 0) * height
                upper_y = (
                        min(y + math.ceil(radius / 2), HEIGHT)
                        * height
                )

                points = (
                        (lower_x, lower_y),
                        (lower_x, upper_y),
                        (upper_x, upper_y),
                        (upper_x, lower_y),
                )

                point_pairs = (
                        (points[0], points[1]),
                        (points[1], points[2]),
                        (points[2], points[3]),
                        (points[3], points[0]),
                )

                for point_pair in point_pairs:
                        rect = points_to_rect(
                                point_pair[0], point_pair[1]
                        )
                        rect.x -= SMALL
                        rect.y -= SMALL
                        rect.w += SMALL * 2
                        rect.h += SMALL * 2
                        pygame.draw.rect(surface, BLACK, rect)


def draw_pheromones(ants,pheromones,k):
        draw = 1==1
        out = ""
        count = 0
        for x in range(len(pheromones[0])):
                if count > k+1:
                        pass#break
                for y in range(len(pheromones)):
                        item = pheromones[y][x]
                        if item>0.01 and draw:
                                out+=str(abs(int(item*10)))[0]
                        else:
                                out+="."
                out+="\n"
                count +=1
        lines = [list(line) for line in out.splitlines()]
        for ant in ants:
                try:
                        if ant.wait_left==0:
                                char = "@"
                        else:
                                char = "#"
                        lines[int(ant.y)][int(ant.x)] = char
                except Exception as e:
                       print(e)
        
        lines[0][0]="+"
        lines[0][1]="-"
        lines[1][0]="|"
        out = "\n".join(["".join(line) for line in lines[::-1]])
        print(out + "\n")

def decay(pheromones):
        for x in range(len(pheromones[0])):
                for y in range(len(pheromones)):
                        value =pheromones[x][y]
                        if value!=0:
                                pheromones[x][y]/=1.01
        return pheromones

def get_random_point():
        return random.randint(0,WIDTH-1),random.randint(0,HEIGHT-1)

if __name__ == "__main__":
        import nea, time
        
        clock =  pygame.time.Clock()
        pheromones = nea.init_pheromones()
        walls = []
        shift = 12
        
        #ant = Ant(10,0)
        #ant.vx = -0.9999419617420912
        #ant.vy = 0.010773724860899855
        #ants = [ant]

        ants = [Ant(get_random_point()[1],get_random_point()[0]) for i in range(6)]
        nea.init_logging(ants)
        #print([ant.__dict__ for ant in ants])
        #exit(0)
        k=500_000

        #ants,pheromones = nea.tick_n(k,ants,walls,pheromones)
        #exit(0)
        #ants,pheromones=nea.tick_n(275,ants,walls,pheromones)
        #ants= [Ant.into(x) for x in ants]
        for i in range(k):
                try:
                        ants,pheromones=nea.tick_n(1,ants,walls,pheromones)
                        ants= [Ant.into(x) for x in ants]
                        #print([ant.__dict__ for ant in ants])
                        #input()
                        #print(123456789)
                        draw_pheromones(ants, pheromones,k)
                        clock.tick(20)
                except Exception as e:
                        print(e)
                        break
                        #time.sleep(1)
                        try:
                                while True:
                                        pass
                        except:
                                pass
                #if i%2 == 0:
                #        pheromones=decay(pheromones)

                #print([ant.__dict__ for ant in ants])
        #print(done)
        #draw_pheromones(ants,pheromones,k)