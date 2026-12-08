import pygame
import csv


"""
Drawing bottom, a line with multiple vectors to store x,y each x value in vector is updated 
every tick and moved to the left, the last value of vector is popped off every tick and a subsequent new vector
with different depth is added to the back
"""
def cm_to_ft(cm):
    return cm * 0.0328084

#max depth ~6m or 600cm
def cm_to_pixels(cm):
    max_cm = 300
    max_pix = 600
    pixel_y = (float(cm) / max_cm) * max_pix
    return pixel_y

def fish_finder():
    # Initialize pygame
    pygame.init()

    # Create window
    WIDTH, HEIGHT = 800, 600
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Fish finder")

    # Clock for controlling FPS
    clock = pygame.time.Clock()

    # Main game loop
    running = True
    
    #general start vector
    points = [[0, 550], [160, 550], [320, 550], [480, 550], [540,550], [WIDTH, 550]]

    #ideally replaced with a live data stream from bt_recieve
    with open("log.csv", "r") as data:
        #['Depth(cm)'],['lat'],['lon'],['gps_time']
        reader = csv.reader(data)
        #skip header
        row = next(reader)
        while running:
            try:
                row = next(reader)
            except StopIteration:
                data.seek(0)
                reader = csv.reader(data)

            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            # Draw everything
            screen.fill((0, 0, 0))  # Black background

            points.pop(0)
            for point in points:
                #move x value
                point[0] -= 160
            
            y = cm_to_pixels(row[0])
            points.append([WIDTH,y])

            pygame.draw.lines(screen, (0, 255, 0), False, points, 10)

            # Update display
            pygame.display.flip()

            # Limit FPS
            clock.tick(10)

    # Clean up
    pygame.quit()

if __name__ == '__main__':
    fish_finder()