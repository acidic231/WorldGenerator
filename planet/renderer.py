"""
OpenGL renderer for the hex sphere.

Uses the fixed-function pipeline (immediate mode) for simplicity.
A directional light gives the planet a lit look; tiles are flat-shaded
with a thin dark outline drawn at a slightly larger radius.
"""

import numpy as np
from OpenGL.GL import *
from OpenGL.GLU import *

from .sphere import HexSphere

# Tile colours — these will eventually be driven by terrain/biome data
_COLOR_HEX     = (0.28, 0.55, 0.90)   # ocean blue
_COLOR_PENT    = (0.85, 0.32, 0.32)   # red — easy to spot the 12 pentagons
_COLOR_OUTLINE = (0.05, 0.05, 0.10)


class PlanetRenderer:
    def __init__(self, sphere: HexSphere):
        self.sphere = sphere
        self.rotation_x: float = 20.0
        self.rotation_y: float = 0.0
        self.zoom: float = -3.0
        self._setup_gl()

    # ------------------------------------------------------------------
    def _setup_gl(self):
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LEQUAL)

        # Fixed-function lighting
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)

        glLightfv(GL_LIGHT0, GL_POSITION,  [2.0,  3.0, 4.0, 0.0])  # directional
        glLightfv(GL_LIGHT0, GL_DIFFUSE,   [1.0,  1.0, 1.0, 1.0])
        glLightfv(GL_LIGHT0, GL_AMBIENT,   [0.18, 0.18, 0.22, 1.0])
        glLightfv(GL_LIGHT0, GL_SPECULAR,  [0.0,  0.0, 0.0, 1.0])

        glShadeModel(GL_FLAT)
        glClearColor(0.04, 0.04, 0.09, 1.0)

    # ------------------------------------------------------------------
    def render(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        glTranslatef(0.0, 0.0, self.zoom)
        glRotatef(self.rotation_x, 1.0, 0.0, 0.0)
        glRotatef(self.rotation_y, 0.0, 1.0, 0.0)

        self._draw_tiles()
        self._draw_outlines()

    # ------------------------------------------------------------------
    def _draw_tiles(self):
        glEnable(GL_LIGHTING)
        glPolygonMode(GL_FRONT_AND_BACK, GL_FILL)
        glEnable(GL_POLYGON_OFFSET_FILL)
        glPolygonOffset(1.0, 1.0)

        glBegin(GL_TRIANGLES)
        for tile in self.sphere.tiles:
            color = _COLOR_PENT if tile.is_pentagon else _COLOR_HEX
            glColor3f(*color)
            glNormal3fv(tile.center)
            # Fan-triangulate the polygon
            v0 = tile.vertices[0]
            for i in range(1, len(tile.vertices) - 1):
                glVertex3fv(v0)
                glVertex3fv(tile.vertices[i])
                glVertex3fv(tile.vertices[i + 1])
        glEnd()

        glDisable(GL_POLYGON_OFFSET_FILL)

    # ------------------------------------------------------------------
    def _draw_outlines(self):
        glDisable(GL_LIGHTING)
        glColor3f(*_COLOR_OUTLINE)
        glLineWidth(1.0)

        # Slightly scale outlines outward so they sit above the filled faces
        SCALE = 1.002
        for tile in self.sphere.tiles:
            glBegin(GL_LINE_LOOP)
            for v in tile.vertices:
                glVertex3fv(v * SCALE)
            glEnd()

        glEnable(GL_LIGHTING)
