import pygame


"""
Drawing bottom, a line with multiple vectors to store x,y each x value in vector is updated 
every tick and moved to the left, the last value of vector is popped off every tick and a subsequent new vector
with different depth is added to the back
"""
def cm_to_ft(cm):
    return cm * 0.0328084


def fish_finder():
    # Initialize pygame
    pygame.init()

    # Create window
    WIDTH, HEIGHT = 800, 600
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("My Game")

    # Clock for controlling FPS
    clock = pygame.time.Clock()

    # Main game loop
    running = True
    while running:

        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False


        # Draw everything
        screen.fill((0, 0, 0))  # Black background
        
        points = [[0, 500], [250, 500], [450, 500], [650, 500], [WIDTH, 500]]
        for point in points:
            point[0] -= 1
        pygame.draw.lines(screen, (0, 255, 0), False, points, 3)

        # Update display
        pygame.display.flip()

        # Limit FPS
        clock.tick(10)

# Clean up
pygame.quit()

if __name__ == '__main__':
    fish_finder()