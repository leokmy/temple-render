# ab39 – בדיקת A/B לממצא 38, שלב הצורה (סבב הענן 17.12.2026 15:35). בדיקה בלבד – לא גרסת מודל.
# נוסח K: הלשונות החדות (fire__moked_medura_lehavot_v65) מוסתרות, והאש כולה בנפח fire__moked_medura_vol_v62:
#   רעש מתוח בציר z (Mapping z 1.3 → 0.45: לשונות אנכיות רכות), עוצמת הפליטה ×2.5, גוון J (צהוב בליבה, כתום בשוליים).
# נוסח M: הלשונות נשארות אבל רכות – האלפא שלהן ×0.35 ושוליים מתמוססים (Layer Weight Blend 0.6 → 0.9), ובנוסף הנפח של K.
# שניהם: אור הנקודה L_moked_medura ‏(1,0.64,0.34) כמו J. שום קודקוד לא זז.
import bpy
def vol():
    m=bpy.data.materials['moked_medura_fire_v62']; N=m.node_tree.nodes
    N['Mapping'].inputs['Scale'].default_value=(4.5,4.5,0.45)
    s=N['Math.019']; s.inputs[1].default_value=s.inputs[1].default_value*2.5
    cr=N['Color Ramp'].color_ramp.elements
    print('vol ramp', [(round(e.position,2),tuple(round(c,2) for c in e.color)) for e in cr])
    cols=[(0.55,0.10,0.01,1),(1.0,0.45,0.08,1),(1.0,0.72,0.28,1),(1.0,0.88,0.55,1)]
    for i,e in enumerate(cr): e.color=cols[min(i*len(cols)//max(len(cr),1),len(cols)-1)] if len(cr)!=len(cols) else cols[i]
    bpy.data.objects['L_moked_medura'].data.color=(1.0,0.64,0.34)
def apply(var):
    vol()
    if var=='K':
        bpy.data.objects['fire__moked_medura_lehavot_v65'].hide_render=True
    if var=='M':
        m=bpy.data.materials['moked_medura_tongue_v65']; N=m.node_tree.nodes; L=m.node_tree.links
        N['Layer Weight'].inputs['Blend'].default_value=0.9
        mul=N.new('ShaderNodeMath'); mul.operation='MULTIPLY'; mul.inputs[1].default_value=0.35
        L.new(N['Math.011'].outputs[0],mul.inputs[0]); L.new(mul.outputs[0],N['Mix Shader'].inputs['Fac'])
        cr=N['Color Ramp'].color_ramp.elements
        cr[0].color=(1.0,0.86,0.48,1); cr[1].color=(1.0,0.58,0.14,1); cr[2].color=(1.0,0.32,0.05,1)
# נוסח N: הלשונות כמו v131 (גוון J), ואור הנקודה L_moked_medura ‏×0.4 – הכתלים כהים יותר והלהבה בולטת מולם.
# נוסח P: N ועוד הנפח של K (הילה רכה סביב הלשונות).
def applyN(var):
    l=bpy.data.objects['L_moked_medura'].data; print('L energy',l.energy,l.type,getattr(l,'shadow_soft_size',None))
    if var=='P': vol()
    l.color=(1.0,0.64,0.34); l.energy=l.energy*0.4
    m=bpy.data.materials['moked_medura_tongue_v65']; cr=m.node_tree.nodes['Color Ramp'].color_ramp.elements
    cr[0].color=(1.0,0.86,0.48,1); cr[1].color=(1.0,0.58,0.14,1); cr[2].color=(1.0,0.32,0.05,1)
