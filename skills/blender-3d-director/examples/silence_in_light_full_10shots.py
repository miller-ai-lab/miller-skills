"""
Miller 3D Director Stage — High-Fashion Campaign Previs (Pilot Shots 01 & 02)
Channel A Standalone Script: 100% original, Blender 4.x & 5.x compatible (fast Workbench clay render).
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector

OUT_DIR = os.path.join(os.path.expanduser("~"), "Desktop", "silence_in_light_previs")
PREVIS_DIR = os.path.join(OUT_DIR, "previs")
os.makedirs(PREVIS_DIR, exist_ok=True)


def clear_scene():
    """Safely clear all objects & collections without resetting Blender add-ons or MCP socket."""
    scene = bpy.context.scene
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        if col != scene.collection:
            bpy.data.collections.remove(col)
    for block in (bpy.data.meshes, bpy.data.cameras, bpy.data.lights, bpy.data.actions, bpy.data.materials):
        for item in list(block):
            if item.users == 0:
                block.remove(item)


def set_output_format(scene, fmt):
    s = scene.render.image_settings
    if hasattr(s, "media_type"):
        s.media_type = "VIDEO" if fmt == "FFMPEG" else "IMAGE"
    s.file_format = fmt
    if fmt == "FFMPEG":
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.ffmpeg.constant_rate_factor = "HIGH"
        scene.render.ffmpeg.ffmpeg_preset = "GOOD"


def configure_workbench(scene):
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.render.use_file_extension = True

    sh = scene.display.shading
    sh.light = "STUDIO"
    sh.color_type = "OBJECT"
    sh.show_shadows = True
    sh.show_cavity = True
    sh.cavity_type = "BOTH"
    sh.cavity_ridge_factor = 0.75
    sh.cavity_valley_factor = 0.85
    sh.curvature_ridge_factor = 0.7
    sh.curvature_valley_factor = 0.75
    sh.show_specular_highlight = True

    # Dramatic afternoon diagonal sunlight slicing through the right-side window colonnade
    scene.display.shadow_shift = 0.06
    scene.display.shadow_focus = 0.12
    scene.display.light_direction = Vector((0.76, 0.24, 0.60)).normalized()

    world = bpy.data.worlds.new("GalleryWorld")
    scene.world = world
    world.color = (0.78, 0.80, 0.82)

    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0


def add_box(name, loc, size, color, rot=(0.0, 0.0, 0.0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0.0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    obj.color = (*color, 1.0)
    return obj


def smooth_shade(obj):
    if obj.type == "MESH":
        for poly in obj.data.polygons:
            poly.use_smooth = True


def build_concrete_gallery():
    """
    Fully enclosed Tadao Ando / Lemaire inspired monumental concrete architectural gallery.
    Zero open sky void — both North & South ends have recessed architectural portals,
    and an exterior concrete courtyard wall stands outside the tall window bays.
    """
    col = bpy.data.collections.new("01_Gallery_Architecture")
    bpy.context.scene.collection.children.link(col)

    def link_only(obj):
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        col.objects.link(obj)
        return obj

    wall_c = (0.64, 0.66, 0.69)
    pillar_c = (0.56, 0.58, 0.61)
    floor_c = (0.44, 0.46, 0.49)
    ceil_c = (0.70, 0.72, 0.75)
    exterior_c = (0.76, 0.78, 0.80)

    # Floor slab spanning y = -18 to +18, x = -8 to +16 (extends into exterior courtyard!)
    link_only(add_box("Floor_Main", (4.0, 0.0, -0.15), (26.0, 40.0, 0.30), floor_c))

    # Left monumental concrete wall (x = -5.4) with vertical architectural formwork panels
    link_only(add_box("Wall_Left", (-5.4, 0.0, 4.8), (0.6, 40.0, 9.6), wall_c))
    for y in range(-14, 16, 4):
        link_only(add_box(f"Wall_Left_Rib_{y}", (-5.05, y, 4.8), (0.16, 0.24, 9.6), pillar_c, bevel=0.01))

    # SOUTH end wall (y = -13.5, seen in Shot 01 & Shot 02!) with grand minimalist portal & alcove
    link_only(add_box("Wall_South_Left", (-3.3, -13.5, 4.8), (4.6, 0.8, 9.6), wall_c))
    link_only(add_box("Wall_South_Right", (3.6, -13.5, 4.8), (4.4, 0.8, 9.6), wall_c))
    link_only(add_box("Wall_South_Header", (0.2, -13.5, 7.6), (2.6, 0.8, 4.0), wall_c))
    link_only(add_box("Wall_South_Alcove", (0.2, -16.8, 4.8), (12.0, 0.6, 9.6), (0.50, 0.52, 0.55)))

    # NORTH end wall (y = +14.5) with matching recessed portal
    link_only(add_box("Wall_North_Left", (-3.3, 14.5, 4.8), (4.6, 0.8, 9.6), wall_c))
    link_only(add_box("Wall_North_Right", (3.6, 14.5, 4.8), (4.4, 0.8, 9.6), wall_c))
    link_only(add_box("Wall_North_Header", (0.2, 14.5, 7.6), (2.6, 0.8, 4.0), wall_c))
    link_only(add_box("Wall_North_Alcove", (0.2, 17.8, 4.8), (12.0, 0.6, 9.6), (0.50, 0.52, 0.55)))

    # Ceiling with architectural structural beams & longitudinal skylight slit
    link_only(add_box("Ceiling_Left", (-3.2, 0.0, 9.5), (5.0, 40.0, 0.45), ceil_c))
    link_only(add_box("Ceiling_Right", (3.7, 0.0, 9.5), (4.4, 40.0, 0.45), ceil_c))
    for y in range(-12, 14, 4):
        link_only(add_box(f"Ceiling_Beam_{y}", (0.2, y, 9.1), (11.4, 0.45, 0.70), pillar_c, bevel=0.015))

    # Right monumental floor-to-ceiling window piers (x = +5.4) casting rhythmic diagonal sunbeams!
    for idx, y in enumerate([-11.0, -7.0, -3.0, 1.0, 5.0, 9.0, 13.0]):
        link_only(add_box(f"Window_Pier_R_{idx}", (5.4, y, 4.8), (0.90, 1.30, 9.6), pillar_c, bevel=0.02))
    link_only(add_box("Window_Curb_R", (5.4, 0.0, 0.14), (1.0, 40.0, 0.28), pillar_c, bevel=0.015))
    link_only(add_box("Window_Lintel_R", (5.4, 0.0, 8.95), (1.0, 40.0, 1.10), pillar_c))

    # Subtle architectural vertical steel mullions inside window bays for scale & refinement
    for idx, y in enumerate([-9.0, -5.0, -1.0, 3.0, 7.0, 11.0]):
        link_only(add_box(f"Window_Mullion_{idx}", (5.45, y, 4.5), (0.06, 0.07, 8.6), (0.35, 0.37, 0.40)))

    # Exterior minimalist concrete courtyard reflection wall outside windows (x = +14.0, lower height = 4.2m
    # so bright daylight sky still pours over the top while framing clean architectural depth!)
    link_only(add_box("Courtyard_Wall_Far", (14.2, 0.0, 2.2), (0.5, 42.0, 4.4), exterior_c))
    link_only(add_box("Courtyard_Water_Border", (9.6, 0.0, 0.05), (7.6, 36.0, 0.10), (0.52, 0.55, 0.58)))

    # Inner freestanding minimalist colonnade pillars (left side x = -3.25)
    for idx, y in enumerate([-9.0, -5.0, -1.0, 3.0, 7.0, 11.0]):
        link_only(add_box(f"Colonnade_Pillar_{idx}", (-3.25, y, 4.8), (0.66, 0.66, 9.6), pillar_c, bevel=0.02))

    # Minimalist gallery monolithic stone bench on far left
    link_only(add_box("Gallery_Bench", (-4.35, 1.0, 0.23), (0.56, 2.8, 0.46), (0.52, 0.54, 0.57), bevel=0.015))


def create_lathe_mesh(name, profile_rz, segments=32, scale_xy=(1.0, 1.0), color=(0.88, 0.85, 0.80)):
    """Build a seamless organic revolved mesh from (radius, z) profile rings + Subsurf."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for r, z in profile_rz:
        ring = []
        for i in range(segments):
            ang = 2.0 * math.pi * i / segments
            vx = r * math.cos(ang) * scale_xy[0]
            vy = r * math.sin(ang) * scale_xy[1]
            ring.append(bm.verts.new((vx, vy, z)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(segments):
            ni = (i + 1) % segments
            bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
    # Cap bottom & top cleanly
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    smooth_shade(obj)
    sub = obj.modifiers.new("Subsurf", "SUBSURF")
    sub.levels = 2
    sub.render_levels = 2
    obj.color = (*color, 1.0)
    return obj


def build_fashion_model_rig():
    """
    Museum-grade sculptural 1.76m female fashion silhouette in a seamless architectural floor-grazing wool coat.
    Organic Subsurf lofted forms — zero robotic joints or floating spheres.
    """
    col = bpy.data.collections.new("02_Fashion_Model")
    bpy.context.scene.collection.children.link(col)

    def link_only(obj):
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        col.objects.link(obj)
        return obj

    coat_c = (0.91, 0.88, 0.83)      # warm oatmeal ivory clay
    skin_c = (0.94, 0.91, 0.88)      # soft porcelain clay
    hair_c = (0.34, 0.35, 0.37)      # understated dark sculptural hair cap
    dark_c = (0.28, 0.29, 0.32)      # charcoal turtleneck / wide trousers / boots

    root = bpy.data.objects.new("Model_Root", None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.35
    link_only(root)

    body = bpy.data.objects.new("Model_Body_Pivot", None)
    body.location = (0.0, 0.0, 0.96)
    body.parent = root
    link_only(body)

    # 1. Seamless sculpted coat upper torso + sloped architectural shoulders + tailored waist
    torso_profile = [
        (0.130, 0.00),  # belted waist
        (0.136, 0.07),
        (0.155, 0.18),  # bust/ribcage
        (0.182, 0.31),  # chest/underarm
        (0.205, 0.41),  # tailored structured shoulder line
        (0.178, 0.46),  # smooth shoulder slope
        (0.088, 0.49),  # collar base
        (0.068, 0.54),  # standing minimalist lapel rim
    ]
    torso = create_lathe_mesh("Model_Coat_Torso", torso_profile, segments=32, scale_xy=(1.08, 0.68), color=coat_c)
    torso.parent = body
    link_only(torso)

    # Soft belted waist band
    belt_profile = [
        (0.136, -0.015),
        (0.145, 0.010),
        (0.145, 0.042),
        (0.136, 0.058),
    ]
    belt = create_lathe_mesh("Model_Coat_Belt", belt_profile, segments=32, scale_xy=(1.08, 0.72), color=(0.80, 0.76, 0.70))
    belt.parent = body
    link_only(belt)

    # 2. Flowing floor-grazing A-line architectural wool coat skirt (smoothly flared with subtle drape pleats)
    coat_pivot = bpy.data.objects.new("Model_Coat_Skirt_Pivot", None)
    coat_pivot.location = (0.0, 0.0, 0.02)
    coat_pivot.parent = body
    link_only(coat_pivot)

    skirt_profile = [
        (0.320, -0.78),  # wide draped hem
        (0.285, -0.60),
        (0.240, -0.40),
        (0.190, -0.20),
        (0.142, -0.04),
        (0.130, 0.02),
    ]
    skirt = create_lathe_mesh("Model_Coat_Skirt", skirt_profile, segments=36, scale_xy=(1.04, 0.82), color=coat_c)
    # Add organic architectural fabric folds without intersecting legs
    for v in skirt.data.vertices:
        if v.co.z < -0.10:
            ang = math.atan2(v.co.y, v.co.x)
            depth_t = (-v.co.z - 0.10) / 0.68
            fold = 1.0 + 0.055 * math.sin(ang * 6.0 + 0.4) * depth_t
            v.co.x *= fold
            v.co.y *= fold
    skirt.parent = coat_pivot
    link_only(skirt)

    # 3. Sculpted neck, organic head & sleek chignon profile (smoothly contoured, facing +Y)
    head_pivot = bpy.data.objects.new("Model_Head_Pivot", None)
    head_pivot.location = (0.0, 0.0, 0.52)
    head_pivot.parent = body
    link_only(head_pivot)

    neck_profile = [
        (0.056, -0.02),
        (0.048, 0.04),
        (0.044, 0.10),
        (0.046, 0.13),
    ]
    neck = create_lathe_mesh("Model_Neck", neck_profile, segments=24, scale_xy=(1.0, 1.0), color=skin_c)
    neck.parent = head_pivot
    link_only(neck)

    # Organic egg-sculpted head with subtle chin/jawline & nose bridge facing +Y
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=0.098, location=(0.0, 0.008, 0.215))
    head = bpy.context.active_object
    head.name = "Model_Head"
    head.scale = (0.80, 0.94, 1.18)
    bpy.ops.object.transform_apply(scale=True)
    for v in head.data.vertices:
        # Gently taper jaw/chin below center and subtly project facial plane toward +Y
        if v.co.z < 0.20:
            t = max(0.0, (0.20 - v.co.z) / 0.12)
            v.co.x *= (1.0 - 0.26 * t)
            if v.co.y > 0.0:
                v.co.y += 0.012 * t * (1.0 - abs(v.co.x) / 0.09)
    smooth_shade(head)
    head.color = (*skin_c, 1.0)
    head.parent = head_pivot
    link_only(head)

    # Sleek architectural hair crown seamlessly hugging the back/top of the head (NO floating ball!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=0.101, location=(0.0, -0.006, 0.224))
    hair = bpy.context.active_object
    hair.name = "Model_Hair_Crown"
    hair.scale = (0.83, 0.95, 1.14)
    bpy.ops.object.transform_apply(scale=True)
    # Tuck front vertices cleanly behind facial plane so face remains clean porcelain & back/sides show sleek dark hair
    for v in hair.data.vertices:
        if v.co.y > 0.025 and v.co.z < 0.295:
            v.co.y = 0.025 - 0.15 * (v.co.y - 0.025)
    smooth_shade(hair)
    hair.color = (*hair_c, 1.0)
    hair.parent = head_pivot
    link_only(hair)

    # 4. Seamless tailored coat sleeves + slender hands (integrated cleanly into sloped shoulders)
    arms = {}
    for side, sx in [("L", -1.0), ("R", 1.0)]:
        ap = bpy.data.objects.new(f"Model_Arm_{side}_Pivot", None)
        ap.location = (sx * 0.205, 0.0, 0.40)
        ap.parent = body
        link_only(ap)

        sleeve_profile = [
            (0.044, -0.56),  # crisp cuff
            (0.050, -0.32),  # forearm
            (0.058, -0.10),  # upper sleeve
            (0.064, 0.01),   # smooth shoulder cap
            (0.040, 0.045),
        ]
        sleeve = create_lathe_mesh(f"Model_Sleeve_{side}", sleeve_profile, segments=20, scale_xy=(0.95, 1.05), color=coat_c)
        sleeve.location = (sx * 0.015, 0.0, 0.0)
        sleeve.rotation_euler = (0.0, sx * math.radians(-4.5), 0.0)
        sleeve.parent = ap
        link_only(sleeve)

        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.032, location=(sx * 0.055, 0.01, -0.60))
        hand = bpy.context.active_object
        hand.name = f"Model_Hand_{side}"
        hand.scale = (0.68, 0.92, 1.55)
        smooth_shade(hand)
        hand.color = (*skin_c, 1.0)
        hand.parent = ap
        link_only(hand)
        arms[side] = ap

    # 5. Tailored trousers + sleek boots cleanly tucked inside the skirt (radius narrower than skirt so zero clipping!)
    legs = {}
    for side, sx in [("L", -1.0), ("R", 1.0)]:
        lp = bpy.data.objects.new(f"Model_Leg_{side}_Pivot", None)
        lp.location = (sx * 0.088, 0.0, 0.92)
        lp.parent = root
        link_only(lp)

        leg_profile = [
            (0.058, -0.84),
            (0.062, -0.45),
            (0.068, -0.05),
        ]
        trouser = create_lathe_mesh(f"Model_Trouser_{side}", leg_profile, segments=18, scale_xy=(1.0, 1.05), color=dark_c)
        trouser.parent = lp
        link_only(trouser)

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.045, -0.88))
        boot = bpy.context.active_object
        boot.name = f"Model_Boot_{side}"
        boot.scale = (0.082, 0.23, 0.08)
        bpy.ops.object.transform_apply(scale=True)
        mod = boot.modifiers.new("Bevel", "BEVEL")
        mod.width = 0.018
        mod.segments = 2
        smooth_shade(boot)
        boot.color = (0.16, 0.17, 0.19, 1.0)
        boot.parent = lp
        link_only(boot)
        legs[side] = lp

    return {
        "root": root,
        "body": body,
        "coat_pivot": coat_pivot,
        "head_pivot": head_pivot,
        "arm_L": arms["L"],
        "arm_R": arms["R"],
        "leg_L": legs["L"],
        "leg_R": legs["R"],
    }


def clear_rig_keyframes(rig):
    for obj in rig.values():
        if obj.animation_data:
            obj.animation_data_clear()
    rig["root"].location = (0.0, 0.0, 0.0)
    rig["root"].rotation_euler = (0.0, 0.0, 0.0)
    rig["body"].location = (0.0, 0.0, 0.96)
    rig["body"].rotation_euler = (0.0, 0.0, 0.0)
    rig["coat_pivot"].rotation_euler = (0.0, 0.0, 0.0)
    rig["head_pivot"].rotation_euler = (0.0, 0.0, 0.0)
    rig["arm_L"].rotation_euler = (0.0, 0.0, 0.0)
    rig["arm_R"].rotation_euler = (0.0, 0.0, 0.0)
    rig["leg_L"].rotation_euler = (0.0, 0.0, 0.0)
    rig["leg_R"].rotation_euler = (0.0, 0.0, 0.0)


def create_tracked_camera(name, lens_mm=35.0):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens_mm
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.1
    cam_data.clip_end = 120.0
    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)

    target = bpy.data.objects.new(f"{name}_Target", None)
    target.empty_display_type = "SPHERE"
    target.empty_display_size = 0.16
    bpy.context.scene.collection.objects.link(target)

    con = cam_obj.constraints.new("TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    return cam_obj, target


def render_keyframes_and_mp4(scene, cam_obj, shot_prefix, frame_start=1, frame_end=120):
    scene.camera = cam_obj
    scene.frame_start = frame_start
    scene.frame_end = frame_end

    set_output_format(scene, "PNG")
    for label, fnum in [("f01", frame_start), ("f60", (frame_start + frame_end) // 2), ("f120", frame_end)]:
        scene.frame_set(fnum)
        scene.render.filepath = os.path.join(PREVIS_DIR, f"{shot_prefix}_{label}")
        bpy.ops.render.render(write_still=True)

    set_output_format(scene, "FFMPEG")
    mp4_path = os.path.join(PREVIS_DIR, f"{shot_prefix}.mp4")
    scene.render.filepath = mp4_path
    bpy.ops.render.render(animation=True)
    return mp4_path


def run_shot01_crane_descent(scene, rig):
    """
    Shot 01 (5s, 24fps): Monumental architectural crane descent inside the concrete gallery.
    Model walks calmly AWAY from camera deeper into the gallery (y=+0.4m -> y=-3.2m, facing -Y)
    stepping gracefully across alternating diagonal sunbeams toward the hero sunbeam.
    Camera descends smoothly from high architectural elevation (z=5.2m) down to shoulder/eye height (z=1.75m),
    holding the dramatic face reveal for Shot 02's 120-degree orbit!
    """
    clear_rig_keyframes(rig)
    total_frames = 120
    for f in range(1, total_frames + 1):
        t = (f - 1) / (total_frames - 1)
        walk_p = 1.0 - ((1.0 - t) ** 1.25)
        y = -3.2 - 3.6 * walk_p  # starts at exact f01 pixel position (-3.2), walks calmly deeper into gallery (-Y)!
        stride_fade = max(0.0, min(1.0, (1.0 - t) / 0.16))
        phase = walk_p * 5.0 * math.pi

        rig["root"].location = (0.35, y, 0.0)
        rig["root"].rotation_euler = (0.0, 0.0, math.pi)  # facing -Y (away from camera, into the light!)
        rig["root"].keyframe_insert("location", frame=f)
        rig["root"].keyframe_insert("rotation_euler", frame=f)

        bob = 0.018 * abs(math.sin(phase)) * stride_fade
        rig["body"].location = (0.0, 0.0, 0.96 + bob)
        rig["body"].rotation_euler = (0.015 * stride_fade, 0.0, 0.028 * math.sin(phase) * stride_fade)
        rig["body"].keyframe_insert("location", frame=f)
        rig["body"].keyframe_insert("rotation_euler", frame=f)

        rig["leg_L"].rotation_euler = (0.20 * math.sin(phase) * stride_fade, 0.0, 0.0)
        rig["leg_R"].rotation_euler = (-0.20 * math.sin(phase) * stride_fade, 0.0, 0.0)
        rig["leg_L"].keyframe_insert("rotation_euler", frame=f)
        rig["leg_R"].keyframe_insert("rotation_euler", frame=f)

        rig["arm_L"].rotation_euler = (-0.12 * math.sin(phase) * stride_fade, 0.0, 0.0)
        rig["arm_R"].rotation_euler = (0.12 * math.sin(phase) * stride_fade, 0.0, 0.0)
        rig["arm_L"].keyframe_insert("rotation_euler", frame=f)
        rig["arm_R"].keyframe_insert("rotation_euler", frame=f)

        rig["coat_pivot"].rotation_euler = (0.065 * stride_fade + 0.025 * math.cos(phase * 2) * stride_fade, 0.0, 0.0)
        rig["coat_pivot"].keyframe_insert("rotation_euler", frame=f)

    cam, target = create_tracked_camera("CAM_01_CraneDescent", lens_mm=32.0)
    for f in range(1, total_frames + 1):
        t = (f - 1) / (total_frames - 1)
        s = t * t * (3.0 - 2.0 * t)
        # Pixel-locked at t=0 (-1.15, 6.0, 5.2), then glides forward & descends smoothly behind her!
        cam.location = (-1.15 + 0.65 * s, 6.0 - 4.6 * s, 5.2 - 3.45 * s)
        cam.keyframe_insert("location", frame=f)

        walk_p = 1.0 - ((1.0 - t) ** 1.25)
        ty = -3.2 - 3.6 * walk_p
        target.location = (0.35, ty, 1.08 + 0.18 * s)
        target.keyframe_insert("location", frame=f)

    mp4 = render_keyframes_and_mp4(scene, cam, "shot01_crane_descent", 1, total_frames)
    print(f"[Shot 01 Done] {mp4}")


def run_shot02_moco_orbit(scene, rig):
    """
    Shot 02 (5s, 24fps): Poised in the hero sunbeam at (0.35, 0.60, 0.0).
    Camera performs a buttery-smooth 120-degree MOCO editorial orbit (42mm cinema lens),
    starting at medium-full backlit architectural silhouette (radius 4.1m) and gliding
    around to an intimate medium-shot 3/4 portrait (radius 3.25m) framed cleanly against concrete colonnade.
    """
    clear_rig_keyframes(rig)
    total_frames = 120

    base_pos = (0.35, 0.60, 0.0)
    rig["root"].location = base_pos
    rig["root"].rotation_euler = (0.0, 0.0, math.radians(-22.0))
    rig["leg_L"].rotation_euler = (math.radians(-3.0), 0.0, 0.0)
    rig["leg_R"].rotation_euler = (math.radians(4.0), 0.0, 0.0)

    for f in range(1, total_frames + 1):
        t = (f - 1) / (total_frames - 1)
        s = t * t * (3.0 - 2.0 * t)
        breath = 0.008 * math.sin(t * math.pi * 2.0)
        rig["body"].location = (0.0, 0.0, 0.96 + breath)
        rig["body"].keyframe_insert("location", frame=f)

        sway_x = math.radians(2.2 * math.sin(t * math.pi * 2.0))
        sway_y = math.radians(3.0 * math.sin(t * math.pi * 1.5 + 0.5))
        rig["coat_pivot"].rotation_euler = (sway_x, sway_y, 0.0)
        rig["coat_pivot"].keyframe_insert("rotation_euler", frame=f)

        head_yaw = math.radians(-16.0 + 28.0 * s)
        head_pitch = math.radians(-4.0 + 6.0 * s)
        rig["head_pivot"].rotation_euler = (head_pitch, 0.0, head_yaw)
        rig["head_pivot"].keyframe_insert("rotation_euler", frame=f)

    cam, target = create_tracked_camera("CAM_02_Orbit120", lens_mm=42.0)
    cx, cy = base_pos[0], base_pos[1]
    # Sweep 120 deg: 192 deg (rear-left backlit silhouette) -> 72 deg (intimate 3/4 front portrait with warm sunbeam raking across right cheek & coat)
    # Radius 3.75m -> 3.05m keeps camera cleanly inside colonnade (x >= -3.3, well clear of left wall & piers) while showing full dramatic coat drape!
    start_deg = 192.0
    end_deg = 72.0
    for f in range(1, total_frames + 1):
        t = (f - 1) / (total_frames - 1)
        s = t * t * (3.0 - 2.0 * t)
        ang = math.radians(start_deg + (end_deg - start_deg) * s)
        radius = 3.75 - 0.70 * s
        cam_z = 1.22 + 0.24 * s
        cam.location = (cx + radius * math.cos(ang), cy + radius * math.sin(ang), cam_z)
        cam.keyframe_insert("location", frame=f)

        target.location = (cx, cy, 1.16 + 0.16 * s)
        target.keyframe_insert("location", frame=f)

    mp4 = render_keyframes_and_mp4(scene, cam, "shot02_orbit_120", 1, total_frames)
    print(f"[Shot 02 Done] {mp4}")

# --- SHOTS 03 THROUGH 10 ---

def animate_walk(rig, total_frames, start_xy, end_xy, yaw_rad, strides=5.5, stop_end=False):
    clear_rig_keyframes(rig)
    sx, sy = start_xy
    ex, ey = end_xy
    for f in range(1, total_frames + 1):
        t = (f - 1) / (total_frames - 1)
        walk_p = (1.0 - ((1.0 - t) ** 1.25)) if stop_end else t
        x = sx + (ex - sx) * walk_p
        y = sy + (ey - sy) * walk_p
        stride_fade = max(0.0, min(1.0, (1.0 - t) / 0.16)) if stop_end else 1.0
        phase = walk_p * strides * math.pi

        rig["root"].location = (x, y, 0.0)
        rig["root"].rotation_euler = (0.0, 0.0, yaw_rad)
        rig["root"].keyframe_insert("location", frame=f)
        rig["root"].keyframe_insert("rotation_euler", frame=f)

        bob = 0.018 * abs(math.sin(phase)) * stride_fade
        rig["body"].location = (0.0, 0.0, 0.96 + bob)
        rig["body"].rotation_euler = (0.015 * stride_fade, 0.0, 0.028 * math.sin(phase) * stride_fade)
        rig["body"].keyframe_insert("location", frame=f)
        rig["body"].keyframe_insert("rotation_euler", frame=f)

        rig["leg_L"].rotation_euler = (0.21 * math.sin(phase) * stride_fade, 0.0, 0.0)
        rig["leg_R"].rotation_euler = (-0.21 * math.sin(phase) * stride_fade, 0.0, 0.0)
        rig["leg_L"].keyframe_insert("rotation_euler", frame=f)
        rig["leg_R"].keyframe_insert("rotation_euler", frame=f)

        rig["arm_L"].rotation_euler = (-0.12 * math.sin(phase) * stride_fade, 0.0, 0.0)
        rig["arm_R"].rotation_euler = (0.12 * math.sin(phase) * stride_fade, 0.0, 0.0)
        rig["arm_L"].keyframe_insert("rotation_euler", frame=f)
        rig["arm_R"].keyframe_insert("rotation_euler", frame=f)

        rig["coat_pivot"].rotation_euler = (
            0.065 * stride_fade + 0.025 * math.cos(phase * 2.0) * stride_fade,
            0.0,
            0.0,
        )
        rig["coat_pivot"].keyframe_insert("rotation_euler", frame=f)


def animate_poised_stand(rig, total_frames, pos_xy, yaw_rad, head_yaw_deg=(0.0, 0.0), head_pitch_deg=(0.0, 0.0), raise_right_hand=False):
    clear_rig_keyframes(rig)
    rig["root"].location = (pos_xy[0], pos_xy[1], 0.0)
    rig["root"].rotation_euler = (0.0, 0.0, yaw_rad)
    rig["leg_L"].rotation_euler = (math.radians(-3.0), 0.0, 0.0)
    rig["leg_R"].rotation_euler = (math.radians(4.0), 0.0, 0.0)

    for f in range(1, total_frames + 1):
        t = (f - 1) / (total_frames - 1)
        s = t * t * (3.0 - 2.0 * t)
        breath = 0.008 * math.sin(t * math.pi * 2.0)
        rig["body"].location = (0.0, 0.0, 0.96 + breath)
        rig["body"].keyframe_insert("location", frame=f)

        sway_x = math.radians(2.0 * math.sin(t * math.pi * 2.0))
        sway_y = math.radians(2.8 * math.sin(t * math.pi * 1.6 + 0.5))
        rig["coat_pivot"].rotation_euler = (sway_x, sway_y, 0.0)
        rig["coat_pivot"].keyframe_insert("rotation_euler", frame=f)

        hy = math.radians(head_yaw_deg[0] + (head_yaw_deg[1] - head_yaw_deg[0]) * s)
        hp = math.radians(head_pitch_deg[0] + (head_pitch_deg[1] - head_pitch_deg[0]) * s)
        rig["head_pivot"].rotation_euler = (hp, 0.0, hy)
        rig["head_pivot"].keyframe_insert("rotation_euler", frame=f)

        if raise_right_hand:
            # Gentle editorial hand lift toward lapel / belted waist
            rig["arm_R"].rotation_euler = (
                math.radians(22.0 + 18.0 * s),
                math.radians(14.0 + 10.0 * s),
                math.radians(-8.0),
            )
            rig["arm_R"].keyframe_insert("rotation_euler", frame=f)


def run_shot03_pillar_track(scene, rig):
    """Shot 03 (6s, 144f): Low-angle lateral tracking shot peeking past freestanding concrete pillars."""
    n = 144
    animate_walk(rig, n, (0.65, -2.6), (0.65, 2.2), yaw_rad=0.0, strides=6.2, stop_end=False)
    cam, target = create_tracked_camera("CAM_03_PillarTrack", lens_mm=50.0)
    for f in range(1, n + 1):
        t = (f - 1) / (n - 1)
        # Camera tracks parallel on far left (x=-4.15) behind colonnade pillars (x=-3.25 at y=-1.0 & y=+3.0)
        # Starts at y=-2.5 (clear open view), sweeps cleanly behind pillar y=-1.0 mid-shot for cinema wipe!
        cy = -2.55 + 4.8 * t
        cam.location = (-4.15, cy, 0.92)
        cam.keyframe_insert("location", frame=f)

        my = -2.6 + 4.8 * t
        target.location = (0.65, my + 0.15, 1.05)
        target.keyframe_insert("location", frame=f)

    mp4 = render_keyframes_and_mp4(scene, cam, "shot03_pillar_track", 1, n)
    print(f"[Shot 03 Done] {mp4}")


def run_shot04_window_still(scene, rig):
    """Shot 04 (6s, 144f): Locked static medium-close by the towering right window colonnade (3/4 sunlit profile)."""
    n = 144
    animate_poised_stand(
        rig, n, (2.65, 1.2), yaw_rad=math.radians(38.0), head_yaw_deg=(-14.0, 6.0), head_pitch_deg=(-2.0, 2.0)
    )
    cam, target = create_tracked_camera("CAM_04_WindowStill", lens_mm=55.0)
    cam.location = (0.15, 2.95, 1.46)
    target.location = (2.65, 1.20, 1.38)
    mp4 = render_keyframes_and_mp4(scene, cam, "shot04_window_still", 1, n)
    print(f"[Shot 04 Done] {mp4}")


def run_shot05_fabric_detail(scene, rig):
    """Shot 05 (6s, 144f): Intimate slow push-in on belted double-faced wool lapel & waist drape."""
    n = 144
    animate_poised_stand(
        rig, n, (0.35, 0.8), yaw_rad=math.radians(-16.0), head_yaw_deg=(0.0, 0.0), raise_right_hand=False
    )
    cam, target = create_tracked_camera("CAM_05_FabricDetail", lens_mm=65.0)
    for f in range(1, n + 1):
        t = (f - 1) / (n - 1)
        s = t * t * (3.0 - 2.0 * t)
        cam.location = (0.85 - 0.14 * s, 3.05 - 0.58 * s, 1.22 + 0.02 * s)
        cam.keyframe_insert("location", frame=f)
        target.location = (0.35, 0.80, 1.18 + 0.02 * s)
        target.keyframe_insert("location", frame=f)

    mp4 = render_keyframes_and_mp4(scene, cam, "shot05_fabric_detail", 1, n)
    print(f"[Shot 05 Done] {mp4}")


def run_shot06_pullback_walk(scene, rig):
    """Shot 06 (7s, 168f): Heroic front pull-back tracking shot down the monumental concrete colonnade."""
    n = 168
    animate_walk(rig, n, (0.25, -4.6), (0.25, 1.6), yaw_rad=0.0, strides=7.5, stop_end=False)
    cam, target = create_tracked_camera("CAM_06_PullbackWalk", lens_mm=35.0)
    for f in range(1, n + 1):
        t = (f - 1) / (n - 1)
        my = -4.6 + 6.2 * t
        # Camera stays 3.3m ahead of her, gliding backward smoothly at identical editorial speed
        cam.location = (0.25, my + 3.35, 1.24)
        cam.keyframe_insert("location", frame=f)
        target.location = (0.25, my, 1.14)
        target.keyframe_insert("location", frame=f)

    mp4 = render_keyframes_and_mp4(scene, cam, "shot06_pullback_walk", 1, n)
    print(f"[Shot 06 Done] {mp4}")


def run_shot07_low_pedestal_up(scene, rig):
    """Shot 07 (6s, 144f): Dramatic ultra-low architectural upward pedestal rise emphasizing sculpture & height."""
    n = 144
    animate_poised_stand(
        rig, n, (0.35, 0.8), yaw_rad=math.radians(-26.0), head_yaw_deg=(-8.0, 4.0), head_pitch_deg=(-4.0, 10.0)
    )
    cam, target = create_tracked_camera("CAM_07_LowPedestalUp", lens_mm=28.0)
    for f in range(1, n + 1):
        t = (f - 1) / (n - 1)
        s = t * t * (3.0 - 2.0 * t)
        cam.location = (-1.15 + 0.30 * s, 3.45 - 0.35 * s, 0.32 + 1.65 * s)
        cam.keyframe_insert("location", frame=f)
        target.location = (0.35, 0.80, 1.05 + 0.38 * s)
        target.keyframe_insert("location", frame=f)

    mp4 = render_keyframes_and_mp4(scene, cam, "shot07_low_pedestal_up", 1, n)
    print(f"[Shot 07 Done] {mp4}")


def run_shot08_slow_push_eyes(scene, rig):
    """Shot 08 (6s, 144f): Glacial push-in to intimate emotional eye-level portrait climax."""
    n = 144
    animate_poised_stand(
        rig, n, (0.35, 0.8), yaw_rad=math.radians(-16.0), head_yaw_deg=(-18.0, 12.0), head_pitch_deg=(-3.0, 1.0)
    )
    cam, target = create_tracked_camera("CAM_08_SlowPushEyes", lens_mm=75.0)
    for f in range(1, n + 1):
        t = (f - 1) / (n - 1)
        s = t * t * (3.0 - 2.0 * t)
        cam.location = (0.45 - 0.08 * s, 3.35 - 0.82 * s, 1.54)
        cam.keyframe_insert("location", frame=f)
        target.location = (0.35, 0.80, 1.52 + 0.04 * s)
        target.keyframe_insert("location", frame=f)

    mp4 = render_keyframes_and_mp4(scene, cam, "shot08_slow_push_eyes", 1, n)
    print(f"[Shot 08 Done] {mp4}")


def run_shot09_walk_into_portal(scene, rig):
    """Shot 09 (6s, 144f): Smooth rear-side follow shot as she turns and walks toward the bright North portal."""
    n = 144
    animate_walk(rig, n, (0.20, 6.2), (0.20, 10.6), yaw_rad=0.0, strides=5.6, stop_end=True)
    cam, target = create_tracked_camera("CAM_09_WalkIntoPortal", lens_mm=40.0)
    for f in range(1, n + 1):
        t = (f - 1) / (n - 1)
        walk_p = 1.0 - ((1.0 - t) ** 1.25)
        my = 6.2 + 4.4 * walk_p
        cam.location = (-0.75 + 0.30 * walk_p, my - 3.25, 1.44)
        cam.keyframe_insert("location", frame=f)
        target.location = (0.20, my + 0.4, 1.28)
        target.keyframe_insert("location", frame=f)

    mp4 = render_keyframes_and_mp4(scene, cam, "shot09_walk_into_portal", 1, n)
    print(f"[Shot 09 Done] {mp4}")


def run_shot10_crane_pullout(scene, rig):
    """Shot 10 (7s, 168f): Grand crane pull-back & rise revealing the full monumental gallery & final silhouette."""
    n = 168
    animate_poised_stand(rig, n, (0.20, 10.8), yaw_rad=0.0, head_yaw_deg=(0.0, 0.0))
    cam, target = create_tracked_camera("CAM_10_CranePullout", lens_mm=28.0)
    for f in range(1, n + 1):
        t = (f - 1) / (n - 1)
        s = t * t * (3.0 - 2.0 * t)
        cam.location = (-0.25 + 0.25 * s, 5.8 - 8.2 * s, 1.65 + 4.15 * s)
        cam.keyframe_insert("location", frame=f)
        target.location = (0.20, 10.8 - 2.0 * s, 1.45 + 0.85 * s)
        target.keyframe_insert("location", frame=f)

    mp4 = render_keyframes_and_mp4(scene, cam, "shot10_crane_pullout", 1, n)
    print(f"[Shot 10 Done] {mp4}")

def write_handoff_manifest():
    """Write standardized previs_manifest.json for seamless handoff to N°13《白模转实拍制片师》."""
    import json
    manifest = {
        "project": "Silence in Light (ATELIER MILI)",
        "previs_dir": PREVIS_DIR,
        "resolution": "1920x1080",
        "fps": 24,
        "shots": [
            {"id": "01", "name": "高空垂直俯降", "file": "shot01_crane_descent.mp4", "duration_s": 5, "lens_mm": 32, "tier": "A_video_ref", "keyframes": ["shot01_crane_descent_f01.png"]},
            {"id": "02", "name": "120度机械臂环绕", "file": "shot02_orbit_120.mp4", "duration_s": 5, "lens_mm": 42, "tier": "A_video_ref", "keyframes": ["shot02_orbit_120_f01.png", "shot02_orbit_120_f120.png"]},
            {"id": "03", "name": "低机位前景穿柱侧跟拍", "file": "shot03_pillar_track.mp4", "duration_s": 6, "lens_mm": 50, "tier": "A_video_ref", "keyframes": ["shot03_pillar_track_f01.png"]},
            {"id": "04", "name": "窗边固定微风", "file": "shot04_window_still.mp4", "duration_s": 6, "lens_mm": 50, "tier": "B_frames_only", "keyframes": ["shot04_window_still_f01.png"]},
            {"id": "05", "name": "羊绒翻领细节缓推", "file": "shot05_fabric_detail.mp4", "duration_s": 6, "lens_mm": 70, "tier": "B_frames_only", "keyframes": ["shot05_fabric_detail_f01.png", "shot05_fabric_detail_f120.png"]},
            {"id": "06", "name": "大纵深迎面后退跟拍", "file": "shot06_pullback_walk.mp4", "duration_s": 7, "lens_mm": 35, "tier": "A_video_ref", "keyframes": ["shot06_pullback_walk_f01.png"]},
            {"id": "07", "name": "极低仰角垂直缓升", "file": "shot07_low_pedestal_up.mp4", "duration_s": 6, "lens_mm": 28, "tier": "A_video_ref", "keyframes": ["shot07_low_pedestal_up_f01.png", "shot07_low_pedestal_up_f120.png"]},
            {"id": "08", "name": "75mm慢推眼部特写", "file": "shot08_slow_push_eyes.mp4", "duration_s": 6, "lens_mm": 75, "tier": "B_frames_only", "keyframes": ["shot08_slow_push_eyes_f01.png", "shot08_slow_push_eyes_f120.png"]},
            {"id": "09", "name": "背侧步入光影门洞", "file": "shot09_walk_into_portal.mp4", "duration_s": 6, "lens_mm": 40, "tier": "B_frames_only", "keyframes": ["shot09_walk_into_portal_f01.png", "shot09_walk_into_portal_f120.png"]},
            {"id": "10", "name": "大摇臂高升拉远留白", "file": "shot10_crane_pullout.mp4", "duration_s": 7, "lens_mm": 28, "tier": "A_video_ref", "keyframes": ["shot10_crane_pullout_f01.png", "shot10_crane_pullout_f120.png"]},
        ],
    }
    mpath = os.path.join(OUT_DIR, "previs_manifest.json")
    with open(mpath, "w", encoding="utf-8") as mf:
        json.dump(manifest, mf, ensure_ascii=False, indent=2)
    print(f"[Handoff Manifest Ready] {mpath}")


def main():
    clear_scene()
    scene = bpy.context.scene
    configure_workbench(scene)
    build_concrete_gallery()
    rig = build_fashion_model_rig()

    run_shot01_crane_descent(scene, rig)
    run_shot02_moco_orbit(scene, rig)
    run_shot03_pillar_track(scene, rig)
    run_shot04_window_still(scene, rig)
    run_shot05_fabric_detail(scene, rig)
    run_shot06_pullback_walk(scene, rig)
    run_shot07_low_pedestal_up(scene, rig)
    run_shot08_slow_push_eyes(scene, rig)
    run_shot09_walk_into_portal(scene, rig)
    run_shot10_crane_pullout(scene, rig)

    write_handoff_manifest()
    blend_path = os.path.join(OUT_DIR, "silence_in_light_full_10shots.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"=== ALL 10 SHOTS COMPLETE ===\nOutput folder: {PREVIS_DIR}\nBlend file   : {blend_path}")


if __name__ == "__main__":
    main()
