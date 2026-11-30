"""Janela acesa com algo dentro (2026-11-30, 2a critica: as janelas acesas eram "retangulos bege chapados").
2026-11-30 (usuario: "cortinas muito estranhas"): dobras largas (38 cm) e contraste baixo (0,86-1).
Cria /Game/Library/Materials/Town/M_Town_WinCurtain: emissivo = Color * Intensity * padrao, onde o padrao vem da
POSICAO NO MUNDO (nao depende do UV das janelas do kit):
- cortina (Horizontal 0): dobras verticais ao longo de X+Y (FoldPeriod cm), com variacao lenta entre janelas;
- persiana (Horizontal 1): lamelas horizontais ao longo de Z (SlatPeriod cm), para as vitrines fechadas.
Os MIs de janela acesa (MI_MS_WinLit_Dim/_Warm/_Amber) e o MI_MS_InteriorDim (vitrines) passam a ser filhos dele
(mesmos parametros Color/Intensity do M_Town_Glow). Idempotente.
"""
import unreal
AT = unreal.AssetToolsHelpers.get_asset_tools()
MEL = unreal.MaterialEditingLibrary
EAL = unreal.EditorAssetLibrary
D = '/Game/Library/Materials/Town'
P = D + '/M_Town_WinCurtain'
if EAL.does_asset_exist(P):
    m = unreal.load_asset(P)
    MEL.delete_all_material_expressions(m)
else:
    m = AT.create_asset('M_Town_WinCurtain', D, unreal.Material, unreal.MaterialFactoryNew())
E = unreal.MaterialExpression


def node(cls, x, y):
    return MEL.create_material_expression(m, cls, x, y)


def scalar(name, v, x, y):
    n = node(unreal.MaterialExpressionScalarParameter, x, y)
    n.set_editor_property('parameter_name', name); n.set_editor_property('default_value', v)
    return n


def const(v, x, y):
    n = node(unreal.MaterialExpressionConstant, x, y); n.set_editor_property('r', v); return n


def bin_(cls, a, b, x, y):
    n = node(cls, x, y)
    MEL.connect_material_expressions(a, '', n, 'A'); MEL.connect_material_expressions(b, '', n, 'B')
    return n


def mask(src, ch, x, y):
    n = node(unreal.MaterialExpressionComponentMask, x, y)
    for c in 'RGBA':
        n.set_editor_property(c, c == ch)
    MEL.connect_material_expressions(src, '', n, '')
    return n


def sine(src, x, y):
    n = node(unreal.MaterialExpressionSine, x, y); n.set_editor_property('period', 1.0)
    MEL.connect_material_expressions(src, '', n, ''); return n


def remap(s, lo, hi, x, y):            # s em [-1,1] -> [lo,hi]
    half = (hi - lo) / 2.0
    return bin_(unreal.MaterialExpressionAdd, bin_(unreal.MaterialExpressionMultiply, s, const(half, x - 120, y + 60), x, y), const(lo + half, x, y + 80), x + 140, y)


wp = node(unreal.MaterialExpressionWorldPosition, -1400, 0)
xy = bin_(unreal.MaterialExpressionAdd, mask(wp, 'R', -1250, -60), mask(wp, 'G', -1250, 40), -1100, 0)
z = mask(wp, 'B', -1250, 200)
fold = remap(sine(bin_(unreal.MaterialExpressionDivide, xy, scalar('FoldPeriod', 38.0, -1100, 100), -950, 0), -800, 0), 0.86, 1.0, -650, 0)
slow = remap(sine(bin_(unreal.MaterialExpressionDivide, xy, const(173.0, -1100, 300), -950, 300), -800, 300), 0.75, 1.0, -650, 300)
curtain = bin_(unreal.MaterialExpressionMultiply, fold, slow, -450, 100)
slat = remap(sine(bin_(unreal.MaterialExpressionDivide, z, scalar('SlatPeriod', 6.0, -1100, 450), -950, 450), -800, 450), 0.8, 1.0, -650, 450)
slatv = bin_(unreal.MaterialExpressionMultiply, slat, slow, -450, 450)
lerp = node(unreal.MaterialExpressionLinearInterpolate, -250, 250)
MEL.connect_material_expressions(curtain, '', lerp, 'A'); MEL.connect_material_expressions(slatv, '', lerp, 'B')
MEL.connect_material_expressions(scalar('Horizontal', 0.0, -450, 600), '', lerp, 'Alpha')
col = node(unreal.MaterialExpressionVectorParameter, -450, -200)
col.set_editor_property('parameter_name', 'Color'); col.set_editor_property('default_value', unreal.LinearColor(0.95, 0.58, 0.3, 1))
inten = scalar('Intensity', 0.3, -450, -80)
em = bin_(unreal.MaterialExpressionMultiply, bin_(unreal.MaterialExpressionMultiply, col, inten, -250, -120), lerp, -80, 0)
MEL.connect_material_property(em, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
MEL.connect_material_property(const(0.02, -250, 400), '', unreal.MaterialProperty.MP_BASE_COLOR)
MEL.connect_material_property(const(0.25, -250, 480), '', unreal.MaterialProperty.MP_ROUGHNESS)
MEL.recompile_material(m)
EAL.save_asset(P, False)

for name, horiz in (('MI_MS_WinLit_Dim', 0.0), ('MI_MS_WinLit_Warm', 0.0), ('MI_MS_WinLit_Amber', 0.0), ('MI_MS_InteriorDim', 1.0)):
    mi = unreal.load_asset(D + '/' + name)
    if not mi:
        continue
    if mi.get_editor_property('parent') != m:
        MEL.set_material_instance_parent(mi, m)
    MEL.set_material_instance_scalar_parameter_value(mi, 'Horizontal', horiz)
    MEL.update_material_instance(mi)
    EAL.save_asset(D + '/' + name, False)
    print(name, 'filho de M_Town_WinCurtain, Horizontal', horiz,
          MEL.get_material_instance_scalar_parameter_value(mi, 'Intensity'))
