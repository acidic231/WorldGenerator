"""
World Generator — entry point.

Controls:
  Left-drag   Rotate planet
  Scroll      Zoom in/out
  Esc / Q     Quit
"""

import sys
import pygame
from pygame.locals import DOUBLEBUF, OPENGL, QUIT, KEYDOWN, K_ESCAPE, K_q
from pygame.locals import MOUSEBUTTONDOWN, MOUSEBUTTONUP, MOUSEMOTION
from OpenGL.GL import glMatrixMode, glLoadIdentity, GL_PROJECTION, GL_MODELVIEW
from OpenGL.GLU import gluPerspective

from planet.sphere import HexSphere
from planet.renderer import PlanetRenderer

WINDOW_W, WINDOW_H = 1280, 720
SUBDIVISIONS = 4        # 2562 tiles; try 3 (642) for speed or 5 (10242) for detail
ROTATE_SPEED = 0.4      # degrees per pixel of mouse drag
ZOOM_STEP    = 0.15


def main():
    pygame.init()
    pygame.display.set_caption("World Generator")
    pygame.display.set_mode((WINDOW_W, WINDOW_H), DOUBLEBUF | OPENGL)

    # Projection matrix
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(45.0, WINDOW_W / WINDOW_H, 0.1, 100.0)
    glMatrixMode(GL_MODELVIEW)

    print(f"Building hex sphere (subdivisions={SUBDIVISIONS})…")
    sphere = HexSphere(subdivisions=SUBDIVISIONS)
    print(
        f"  {sphere.tile_count} tiles  "
        f"({sphere.hexagon_count} hexagons + {sphere.pentagon_count} pentagons)"
    )

    renderer = PlanetRenderer(sphere)

    dragging = False
    last_mouse = (0, 0)
    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == KEYDOWN:
                if event.key in (K_ESCAPE, K_q):
                    pygame.quit()
                    sys.exit()

            elif event.type == MOUSEBUTTONDOWN:
                if event.button == 1:
                    dragging = True
                    last_mouse = event.pos
                elif event.button == 4:   # scroll up → zoom in
                    renderer.zoom = min(renderer.zoom + ZOOM_STEP, -1.5)
                elif event.button == 5:   # scroll down → zoom out
                    renderer.zoom = max(renderer.zoom - ZOOM_STEP, -10.0)

            elif event.type == MOUSEBUTTONUP:
                if event.button == 1:
                    dragging = False

            elif event.type == MOUSEMOTION and dragging:
                dx = event.pos[0] - last_mouse[0]
                dy = event.pos[1] - last_mouse[1]
                renderer.rotation_y += dx * ROTATE_SPEED
                renderer.rotation_x += dy * ROTATE_SPEED
                last_mouse = event.pos

        renderer.render()
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()
