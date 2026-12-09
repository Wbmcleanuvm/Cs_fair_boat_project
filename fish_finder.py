import pygame
import csv
"""
Drawing bottom, a line with multiple vectors to store x,y each x value in vector is updated 
every tick and moved to the left, the last value of vector is popped off every tick and a subsequent new vector
with different depth is added to the back
"""
def cm_to_ft(cm):
    return float(cm) * 0.0328084

#max depth ~6m or 600cm
def cm_to_pixels(cm):
    max_cm = 600
    max_pix = 700
    pixel_y = (float(cm) / max_cm) * max_pix
    print(pixel_y)
    return pixel_y

def detect_fish(vec,last):
    curr = vec[0]
    #all depths not including curr
    avg = sum(vec[1:]) / len(vec[1:])
    #no positive change, 
    if last - curr <= 0:
        return False
    #irregular depth change, must be something not on bottom
    if curr < .5 * avg and curr < .5 * last:
        return True
    return False
    
def fish_finder():
    # Initialize pygame
    pygame.init()

    # Create window
    WIDTH, HEIGHT = 800, 700
    TARGET_Y = 650

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Fish finder")

    # Clock for controlling FPS
    clock = pygame.time.Clock()

    running = True
    #general start vector, 20 points each measuring depth
    points = []
    x = 0
    ft = 0
    bot = 550
    cm_depths =  []
    fish = []
    offset = 0
    for i in range(21):
        points.append([x,bot])
        x += WIDTH/20

    font = pygame.font.Font(None, 36)

    #ideally replaced with a live data stream from bt_recieve
    with open("log.csv", "r") as data:
        #['Depth(cm)'],['lat'],['lon'],['gps_time']
        reader = csv.reader(data)
        #skip header
        row = next(reader)
        #fill vec with 3 starting depths
        for i in range(4):
            row = next(reader)
            cm_depths.append(float(row[0]))
        #init last var
        last = cm_depths[0]
        while running:
            try:
                #add next depth
                row = next(reader)
                cm_depths.append(float(row[0]))
            #restart reader if csv is at bottom
            except StopIteration:
                data.seek(0)
                reader = csv.reader(data)

            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            # Draw everything
            screen.fill((0, 0, 0))

            #convert y to pix, and create offset
            is_fish = detect_fish(cm_depths, last)
            y = cm_to_pixels(cm_depths[0])
            #dont add new depth to line
            if is_fish:
                cm_depths.pop(0)
                #add fish at depth to list
                fish.append([WIDTH,y])
            else:
                last = cm_depths.pop(0)
                offset = TARGET_Y - y
                points.pop(0)
                for point in points:
                    point[0] -= WIDTH/20
                ft = f'{cm_to_ft(cm_depths[0]):.3f}ft'
                points.append([WIDTH,y])


            depth = font.render(ft, True, (255, 255, 255))
            screen.blit(depth, (10, 10))

            draw_points = []
            #render points with offset to keep new values on screen
            for x, py in points:
                draw_points.append((x , py + offset))

            #update fish vector for if they go off screen
            new_fish = []
            for vec in fish:
                vec[0] -= WIDTH / 20
                if vec[0] >= 0:
                    new_fish.append(vec)
            fish = new_fish
            
            #draws color under the line
            fill_points = draw_points.copy()
            # Add bottom-right corner
            fill_points.append((points[-1][0], HEIGHT))
            # Add bottom-left corner
            fill_points.append((points[0][0], HEIGHT))
                
            pygame.draw.polygon(screen, (0, 9, 194), fill_points)
            pygame.draw.lines(screen, (0, 255, 0), False, draw_points, 5)
            for x,y in fish:
                pygame.draw.circle(screen, (255, 0, 0), (x, y + offset - 200),10)

            pygame.display.flip()

            # 5 new values
            clock.tick(5)
    pygame.quit()

if __name__ == '__main__':
    fish_finder()