"""
Hexagonal sphere built as a Goldberg polyhedron.

Algorithm:
  1. Start with an icosahedron.
  2. Binary-subdivide each triangle `subdivisions` times, projecting new
     midpoints onto the unit sphere.
  3. Build the dual mesh — each original vertex becomes a hex/pent tile whose
     polygon vertices are the centroids of the surrounding triangles.

Result: 12 pentagonal tiles + (10·4^n − 10) hexagonal tiles.
  n=3 → 642 tiles   (fast, good for testing)
  n=4 → 2562 tiles  (default, good simulation resolution)
  n=5 → 10242 tiles (high detail, slower)
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List

PHI = (1.0 + np.sqrt(5.0)) / 2.0

# Icosahedron — 12 vertices normalized to unit sphere
_RAW = np.array([
    [-1,  PHI,  0], [ 1,  PHI,  0],
    [-1, -PHI,  0], [ 1, -PHI,  0],
    [ 0, -1,  PHI], [ 0,  1,  PHI],
    [ 0, -1, -PHI], [ 0,  1, -PHI],
    [ PHI,  0, -1], [ PHI,  0,  1],
    [-PHI,  0, -1], [-PHI,  0,  1],
], dtype=np.float64)
_ICO_VERTS = _RAW / np.linalg.norm(_RAW[0])

_ICO_FACES = [
    [0, 11,  5], [0,  5,  1], [0,  1,  7], [0,  7, 10], [0, 10, 11],
    [1,  5,  9], [5, 11,  4], [11, 10,  2], [10,  7,  6], [7,  1,  8],
    [3,  9,  4], [3,  4,  2], [3,  2,  6], [3,  6,  8], [3,  8,  9],
    [4,  9,  5], [2,  4, 11], [6,  2, 10], [8,  6,  7], [9,  8,  1],
]


@dataclass
class Tile:
    center: np.ndarray           # Unit-sphere position (the tile's "centre")
    vertices: List[np.ndarray]   # Ordered polygon corners (on sphere surface)
    is_pentagon: bool
    index: int = 0
    neighbors: List[int] = field(default_factory=list)


class HexSphere:
    """Hexagonal sphere (Goldberg polyhedron)."""

    def __init__(self, subdivisions: int = 4):
        verts = list(_ICO_VERTS)
        faces = [list(f) for f in _ICO_FACES]

        for _ in range(subdivisions):
            verts, faces = _subdivide(verts, faces)

        self._verts = np.array(verts, dtype=np.float64)
        self._faces = faces
        self._tiles: List[Tile] = self._build_dual()

    # ------------------------------------------------------------------
    def _build_dual(self) -> List[Tile]:
        n_verts = len(self._verts)

        # Face centroid projected onto unit sphere → dual vertex
        face_centers = np.array([
            _normalize(self._verts[f[0]] + self._verts[f[1]] + self._verts[f[2]])
            for f in self._faces
        ])

        # Per-vertex: which faces contain it?
        vert_faces: List[List[int]] = [[] for _ in range(n_verts)]
        for fi, f in enumerate(self._faces):
            for vi in f:
                vert_faces[vi].append(fi)

        # Per-vertex adjacency (for neighbor list)
        adj: List[set] = [set() for _ in range(n_verts)]
        for f in self._faces:
            a, b, c = f
            adj[a].update((b, c))
            adj[b].update((a, c))
            adj[c].update((a, b))

        tiles: List[Tile] = []
        for vi in range(n_verts):
            ordered_faces = _sort_faces_around(
                self._verts[vi], vert_faces[vi], face_centers
            )
            poly_verts = [face_centers[fi] for fi in ordered_faces]
            tiles.append(Tile(
                center=self._verts[vi],
                vertices=poly_verts,
                is_pentagon=(len(poly_verts) == 5),
                index=vi,
                neighbors=sorted(adj[vi]),
            ))

        return tiles

    # ------------------------------------------------------------------
    @property
    def tiles(self) -> List[Tile]:
        return self._tiles

    @property
    def tile_count(self) -> int:
        return len(self._tiles)

    @property
    def pentagon_count(self) -> int:
        return sum(1 for t in self._tiles if t.is_pentagon)

    @property
    def hexagon_count(self) -> int:
        return sum(1 for t in self._tiles if not t.is_pentagon)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _normalize(v: np.ndarray) -> np.ndarray:
    return v / np.linalg.norm(v)


def _subdivide(verts: list, faces: list):
    midcache: dict = {}
    new_faces: list = []

    def get_mid(i: int, j: int) -> int:
        key = (min(i, j), max(i, j))
        if key not in midcache:
            mid = _normalize(verts[i] + verts[j])
            midcache[key] = len(verts)
            verts.append(mid)
        return midcache[key]

    for a, b, c in faces:
        ab = get_mid(a, b)
        bc = get_mid(b, c)
        ca = get_mid(c, a)
        new_faces += [[a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]]

    return verts, new_faces


def _sort_faces_around(
    center: np.ndarray, face_indices: list, face_centers: np.ndarray
) -> list:
    """Return face_indices sorted counter-clockwise around `center`."""
    # Build a local tangent-plane basis at `center`
    up = np.array([0.0, 1.0, 0.0])
    if abs(np.dot(center, up)) > 0.9:
        up = np.array([1.0, 0.0, 0.0])
    t1 = _normalize(np.cross(center, up))
    t2 = np.cross(center, t1)

    def angle(fi: int) -> float:
        d = face_centers[fi] - center
        return float(np.arctan2(np.dot(d, t2), np.dot(d, t1)))

    return sorted(face_indices, key=angle)
