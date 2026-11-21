"""
generate_vanguard_ar.py - High-Detail Tactical Vanguard AR Model Generator
Generates clean, beveled, properly UV-mapped Wavefront OBJ models for Godot 4:
1. vanguard_ar_metal.obj    - Anodized gunmetal upper/lower receiver, barrel, picatinny rail, muzzle
2. vanguard_ar_polymer.obj  - Stippled polymer ergonomic grip, 30-round PMAG, and tactical stock
3. vanguard_ar_optic.obj    - Holographic sight housing, windage dials, lens mounts
4. vanguard_ar_lens.obj     - Optical glass lenses
"""

import math
import os
import numpy as np


class MeshBuilder:
    def __init__(self):
        self.vertices = []
        self.normals = []
        self.uvs = []
        self.faces = []

    def add_vertex(self, x, y, z):
        self.vertices.append((float(x), float(y), float(z)))
        return len(self.vertices)

    def add_normal(self, nx, ny, nz):
        l = math.sqrt(nx*nx + ny*ny + nz*nz)
        if l > 1e-6:
            nx, ny, nz = nx/l, ny/l, nz/l
        else:
            nx, ny, nz = 0.0, 1.0, 0.0
        self.normals.append((float(nx), float(ny), float(nz)))
        return len(self.normals)

    def add_uv(self, u, v):
        self.uvs.append((float(u), float(v)))
        return len(self.uvs)

    def add_quad(self, v1, v2, v3, v4, n, u1=(0,0), u2=(1,0), u3=(1,1), u4=(0,1)):
        # v1, v2, v3, v4 are 1-based vertex indices
        nid = self.add_normal(*n)
        uv1 = self.add_uv(*u1)
        uv2 = self.add_uv(*u2)
        uv3 = self.add_uv(*u3)
        uv4 = self.add_uv(*u4)
        # Face is list of (v_idx, uv_idx, norm_idx)
        self.faces.append([(v1, uv1, nid), (v2, uv2, nid), (v3, uv3, nid)])
        self.faces.append([(v1, uv1, nid), (v3, uv3, nid), (v4, uv4, nid)])

    def add_tri(self, v1, v2, v3, n, u1=(0,0), u2=(1,0), u3=(1,1)):
        nid = self.add_normal(*n)
        uv1 = self.add_uv(*u1)
        uv2 = self.add_uv(*u2)
        uv3 = self.add_uv(*u3)
        self.faces.append([(v1, uv1, nid), (v2, uv2, nid), (v3, uv3, nid)])

    def add_box(self, center, size, rot_y=0.0):
        cx, cy, cz = center
        dx, dy, dz = size[0]*0.5, size[1]*0.5, size[2]*0.5

        # 8 corners
        local_pts = [
            (-dx, -dy, -dz),
            ( dx, -dy, -dz),
            ( dx,  dy, -dz),
            (-dx,  dy, -dz),
            (-dx, -dy,  dz),
            ( dx, -dy,  dz),
            ( dx,  dy,  dz),
            (-dx,  dy,  dz),
        ]

        cos_r = math.cos(rot_y)
        sin_r = math.sin(rot_y)

        v_ids = []
        for lx, ly, lz in local_pts:
            rx = lx * cos_r + lz * sin_r + cx
            ry = ly + cy
            rz = -lx * sin_r + lz * cos_r + cz
            v_ids.append(self.add_vertex(rx, ry, rz))

        # Normals rotated
        def rot_n(nx, ny, nz):
            return (nx * cos_r + nz * sin_r, ny, -nx * sin_r + nz * cos_r)

        # -Z face (front)
        self.add_quad(v_ids[0], v_ids[3], v_ids[2], v_ids[1], rot_n(0, 0, -1))
        # +Z face (back)
        self.add_quad(v_ids[5], v_ids[6], v_ids[7], v_ids[4], rot_n(0, 0, 1))
        # -X face (left)
        self.add_quad(v_ids[4], v_ids[7], v_ids[3], v_ids[0], rot_n(-1, 0, 0))
        # +X face (right)
        self.add_quad(v_ids[1], v_ids[2], v_ids[6], v_ids[5], rot_n(1, 0, 0))
        # +Y face (top)
        self.add_quad(v_ids[3], v_ids[7], v_ids[6], v_ids[2], rot_n(0, 1, 0))
        # -Y face (bottom)
        self.add_quad(v_ids[4], v_ids[0], v_ids[1], v_ids[5], rot_n(0, -1, 0))

    def add_chamfered_box(self, center, size, chamfer=0.005):
        # Adds a box with 45-degree chamfers on the 4 longitudinal edges
        cx, cy, cz = center
        dx, dy, dz = size[0]*0.5, size[1]*0.5, size[2]*0.5
        c = min(chamfer, dx*0.4, dy*0.4)

        # 8 octagonal vertices on front face (-dz) and 8 on back face (+dz)
        # Clockwise starting top-left
        poly_2d = [
            (-dx + c,  dy),
            ( dx - c,  dy),
            ( dx,      dy - c),
            ( dx,     -dy + c),
            ( dx - c, -dy),
            (-dx + c, -dy),
            (-dx,     -dy + c),
            (-dx,      dy - c),
        ]

        front_v = [self.add_vertex(px + cx, py + cy, cz - dz) for px, py in poly_2d]
        back_v  = [self.add_vertex(px + cx, py + cy, cz + dz) for px, py in poly_2d]

        # Front cap (-Z)
        nid_front = self.add_normal(0, 0, -1)
        c_front = self.add_vertex(cx, cy, cz - dz)
        for i in range(8):
            nxt = (i + 1) % 8
            uv1 = self.add_uv(0.5, 0.5)
            uv2 = self.add_uv(poly_2d[i][0]/dx*0.5 + 0.5, poly_2d[i][1]/dy*0.5 + 0.5)
            uv3 = self.add_uv(poly_2d[nxt][0]/dx*0.5 + 0.5, poly_2d[nxt][1]/dy*0.5 + 0.5)
            self.faces.append([(c_front, uv1, nid_front), (front_v[nxt], uv3, nid_front), (front_v[i], uv2, nid_front)])

        # Back cap (+Z)
        nid_back = self.add_normal(0, 0, 1)
        c_back = self.add_vertex(cx, cy, cz + dz)
        for i in range(8):
            nxt = (i + 1) % 8
            uv1 = self.add_uv(0.5, 0.5)
            uv2 = self.add_uv(poly_2d[i][0]/dx*0.5 + 0.5, poly_2d[i][1]/dy*0.5 + 0.5)
            uv3 = self.add_uv(poly_2d[nxt][0]/dx*0.5 + 0.5, poly_2d[nxt][1]/dy*0.5 + 0.5)
            self.faces.append([(c_back, uv1, nid_back), (back_v[i], uv2, nid_back), (back_v[nxt], uv3, nid_back)])

        # 8 side faces
        normals_8 = [
            ( 0,  1, 0),
            ( 1,  1, 0),
            ( 1,  0, 0),
            ( 1, -1, 0),
            ( 0, -1, 0),
            (-1, -1, 0),
            (-1,  0, 0),
            (-1,  1, 0),
        ]

        for i in range(8):
            nxt = (i + 1) % 8
            self.add_quad(front_v[i], front_v[nxt], back_v[nxt], back_v[i], normals_8[i])

    def add_cylinder(self, center, radius, length, axis="z", segments=16):
        cx, cy, cz = center
        hl = length * 0.5

        angles = [2.0 * math.pi * i / segments for i in range(segments)]
        ring_a = []
        ring_b = []

        for a in angles:
            ca = math.cos(a) * radius
            sa = math.sin(a) * radius
            if axis == "z":
                ring_a.append(self.add_vertex(cx + ca, cy + sa, cz - hl))
                ring_b.append(self.add_vertex(cx + ca, cy + sa, cz + hl))
            elif axis == "y":
                ring_a.append(self.add_vertex(cx + ca, cy - hl, cz + sa))
                ring_b.append(self.add_vertex(cx + ca, cy + hl, cz + sa))
            else: # x
                ring_a.append(self.add_vertex(cx - hl, cy + ca, cz + sa))
                ring_b.append(self.add_vertex(cx + hl, cy + ca, cz + sa))

        # Side quads with smoothed per-vertex normals
        for i in range(segments):
            nxt = (i + 1) % segments
            ca1, sa1 = math.cos(angles[i]), math.sin(angles[i])
            ca2, sa2 = math.cos(angles[nxt]), math.sin(angles[nxt])

            if axis == "z":
                n1 = self.add_normal(ca1, sa1, 0)
                n2 = self.add_normal(ca2, sa2, 0)
            elif axis == "y":
                n1 = self.add_normal(ca1, 0, sa1)
                n2 = self.add_normal(ca2, 0, sa2)
            else:
                n1 = self.add_normal(0, ca1, sa1)
                n2 = self.add_normal(0, ca2, sa2)

            u1 = self.add_uv(float(i)/segments, 0.0)
            u2 = self.add_uv(float(i+1)/segments, 0.0)
            u3 = self.add_uv(float(i+1)/segments, 1.0)
            u4 = self.add_uv(float(i)/segments, 1.0)

            # Quad: a[i], a[nxt], b[nxt], b[i]
            self.faces.append([(ring_a[i], u1, n1), (ring_a[nxt], u2, n2), (ring_b[nxt], u3, n2)])
            self.faces.append([(ring_a[i], u1, n1), (ring_b[nxt], u3, n2), (ring_b[i], u4, n1)])

        # End caps
        if axis == "z":
            cap_a_norm = self.add_normal(0, 0, -1)
            cap_b_norm = self.add_normal(0, 0, 1)
            c_a = self.add_vertex(cx, cy, cz - hl)
            c_b = self.add_vertex(cx, cy, cz + hl)
        elif axis == "y":
            cap_a_norm = self.add_normal(0, -1, 0)
            cap_b_norm = self.add_normal(0, 1, 0)
            c_a = self.add_vertex(cx, cy - hl, cz)
            c_b = self.add_vertex(cx, cy + hl, cz)
        else:
            cap_a_norm = self.add_normal(-1, 0, 0)
            cap_b_norm = self.add_normal(1, 0, 0)
            c_a = self.add_vertex(cx - hl, cy, cz)
            c_b = self.add_vertex(cx + hl, cy, cz)

        for i in range(segments):
            nxt = (i + 1) % segments
            u_c = self.add_uv(0.5, 0.5)
            u1 = self.add_uv(math.cos(angles[i])*0.5 + 0.5, math.sin(angles[i])*0.5 + 0.5)
            u2 = self.add_uv(math.cos(angles[nxt])*0.5 + 0.5, math.sin(angles[nxt])*0.5 + 0.5)
            # Cap A (counter-clockwise looking from outside)
            self.faces.append([(c_a, u_c, cap_a_norm), (ring_a[nxt], u2, cap_a_norm), (ring_a[i], u1, cap_a_norm)])
            # Cap B
            self.faces.append([(c_b, u_c, cap_b_norm), (ring_b[i], u1, cap_b_norm), (ring_b[nxt], u2, cap_b_norm)])

    def write_obj(self, filepath):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("# Godot 4 High-Detail Viewmodel Mesh\n")
            for v in self.vertices:
                f.write(f"v {v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")
            for vt in self.uvs:
                f.write(f"vt {vt[0]:.6f} {vt[1]:.6f}\n")
            for vn in self.normals:
                f.write(f"vn {vn[0]:.6f} {vn[1]:.6f} {vn[2]:.6f}\n")
            for face in self.faces:
                f_str = " ".join([f"{v}/{vt}/{vn}" for v, vt, vn in face])
                f.write(f"f {f_str}\n")
        print(f"Exported {filepath}: {len(self.vertices)} verts, {len(self.faces)} tris.")


def build_vanguard_ar():
    metal = MeshBuilder()
    polymer = MeshBuilder()
    optic = MeshBuilder()
    lens = MeshBuilder()

    # =========================================================================
    # 1. METAL COMPONENTS (Receiver, Barrel, Rail, Buffer Tube, Muzzle)
    # =========================================================================

    # Upper Receiver (Octagonal chamfered)
    metal.add_chamfered_box(center=(0.0, 0.025, -0.09), size=(0.046, 0.054, 0.22), chamfer=0.007)
    # Lower Receiver
    metal.add_chamfered_box(center=(0.0, -0.022, -0.06), size=(0.042, 0.044, 0.18), chamfer=0.005)
    # Magwell flare
    metal.add_chamfered_box(center=(0.0, -0.052, -0.13), size=(0.044, 0.038, 0.08), chamfer=0.004)

    # Shell Deflector Bump (Right side)
    metal.add_box(center=(0.026, 0.028, -0.04), size=(0.012, 0.020, 0.024))
    # Ejection Port Plate
    metal.add_box(center=(0.024, 0.028, -0.10), size=(0.004, 0.022, 0.065))
    # Forward Assist Housing (Right angled)
    metal.add_box(center=(0.028, 0.034, -0.01), size=(0.014, 0.016, 0.035))

    # Trigger Guard Loop
    metal.add_box(center=(0.0, -0.068, -0.05), size=(0.018, 0.006, 0.065))
    # Match Trigger
    metal.add_box(center=(0.0, -0.050, -0.05), size=(0.006, 0.024, 0.012))

    # Top Picatinny Rail Base
    metal.add_box(center=(0.0, 0.056, -0.21), size=(0.022, 0.010, 0.44))
    # Picatinny Rail Slots (teeth) - 20 realistic cutouts
    for i in range(20):
        z_pos = -0.01 - i * 0.021
        metal.add_box(center=(0.0, 0.062, z_pos), size=(0.023, 0.005, 0.008))

    # M-LOK Tactical Handguard (Octagonal extruded tube around barrel)
    metal.add_chamfered_box(center=(0.0, 0.022, -0.32), size=(0.048, 0.050, 0.24), chamfer=0.009)
    # M-LOK Side Vents (Embossed ventilation cooling ribs)
    for i in range(4):
        z_v = -0.23 - i * 0.055
        # Left and Right cooling vents
        metal.add_box(center=(-0.025, 0.022, z_v), size=(0.003, 0.014, 0.038))
        metal.add_box(center=( 0.025, 0.022, z_v), size=(0.003, 0.014, 0.038))
        # Bottom vents
        metal.add_box(center=(0.0, -0.004, z_v), size=(0.016, 0.003, 0.038))

    # Match Grade Fluted Steel Barrel
    metal.add_cylinder(center=(0.0, 0.022, -0.38), radius=0.012, length=0.36, axis="z", segments=18)
    # Low Profile Gas Block
    metal.add_box(center=(0.0, 0.032, -0.42), size=(0.020, 0.032, 0.028))
    # Gas Tube
    metal.add_cylinder(center=(0.0, 0.042, -0.30), radius=0.004, length=0.22, axis="z", segments=10)

    # Birdcage Tactical Flash Hider / Compensator
    metal.add_cylinder(center=(0.0, 0.022, -0.58), radius=0.016, length=0.055, axis="z", segments=16)
    # Muzzle crown indent
    metal.add_cylinder(center=(0.0, 0.022, -0.61), radius=0.009, length=0.010, axis="z", segments=12)

    # Buffer Tube extending into stock
    metal.add_cylinder(center=(0.0, 0.025, 0.10), radius=0.016, length=0.18, axis="z", segments=16)

    # Pins, Selector Switch, Bolt Catch Details
    metal.add_box(center=(-0.022, -0.015, -0.04), size=(0.004, 0.010, 0.022)) # Fire selector switch
    metal.add_box(center=(-0.022, -0.005, -0.10), size=(0.004, 0.018, 0.012)) # Bolt release catch

    # =========================================================================
    # 2. POLYMER COMPONENTS (Grip, PMAG, Tactical Stock, Foregrip)
    # =========================================================================

    # Ergonomic Pistol Grip (Angled back 18 deg)
    rot_grip = math.radians(18.0)
    polymer.add_box(center=(0.0, -0.11, -0.01), size=(0.034, 0.11, 0.046), rot_y=0.0)
    # Grip finger groove / beaver-tail transition
    polymer.add_box(center=(0.0, -0.07, 0.005), size=(0.036, 0.03, 0.052))
    # Grip textured baseplate
    polymer.add_box(center=(0.0, -0.165, 0.015), size=(0.036, 0.015, 0.052))

    # Angled M-LOK Foregrip (Under handguard)
    polymer.add_chamfered_box(center=(0.0, -0.045, -0.28), size=(0.032, 0.075, 0.045), chamfer=0.005)
    polymer.add_box(center=(0.0, -0.012, -0.28), size=(0.034, 0.012, 0.075)) # Foregrip mount base

    # Curved 30-Round PMAG (Banana magazine with ribbing)
    # Segment 1 (upper straight insertion)
    polymer.add_chamfered_box(center=(0.0, -0.10, -0.145), size=(0.032, 0.07, 0.065), chamfer=0.004)
    # Segment 2 (curved forward mid)
    polymer.add_chamfered_box(center=(0.0, -0.165, -0.16), size=(0.032, 0.07, 0.065), chamfer=0.004)
    # Segment 3 (curved forward bottom)
    polymer.add_chamfered_box(center=(0.0, -0.23, -0.185), size=(0.032, 0.07, 0.065), chamfer=0.004)
    # PMAG Ribs (Grip ridges)
    for r in range(4):
        z_rib = -0.15 - r * 0.012
        y_rib = -0.13 - r * 0.024
        polymer.add_box(center=(0.0, y_rib, z_rib), size=(0.035, 0.008, 0.055))
    # Magazine Baseplate
    polymer.add_box(center=(0.0, -0.268, -0.195), size=(0.038, 0.012, 0.072))

    # Adjustable Tactical Crane Stock (CTR style)
    # Main stock body sliding over buffer tube
    polymer.add_chamfered_box(center=(0.0, 0.025, 0.16), size=(0.042, 0.058, 0.16), chamfer=0.008)
    # Sloped cheek-weld flare
    polymer.add_box(center=(0.0, 0.058, 0.15), size=(0.052, 0.018, 0.13))
    # Lower strut & latch mechanism
    polymer.add_box(center=(0.0, -0.025, 0.17), size=(0.024, 0.045, 0.11))
    polymer.add_box(center=(0.0, -0.048, 0.14), size=(0.028, 0.014, 0.045)) # Stock adjustment latch
    # Thick Rubber Buttpad at rear
    polymer.add_chamfered_box(center=(0.0, 0.012, 0.245), size=(0.046, 0.135, 0.018), chamfer=0.006)

    # =========================================================================
    # 3. OPTIC SIGHT (EOTech EXPS style Holographic Sight)
    # =========================================================================

    # Base Picatinny Quick-Detach Mount
    optic.add_box(center=(0.0, 0.068, -0.07), size=(0.036, 0.014, 0.095))
    # QD Lever on left side
    optic.add_box(center=(-0.022, 0.068, -0.07), size=(0.008, 0.012, 0.045))

    # Outer Hood (Aluminum protective roll cage, hollowed)
    # Left Hood Wall
    optic.add_chamfered_box(center=(-0.024, 0.108, -0.07), size=(0.008, 0.065, 0.095), chamfer=0.004)
    # Right Hood Wall
    optic.add_chamfered_box(center=( 0.024, 0.108, -0.07), size=(0.008, 0.065, 0.095), chamfer=0.004)
    # Top Hood Roof (sloped/beveled)
    optic.add_chamfered_box(center=(0.0, 0.142, -0.07), size=(0.054, 0.008, 0.095), chamfer=0.004)

    # Inner Optic Sight Housing
    optic.add_box(center=(0.0, 0.088, -0.07), size=(0.042, 0.028, 0.090))
    # Windage Adjustment Turret (Right side cylinder)
    optic.add_cylinder(center=(0.026, 0.112, -0.06), radius=0.008, length=0.012, axis="x", segments=14)
    # Elevation Adjustment Turret (Right rear cylinder)
    optic.add_cylinder(center=(0.026, 0.112, -0.085), radius=0.008, length=0.012, axis="x", segments=14)
    # Battery Compartment (Forward cylinder)
    optic.add_cylinder(center=(0.0, 0.082, -0.125), radius=0.012, length=0.040, axis="z", segments=14)

    # Front and Rear Aperture Frames
    optic.add_box(center=(0.0, 0.108, -0.025), size=(0.044, 0.054, 0.006)) # Rear frame
    optic.add_box(center=(0.0, 0.108, -0.115), size=(0.044, 0.054, 0.006)) # Front frame

    # =========================================================================
    # 4. OPTICAL GLASS LENS
    # =========================================================================
    # Rear Sight Glass (facing shooter at Z = -0.028)
    lens.add_quad(
        lens.add_vertex(-0.018, 0.086, -0.028),
        lens.add_vertex( 0.018, 0.086, -0.028),
        lens.add_vertex( 0.018, 0.132, -0.028),
        lens.add_vertex(-0.018, 0.132, -0.028),
        (0, 0, 1)
    )
    # Front Sight Glass (facing world at Z = -0.112)
    lens.add_quad(
        lens.add_vertex(-0.018, 0.086, -0.112),
        lens.add_vertex(-0.018, 0.132, -0.112),
        lens.add_vertex( 0.018, 0.132, -0.112),
        lens.add_vertex( 0.018, 0.086, -0.112),
        (0, 0, -1)
    )

    out_dir = "assets/models/weapons"
    metal.write_obj(f"{out_dir}/vanguard_ar_metal.obj")
    polymer.write_obj(f"{out_dir}/vanguard_ar_polymer.obj")
    optic.write_obj(f"{out_dir}/vanguard_ar_optic.obj")
    lens.write_obj(f"{out_dir}/vanguard_ar_lens.obj")


if __name__ == "__main__":
    build_vanguard_ar()
