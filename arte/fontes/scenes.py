import bpy, math, sys, random
from mathutils import Vector

import bmesh
def reset():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    sc.render.film_transparent = False
    return sc

def res(sc, w, h, samples):
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.cycles.samples = samples; sc.cycles.adaptive_threshold = .02
    sc.cycles.max_bounces = 6; sc.cycles.volume_bounces = 1; sc.cycles.volume_step_rate = 4

def world_sky(sc, sun_elev_deg, sun_rot_deg, strength=1.0, haze=0.0, air=1.0, dust=1.0):
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    sky = nt.nodes.new('ShaderNodeTexSky')
    for t in ('NISHITA', 'MULTIPLE_SCATTERING', 'SINGLE_SCATTERING'):
        try: sky.sky_type = t; break
        except Exception: pass
    sky.sun_elevation = math.radians(sun_elev_deg); sky.sun_rotation = math.radians(sun_rot_deg)
    for a, v in (('air_density', air), ('dust_density', dust), ('aerosol_density', dust)):
        if hasattr(sky, a): setattr(sky, a, v)
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(sky.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], out.inputs['Surface'])
    if haze > 0:
        vs = nt.nodes.new('ShaderNodeVolumePrincipled')
        vs.inputs['Density'].default_value = haze
        vs.inputs['Color'].default_value = (1, .92, .82, 1)
        nt.links.new(vs.outputs[0], out.inputs['Volume'])
    return sky

def sun(name, elev, rot, energy, color=(1, .9, .78), angle=2.0):
    d = bpy.data.lights.new(name, 'SUN'); d.energy = energy; d.color = color; d.angle = math.radians(angle)
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o)
    o.rotation_euler = (math.radians(90 - elev), 0, math.radians(rot + 90))
    return o

def camera(loc, look, lens=35, dof=None, fstop=2.8):
    c = bpy.data.cameras.new('Cam'); c.lens = lens
    o = bpy.data.objects.new('Cam', c); bpy.context.collection.objects.link(o)
    o.location = loc
    dvec = Vector(look) - Vector(loc); o.rotation_euler = dvec.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = o
    if dof:
        c.dof.use_dof = True; c.dof.focus_distance = dof; c.dof.aperture_fstop = fstop
    return o

def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree

def wood_mat(name, base=(.18, .1, .05), dark=(.07, .04, .02)):
    m, nt = mat(name); n = nt.nodes; L = nt.links
    bsdf = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 12)
    wave = n.new('ShaderNodeTexWave'); wave.inputs['Scale'].default_value = 3; wave.inputs['Distortion'].default_value = 8; wave.inputs['Detail'].default_value = 6
    noi = n.new('ShaderNodeTexNoise'); noi.inputs['Scale'].default_value = 40; noi.inputs['Detail'].default_value = 8
    ramp = n.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (*dark, 1); ramp.color_ramp.elements[1].color = (*base, 1)
    mix = n.new('ShaderNodeMath'); mix.operation = 'MULTIPLY'
    L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], wave.inputs[0]); L.new(mp.outputs[0], noi.inputs[0])
    L.new(wave.outputs['Fac'], mix.inputs[0]); L.new(noi.outputs['Fac'], mix.inputs[1]); L.new(mix.outputs[0], ramp.inputs[0])
    L.new(ramp.outputs[0], bsdf.inputs['Base Color'])
    rr = n.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = .55; rr.inputs['To Max'].default_value = .9
    L.new(noi.outputs['Fac'], rr.inputs[0]); L.new(rr.outputs[0], bsdf.inputs['Roughness'])
    bump = n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .35; bump.inputs['Distance'].default_value = .02
    L.new(mix.outputs[0], bump.inputs['Height']); L.new(bump.outputs[0], bsdf.inputs['Normal'])
    return m

def add_mesh_obj(name, verts, faces, m=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if m: o.data.materials.append(m)
    return o

def bm_obj(name, build, loc=(0, 0, 0), m=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); build(bm); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc
    if m: o.data.materials.append(m)
    return o
def plane(name, size, loc, m=None):
    return bm_obj(name, lambda bm: bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size / 2), loc, m)
def sphere(name, r, loc, m=None):
    return bm_obj(name, lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r), loc, m)
def box(name, size, loc, m=None, bevel=0.0):
    def b(bm):
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts: v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    o = bm_obj(name, b, loc)
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 3
    if m: o.data.materials.append(m)
    return o

def birds(n, center, spread, size=.25, seed=1, mblur_dir=(1, 0, 0)):
    random.seed(seed); m, nt = mat('bird'); nt.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.03, .03, .03, 1)
    objs = []
    for i in range(n):
        x = center[0] + (random.random() - .5) * spread[0]; z = center[2] + (random.random() - .5) * spread[2]; y = center[1] + (random.random() - .5) * spread[1]
        s = size * (.7 + random.random() * .6); fl = random.random() * .6
        v = [(-s, 0, s * .2 + fl * s * .3), (-s * .2, 0, s * .05), (0, 0, 0), (s * .2, 0, s * .05), (s, 0, s * .2 + fl * s * .3), (0, 0, -s * .05)]
        f = [(0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5)]
        o = add_mesh_obj('bird%d' % i, [(a + x, b + y, c + z) for a, b, c in v], f, m)
        sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = .01
        # movimento para o desfoque de movimento
        o.keyframe_insert('location', frame=1); o.location.x += mblur_dir[0] * .6; o.location.z += mblur_dir[2] * .6; o.keyframe_insert('location', frame=2)
        objs.append(o)
    return objs

def dust_particles(n, bounds, seed=2, emit=2.0, rmax=.012):
    random.seed(seed); m, nt = mat('dust'); n_ = nt.nodes; b = n_['Principled BSDF']
    b.inputs['Base Color'].default_value = (1, .9, .7, 1)
    try:
        b.inputs['Emission Color'].default_value = (1, .85, .6, 1); b.inputs['Emission Strength'].default_value = emit
    except Exception: pass
    b.inputs['Alpha'].default_value = .8
    for i in range(n):
        x = random.uniform(bounds[0][0], bounds[1][0]); y = random.uniform(bounds[0][1], bounds[1][1]); z = random.uniform(bounds[0][2], bounds[1][2])
        sphere('d%d' % i, random.uniform(.004, rmax) * (.4 if rmax < .012 else 1), (x, y, z), m)

def compositor(sc, glare=True, warm=(1.05, 1.0, .92), lift_cool=True, bloom=.35):
    g = bpy.data.node_groups.new('Comp', 'CompositorNodeTree')
    g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    sc.compositing_node_group = g
    rl = g.nodes.new('CompositorNodeRLayers'); last = rl.outputs['Image']
    if glare:
        gl = g.nodes.new('CompositorNodeGlare')
        try: gl.inputs['Type'].default_value = 'Bloom'
        except Exception: pass
        gl.inputs['Threshold'].default_value = .9; gl.inputs['Strength'].default_value = bloom; gl.inputs['Size'].default_value = .6
        g.links.new(last, gl.inputs['Image']); last = gl.outputs[0]
    cb = g.nodes.new('CompositorNodeColorBalance')
    ins = cb.inputs; rg = [x for x in ins if x.type == 'RGBA']
    # rg: Image, Lift, Gamma, Gain, Offset, Power, Slope
    rg[1].default_value = ((.97, 1.0, 1.04, 1) if lift_cool else (1, 1, 1, 1)); rg[3].default_value = (*warm, 1)
    g.links.new(last, ins['Image']); last = cb.outputs[0]
    out = g.nodes.new('NodeGroupOutput'); g.links.new(last, out.inputs[0])

def ridge(name, y, height, xspan=600, seed=3, color=(.02, .018, .02), n=160, rough=.6):
    random.seed(seed)
    from mathutils import noise
    verts = []; faces = []
    for i in range(n + 1):
        x = (i / n - .5) * xspan
        h = height * (.55 + .45 * noise.fractal(Vector((x / 80 + seed, 0, 0)), 1.0, 2.0, 5))
        verts += [(x, y, -1), (x, y, max(.1, h))]
    for i in range(n):
        a = i * 2; faces.append((a, a + 2, a + 3, a + 1))
    m, nt = mat(name + 'm'); b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    return add_mesh_obj(name, verts, faces, m)

def clouds(name, loc, size, density=.6, scale=.004, cover=.55, seed=0):
    o = box(name, size, loc)
    m, nt = mat(name + 'm'); n = nt.nodes; L = nt.links; n.remove(n['Principled BSDF'])
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (seed * 7.3, seed * 3.1, 0)
    mp.inputs['Scale'].default_value = (scale, scale * 2.2, scale * 3)
    no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1; no.inputs['Detail'].default_value = 12; no.inputs['Roughness'].default_value = .6
    mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = cover; mr.inputs['From Max'].default_value = cover + .12
    mr.inputs['To Max'].default_value = density
    sep = n.new('ShaderNodeSeparateXYZ'); pr = n.new('ShaderNodeMath'); pr.operation = 'DIVIDE'; pr.inputs[1].default_value = size[2] / 2
    sq = n.new('ShaderNodeMath'); sq.operation = 'POWER'; sq.inputs[1].default_value = 2
    one = n.new('ShaderNodeMath'); one.operation = 'SUBTRACT'; one.inputs[0].default_value = 1; one.use_clamp = True
    mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    vol = n.new('ShaderNodeVolumePrincipled'); vol.inputs['Color'].default_value = (1, .97, .94, 1); vol.inputs['Anisotropy'].default_value = .45
    L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], no.inputs[0]); L.new(no.outputs['Fac'], mr.inputs[0])
    L.new(tc.outputs['Object'], sep.inputs[0]); L.new(sep.outputs['Z'], pr.inputs[0]); L.new(pr.outputs[0], sq.inputs[0]); L.new(sq.outputs[0], one.inputs[1])
    py = n.new('ShaderNodeMath'); py.operation = 'DIVIDE'; py.inputs[1].default_value = size[1] / 2
    sy = n.new('ShaderNodeMath'); sy.operation = 'POWER'; sy.inputs[1].default_value = 2
    oy = n.new('ShaderNodeMath'); oy.operation = 'SUBTRACT'; oy.inputs[0].default_value = 1; oy.use_clamp = True
    L.new(sep.outputs['Y'], py.inputs[0]); L.new(py.outputs[0], sy.inputs[0]); L.new(sy.outputs[0], oy.inputs[1])
    m2 = n.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L.new(one.outputs[0], m2.inputs[0]); L.new(oy.outputs[0], m2.inputs[1])
    L.new(mr.outputs[0], mul.inputs[0]); L.new(m2.outputs[0], mul.inputs[1])
    L.new(mul.outputs[0], vol.inputs['Density']); L.new(vol.outputs[0], n['Material Output'].inputs['Volume'])
    o.data.materials.append(m)
    return o

# ---------- utilidades compartilhadas pelas cenas ----------
from mathutils import noise as _noise
def args():
    return int(sys.argv[-4]), int(sys.argv[-3]), int(sys.argv[-2]), sys.argv[-1]
def finish(sc, out):
    sc.render.filepath = out; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '16'
    bpy.ops.render.render(write_still=True)
def heightfield(name, fn, xr, yr, n=160, m=None, smooth=True):
    def build(bm):
        vs = []
        for j in range(n + 1):
            for i in range(n + 1):
                x = xr[0] + (xr[1] - xr[0]) * i / n; y = yr[0] + (yr[1] - yr[0]) * j / n
                vs.append(bm.verts.new((x, y, fn(x, y))))
        for j in range(n):
            for i in range(n):
                a = j * (n + 1) + i; bm.faces.new((vs[a], vs[a + 1], vs[a + n + 2], vs[a + n + 1]))
    o = bm_obj(name, build, m=m)
    if smooth:
        for pg in o.data.polygons: pg.use_smooth = True
    return o
def fbm(x, y, s=1.0, oct=5):
    return _noise.fractal(Vector((x * s, y * s, 0)), .6, 2, oct)
def noise_color_mat(name, c0, c1, scale=.5, rough=.85, bump=.2, bscale=20):
    m, nt = mat(name); n = nt.nodes; L = nt.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = scale; no.inputs['Detail'].default_value = 8
    rp = n.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (*c0, 1); rp.color_ramp.elements[1].color = (*c1, 1)
    L.new(tc.outputs['Object'], no.inputs[0]); L.new(no.outputs['Fac'], rp.inputs[0]); L.new(rp.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    if bump:
        n2 = n.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = bscale; n2.inputs['Detail'].default_value = 10
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
        L.new(tc.outputs['Object'], n2.inputs[0]); L.new(n2.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    return m
def grass(ground, count=60000, length=.3, color=(.12, .09, .025), children=18, radius=.006, seed=0):
    ps = ground.modifiers.new('grass', 'PARTICLE_SYSTEM').particle_system; ps.seed = seed
    st = ps.settings; st.type = 'HAIR'; st.count = count; st.hair_length = length
    st.use_advanced_hair = True; st.brownian_factor = .03; st.factor_random = .35
    st.child_type = 'INTERPOLATED'; st.child_percent = children; st.rendered_child_count = children; st.child_radius = .12; st.child_length = .8
    st.radius_scale = radius; st.root_radius = 1; st.tip_radius = 0
    hm, hnt = mat('hair%d' % seed); hb = hnt.nodes['Principled BSDF']
    hb.inputs['Base Color'].default_value = (*color, 1); hb.inputs['Roughness'].default_value = .6
    try: hb.inputs['Subsurface Weight'].default_value = .3
    except Exception: pass
    ground.data.materials.append(hm); st.material = len(ground.data.materials)
    return ps
def fog(density, size, loc, aniso=.7, color=(1, .92, .84)):
    o = box('fog', size, loc); fm, fnt = mat('fogm'); fnt.nodes.remove(fnt.nodes['Principled BSDF'])
    vol = fnt.nodes.new('ShaderNodeVolumePrincipled'); vol.inputs['Density'].default_value = density; vol.inputs['Anisotropy'].default_value = aniso; vol.inputs['Color'].default_value = (*color, 1)
    fnt.links.new(vol.outputs[0], fnt.nodes['Material Output'].inputs['Volume']); o.data.materials.append(fm)
    return o
def simple_mat(name, color, rough=.5, metal=0.0, emit=0.0, ecolor=None, transmission=0.0, ior=1.45, sss=0.0):
    m, nt = mat(name); b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    try: b.inputs['IOR'].default_value = ior
    except Exception: pass
    if transmission:
        try: b.inputs['Transmission Weight'].default_value = transmission
        except Exception: pass
    if sss:
        try: b.inputs['Subsurface Weight'].default_value = sss
        except Exception: pass
    if emit:
        b.inputs['Emission Color'].default_value = (*(ecolor or color), 1); b.inputs['Emission Strength'].default_value = emit
    return m
def cyl(name, r, h, loc, m=None, seg=32, r2=None):
    def b(bm):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=(r if r2 is None else r2), depth=h)
    o = bm_obj(name, b, loc, m)
    for pg in o.data.polygons: pg.use_smooth = True
    return o
def point(name, loc, energy, color=(1, .7, .4), radius=.05):
    d = bpy.data.lights.new(name, 'POINT'); d.energy = energy; d.color = color; d.shadow_soft_size = radius
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.location = loc; return o
def area(name, loc, look, energy, size=2, color=(1, .95, .9)):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = color; d.size = size
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
