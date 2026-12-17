# Script do ProgrammaticToolset (MCP): monta a arvore do WBP_RequestList
# como bilhete (post-it, Caveat) + carteirinha/RG (Courier Prime).
# Rodar com execute_tool_script (conteudo inteiro). Idempotente: apaga a
# arvore antiga (menos ListText e StatusText) e refaz.
import json

U = 'UMGToolSet.UMGToolSet.'
O = 'editor_toolset.toolsets.object.ObjectTools.'
WBP = {'refPath': '/Game/Library/UI/WBP_RequestList.WBP_RequestList'}
T = '/Game/Library/UI/WBP_RequestList.WBP_RequestList:WidgetTree.'
CAV = '/Game/Library/UI/Fonts/F_Caveat.F_Caveat'
COU = '/Game/Library/UI/Fonts/F_CourierPrime.F_CourierPrime'
ROB = '/Engine/EngineFonts/Roboto.Roboto'

def u(n, a):
    return execute_tool(U + n, json.dumps(a))['returnValue']

def setp(obj, vals):
    return execute_tool(O + 'set_properties', json.dumps({'instance': obj, 'values': json.dumps(vals)}))

def add(cls, name, parent=None, idx=-1):
    a = {'widgetBlueprint': WBP, 'widgetClass': {'refPath': '/Script/UMG.' + cls}, 'widgetDisplayName': name, 'childIndex': idx}
    if parent is not None:
        a['parentWidget'] = parent
    r = u('AddWidget', a)
    return r['widget'], r['slot']

def col(r, g, b, a=1.0):
    return {'SpecifiedColor': {'R': r, 'G': g, 'B': b, 'A': a}}

def lin(r, g, b, a=1.0):
    return {'R': r, 'G': g, 'B': b, 'A': a}

def font(obj, size, face='Regular', letter=0):
    return {'FontObject': obj, 'TypefaceFontName': face, 'Size': size, 'LetterSpacing': letter}

def text(name, parent, fnt, color, txt='', wrap=0):
    w, s = add('TextBlock', name, parent)
    v = {'Font': fnt, 'ColorAndOpacity': col(*color), 'Text': txt}
    if wrap:
        v['WrapTextAt'] = wrap
    setp(w, v)
    return w, s

def sizebox(name, parent, wdt=None, hgt=None):
    w, s = add('SizeBox', name, parent)
    v = {}
    if wdt:
        v.update({'bOverride_WidthOverride': True, 'WidthOverride': wdt})
    if hgt:
        v.update({'bOverride_HeightOverride': True, 'HeightOverride': hgt})
    setp(w, v)
    return w, s

def rot(w, deg):
    setp(w, {'RenderTransform': {'Angle': deg}, 'RenderTransformPivot': {'X': 0.5, 'Y': 0.5}})

def run():
    log = []
    root = {'refPath': T + 'Root'}
    # 1) tira ListText e StatusText da arvore antiga e apaga o resto
    names = [w['widgetName'] for w in u('GetWidgets', {'widgetBlueprint': WBP})['widgets']]
    for keep in ('ListText', 'StatusText'):
        if keep in names:
            u('MoveWidget', {'widgetBlueprint': WBP, 'widget': {'refPath': T + keep}, 'newParent': root})
    for old in ('Paper', 'Desk'):
        if old in names:
            u('RemoveWidget', {'widgetBlueprint': WBP, 'widget': {'refPath': T + old}})
    lt = {'refPath': T + 'ListText'}
    setp(lt, {'Visibility': 'Collapsed'})

    # 2) mesa: coluna com bilhete e carteirinha
    desk, dslot = add('VerticalBox', 'Desk', root)
    setp(dslot, {'bAutoSize': True, 'LayoutData': {'Offsets': {'Left': 36, 'Top': 0, 'Right': 0, 'Bottom': 0},
             'Anchors': {'Minimum': {'X': 0, 'Y': 0.45}, 'Maximum': {'X': 0, 'Y': 0.45}},
             'Alignment': {'X': 0, 'Y': 0.5}}})

    # --- bilhete (post-it) ---
    nw, nws = sizebox('NoteWrap', desk, wdt=330)
    setp(nws, {'HorizontalAlignment': 'HAlign_Left', 'Padding': {'Left': 8, 'Top': 0, 'Right': 0, 'Bottom': 0}})
    rot(nw, -2.0)
    nov, _ = add('Overlay', 'NoteOverlay', nw)
    sh, shs = add('Border', 'NoteShadow', nov)
    setp(sh, {'BrushColor': lin(0, 0, 0, 0.35)})
    setp(shs, {'Padding': {'Left': 7, 'Top': 9, 'Right': -7, 'Bottom': -9}, 'HorizontalAlignment': 'HAlign_Fill', 'VerticalAlignment': 'VAlign_Fill'})
    note, notes = add('Border', 'Note', nov)
    setp(note, {'BrushColor': lin(0.955, 0.76, 0.19), 'Padding': {'Left': 24, 'Top': 26, 'Right': 22, 'Bottom': 20}})
    setp(notes, {'HorizontalAlignment': 'HAlign_Fill', 'VerticalAlignment': 'VAlign_Fill'})
    nb, _ = add('VerticalBox', 'NoteBox', note)
    INK = (0.013, 0.026, 0.155)
    text('NoteHead', nb, font(CAV, 30), INK, 'Quero levar:')
    _, nts = text('NoteText', nb, font(CAV, 26), INK, '', 280)
    setp(nts, {'Padding': {'Left': 6, 'Top': 2, 'Right': 0, 'Bottom': 0}})
    u('ToggleWidgetAsVariable', {'widgetBlueprint': WBP, 'widget': {'refPath': T + 'NoteHead'}, 'bIsVariable': True})
    u('ToggleWidgetAsVariable', {'widgetBlueprint': WBP, 'widget': {'refPath': T + 'NoteText'}, 'bIsVariable': True})
    u('MoveWidget', {'widgetBlueprint': WBP, 'widget': {'refPath': T + 'StatusText'}, 'newParent': nb})
    setp({'refPath': T + 'StatusText'}, {'Font': font(CAV, 22), 'WrapTextAt': 280})
    # fita adesiva
    tp, tps = sizebox('Tape', nov, wdt=96, hgt=26)
    setp(tps, {'HorizontalAlignment': 'HAlign_Center', 'VerticalAlignment': 'VAlign_Top', 'Padding': {'Left': 0, 'Top': -12, 'Right': 0, 'Bottom': 0}})
    rot(tp, 5.0)
    tb, _ = add('Border', 'TapeStrip', tp)
    setp(tb, {'BrushColor': lin(1.0, 0.98, 0.9, 0.42)})

    # --- carteirinha / RG ---
    cw, cws = sizebox('CardWrap', desk, wdt=372)
    setp(cws, {'HorizontalAlignment': 'HAlign_Left', 'Padding': {'Left': 26, 'Top': 14, 'Right': 0, 'Bottom': 0}})
    rot(cw, 1.6)
    u('ToggleWidgetAsVariable', {'widgetBlueprint': WBP, 'widget': {'refPath': T + 'CardWrap'}, 'bIsVariable': True})
    cov, _ = add('Overlay', 'CardOverlay', cw)
    csh, cshs = add('Border', 'CardShadow', cov)
    setp(csh, {'BrushColor': lin(0, 0, 0, 0.35)})
    setp(cshs, {'Padding': {'Left': 6, 'Top': 8, 'Right': -6, 'Bottom': -8}, 'HorizontalAlignment': 'HAlign_Fill', 'VerticalAlignment': 'VAlign_Fill'})
    card, cards = add('Border', 'Card', cov)
    setp(card, {'BrushColor': lin(0.855, 0.776, 0.578), 'Padding': {'Left': 0, 'Top': 0, 'Right': 0, 'Bottom': 0}})
    setp(cards, {'HorizontalAlignment': 'HAlign_Fill', 'VerticalAlignment': 'VAlign_Fill'})
    cb, _ = add('VerticalBox', 'CardBox', card)
    band, _ = add('Border', 'CardBand', cb)
    setp(band, {'BrushColor': lin(0.021, 0.061, 0.038), 'Padding': {'Left': 14, 'Top': 6, 'Right': 14, 'Bottom': 6}})
    text('CardTitle', band, font(ROB, 12, 'Bold', 60), (0.855, 0.776, 0.578), 'LANTERN & LETTERS  ·  CARTEIRA DE LEITOR')
    body, _ = add('Border', 'CardBody', cb)
    setp(body, {'BrushColor': lin(0, 0, 0, 0), 'Padding': {'Left': 16, 'Top': 10, 'Right': 14, 'Bottom': 14}})
    hb, _ = add('HorizontalBox', 'CardRow', body)
    fl, fls = add('VerticalBox', 'Fields', hb)
    setp(fls, {'Size': {'SizeRule': 'Fill', 'Value': 1.0}})
    LBL = (0.155, 0.127, 0.091)
    TYP = (0.017, 0.013, 0.013)
    for lname, label, vname, size, face, top in (
            ('LblName', 'NOME', 'CardName', 19, 'Bold', 0),
            ('LblDoc', 'DOCUMENTO', 'CardDoc', 18, 'Regular', 6),
            ('LblExtra', 'LEITOR DESDE', 'CardExtra', 16, 'Regular', 6)):
        _, ls = text(lname, fl, font(ROB, 9, 'Bold', 80), LBL, label)
        setp(ls, {'Padding': {'Left': 0, 'Top': top, 'Right': 0, 'Bottom': 0}})
        text(vname, fl, font(COU, size, face), TYP, '', 250)
        for n in (lname, vname):
            u('ToggleWidgetAsVariable', {'widgetBlueprint': WBP, 'widget': {'refPath': T + n}, 'bIsVariable': True})
    # carimbo (carteirinha) / polegar (RG)
    sb, sbs = sizebox('SideWrap', hb, wdt=78, hgt=78)
    setp(sbs, {'VerticalAlignment': 'VAlign_Center', 'Padding': {'Left': 8, 'Top': 0, 'Right': 0, 'Bottom': 0}})
    rot(sb, -14.0)
    side, _ = add('Border', 'Side', sb)
    setp(side, {'Background': {'DrawAs': 'RoundedBox', 'TintColor': col(1, 1, 1, 0),
                 'OutlineSettings': {'CornerRadii': {'X': 39, 'Y': 39, 'Z': 39, 'W': 39},
                                     'Color': col(0.155, 0.045, 0.262, 0.75), 'Width': 3, 'RoundingType': 'FixedRadius'}},
                'HorizontalAlignment': 'HAlign_Center', 'VerticalAlignment': 'VAlign_Center'})
    st, _ = text('SideText', side, font(ROB, 11, 'Bold', 40), (0.155, 0.045, 0.262, 0.75), 'L & L\nACERVO')
    setp(st, {'Justification': 'Center'})
    for n in ('Side', 'SideText', 'CardBand', 'CardTitle', 'Card'):
        u('ToggleWidgetAsVariable', {'widgetBlueprint': WBP, 'widget': {'refPath': T + n}, 'bIsVariable': True})
    ok = u('CompileWidgetBlueprint', {'widgetBlueprint': WBP})
    return {'compiled': ok}
