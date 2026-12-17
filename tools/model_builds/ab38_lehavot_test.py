# ab38 – בדיקת A/B לממצא 38 (להבות המדורה בלשכת המדורה, TP23). סבב הענן 17.12.2026 14:35. בדיקה בלבד – לא גרסת מודל.
# שימוש: <python עם bpy 5.3.0> -c "import bpy;bpy.ops.wm.open_mainfile(filepath='work/model.blend');exec(open('tools/model_builds/ab38_lehavot_test.py').read());applyJ('J');bpy.ops.wm.save_mainfile(filepath='/tmp/J.blend')"
# ואז render_frames על שוט מקומי: loc (‎-176.3,123.75,18.6), target (‎-179.3,123.85,17.1), lens 32, night, exposure 1.5, 640x360/48.
# תוצאות (A = v131): D/F – פליטה ×1 / ×0.5 וגוון כתום עמוק: אין הבדל נראה (הלהבה כבר רוויה ב-AgX); G/H – פליטה ×0.12 / ×0.25:
#   הלהבות נעשות רפאים חיוורים; הסתרת האובך (moked_medura_haze): אין הבדל – האובך אינו הסיבה; J – גוון מוזז לצהוב ואור
#   הנקודה (1,0.64,0.34) במקום (1,0.5,0.2): הכתלים פחות סלמון והלהבות קרם-לבנות – שיפור קטן בלבד. המסקנה: הבעיה בצורה
#   (לשונות חדות ואטומות), לא בחומר. הבא: להבות נפחיות או עיוות רעש בגאומטריה של הלשונות.
import bpy
def apply(var):
    m=bpy.data.materials['moked_medura_tongue_v65']; N=m.node_tree.nodes; L=m.node_tree.links
    m=bpy.data.materials['moked_medura_tongue_v65']; N=m.node_tree.nodes; L=m.node_tree.links
    cr=N['Color Ramp'].color_ramp.elements
    cr[0].color=(1.0,0.62,0.18,1); cr[1].color=(1.0,0.30,0.03,1); cr[2].color=(0.55,0.05,0.0,1)
    tc=N['Texture Coordinate']
    mp=N.new('ShaderNodeMapping'); mp.name=mp.label='v132_mapping'; mp.inputs['Scale'].default_value=(1.0,1.0,0.25)
    nz=N.new('ShaderNodeTexNoise'); nz.name=nz.label='v132_retzuot'; nz.inputs['Scale'].default_value=9.0; nz.inputs['Detail'].default_value=3.0
    L.new(tc.outputs['Object'],mp.inputs['Vector']); L.new(mp.outputs['Vector'],nz.inputs['Vector'])
    mr=N.new('ShaderNodeMapRange'); mr.name=mr.label='v132_retzuot_mr'; mr.inputs['From Min'].default_value=0.38; mr.inputs['From Max'].default_value=0.62
    L.new(nz.outputs['Fac'],mr.inputs['Value'])
    mul=N.new('ShaderNodeMath'); mul.name=mul.label='v132_alpha'; mul.operation='MULTIPLY'
    L.new(N['Math.011'].outputs[0],mul.inputs[0]); L.new(mr.outputs['Result'],mul.inputs[1])
    L.new(mul.outputs[0],N['Mix Shader'].inputs['Fac'])
    N['Math.008'].inputs[1].default_value=1.0
    k={'D':1.0,'F':0.5,'G':0.12,'H':0.25}.get(var,1.0)
    N['Math.013'].inputs[1].default_value=8.0*k
    N['Math.014'].inputs[1].default_value=2.0*k
    f=bpy.data.materials['ner_flame_v60']; b=f.node_tree.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value=(1.0,0.42,0.08,1); b.inputs['Base Color'].default_value=(0,0,0,1)

def applyJ(var):
    apply('D' if var=='J' else 'H')
    m=bpy.data.materials['moked_medura_tongue_v65']; cr=m.node_tree.nodes['Color Ramp'].color_ramp.elements
    # AgX מסיט כתום רווי ובהיר לסלמון-ורוד: הגוון מוזז לעבר הצהוב, כדי שאחרי AgX ייקרא כאש
    cr[0].color=(1.0,0.86,0.48,1); cr[1].color=(1.0,0.58,0.14,1); cr[2].color=(1.0,0.32,0.05,1)
    bpy.data.objects['L_moked_medura'].data.color=(1.0,0.64,0.34)
    f=bpy.data.materials['ner_flame_v60']; b=f.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1.0,0.78,0.40,1)
