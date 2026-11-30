"""Reposiciona os componentes do BP_OutsideFog para a rua aberta (vilarejo na nevoa).
Edita os templates do Blueprint (SCS), compila e salva. Rodar no console: py "<caminho>/town_fog.py"
Posicoes relativas ao ator (que fica em X 1050, Y 0, Z 0).
"""
import unreal, traceback
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\town_fog.log'
BP = '/Game/Library/Blueprints/BP_OutsideFog'

def log(*a):
    with open(LOG, 'a') as f:
        f.write(' '.join(str(x) for x in a) + '\n')

# nome: (rel_loc, rel_scale, extra)
LAYOUT = {
    # paredes e teto de nevoa dentro do volume de nevoa (ate 30 m), para tudo fundir na mesma cor
    'FogNorth': ((3000, 6800, 1250),  (72.0, 26.0, 1.0)),
    'FogSouth': ((3000, -6800, 1250), (72.0, 26.0, 1.0)),
    'FogTop':   ((3000, 0, 2500),     (72.0, 150.0, 1.0)),
    # elipsoide: a borda oeste encosta na fachada (X 1050), as paredes ficam dentro
    'LocalFog': ((5200, -1700, 0),    (52.0, 130.0, 60.0)),
}
BLOCKS = {
    # caixas que limitam onde o jogador anda la fora: calcadas e a rua ate a calcada da frente
    # recorte da demo (2026-11-28): a Main Street inteira da Church St (Y -6700) ate passar a Elm (Y 4100)
    'BlockEast':  ((1500, -1700, 200), (60, 5900, 200)),
    'BlockNorth': ((700, 4160, 200), (760, 60, 200)),
    'BlockSouth': ((700, -7560, 200), (760, 60, 200)),
}

# Caixa fechada (2026-11-27): o FogFar vira um cubo de dois lados que envolve a cidade inteira
# (sem frestas por onde o ceu aparecia); as outras paredes e o teto ficam ocultos.
BOX_LOC, BOX_SCALE = (1450, 0, 1350), (132.0, 184.0, 29.0)
# Cupula (2026-11-27 noite, 4o teste do usuario): a caixa mostrava quinas e virava "um troco em volta" de longe.
# Esfera de dois lados (sem arestas) em volta da cidade inteira; o material e o mesmo (cor + emissivo dia/noite).
# 2026-11-30: o componente FogFar foi APAGADO do BP_OutsideFog (a pedido do usuario: cortava coisas e a pintura de ceu
# do Stationer nao combinava). O SM_Sky_Box agora e escondido no jogo pelo BP_SkyBoxScaler; a nevoa da cena basta.
# Os valores abaixo ficam so como historico (o ramo FogFar nao acha mais o componente).
DOME_LOC, DOME_SCALE = (-1050, 0, 0), (-300.0, 300.0, 300.0)   # 2026-11-29 (fase 0): centro na origem, raio 97 m (dentro do SM_Sky_Box de 100 m), cobre as casas da Elm (antes cortadas)
_OLD_DOME_2 = (450, -1700, 0), (-150.0, 150.0, 150.0)   # 2026-11-28: centro (1500, -1700), raio 75 m (cobre da Church St a Elm; 2,3 + 75 < 100 m do Sky_Box)
_OLD_DOME = (450, 1000, 0), (-160.0, 160.0, 160.0)   # centro do mundo (1500, 1000, 0), raio 80 m: tem que ficar DENTRO do SM_Sky_Box do Stationer (raio 100 m na origem), senao as nuvens e passaros pintados nele aparecem; X negativo = esfera do avesso

def apply_box(c, name):
    if name == 'FogFar':
        c.set_editor_property('static_mesh', unreal.load_asset('/Engine/BasicShapes/Sphere'))
        c.set_editor_property('relative_location', unreal.Vector(*DOME_LOC))
        c.set_editor_property('relative_rotation', unreal.Rotator(0, 0, 0))
        c.set_editor_property('relative_scale3d', unreal.Vector(*DOME_SCALE))
        try:
            c.set_relative_location(unreal.Vector(*DOME_LOC), False, False)   # na instancia o set_editor_property nao pegava
        except Exception:
            pass
        c.set_editor_property('visible', True)
        c.set_editor_property('hidden_in_game', False)
        c.set_editor_property('cast_shadow', False)
    elif name in ('FogNorth', 'FogSouth', 'FogTop'):
        c.set_editor_property('visible', False)
        c.set_editor_property('hidden_in_game', True)

def run():
    open(LOG, 'w').close()
    bp = unreal.load_asset(BP)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    for h in handles:
        data = lib.get_data(h)
        obj = lib.get_object(data)
        if obj is None:
            continue
        name = obj.get_name().replace('_GEN_VARIABLE', '')
        if name in LAYOUT:
            loc, sc = LAYOUT[name]
            obj.set_editor_property('relative_location', unreal.Vector(*loc))
            obj.set_editor_property('relative_scale3d', unreal.Vector(*sc))
            log('set', name, loc, sc)
        apply_box(obj, name)
        if name in BLOCKS:
            loc, ext = BLOCKS[name]
            obj.set_editor_property('relative_location', unreal.Vector(*loc))
            obj.set_editor_property('box_extent', unreal.Vector(*ext))
            log('set', name, loc, ext)
        if name == 'Ground':
            obj.set_editor_property('visible', False)
            obj.set_editor_property('hidden_in_game', True)
            log('hide Ground (o chao agora e a rua de verdade)')
        if name == 'LocalFog':
            obj.set_editor_property('radial_fog_extinction', 0.22)
            obj.set_editor_property('height_fog_extinction', 0.35)
            obj.set_editor_property('height_fog_falloff', 700.0)
            obj.set_editor_property('fog_albedo', unreal.LinearColor(0.62, 0.66, 0.72, 1.0))
            for p in ('radial_fog_extinction', 'height_fog_extinction', 'height_fog_falloff', 'height_fog_offset', 'fog_albedo', 'fog_phase_g'):
                try:
                    log('  LocalFog', p, obj.get_editor_property(p))
                except Exception as e:
                    log('  noprop', p, e)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    # a instancia na cena pode ter valores proprios gravados: iguala aos do BP
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        if a.get_class().get_name() != 'BP_OutsideFog_C':
            continue
        for c in a.get_components_by_class(unreal.SceneComponent):
            n = c.get_name()
            if n in LAYOUT:
                c.set_editor_property('relative_location', unreal.Vector(*LAYOUT[n][0]))
                c.set_editor_property('relative_scale3d', unreal.Vector(*LAYOUT[n][1]))
            if isinstance(c, unreal.StaticMeshComponent):
                apply_box(c, n)
            if isinstance(c, unreal.LocalFogVolumeComponent):
                c.set_radial_fog_extinction(0.22); c.set_height_fog_extinction(0.35); c.set_height_fog_falloff(700.0); c.set_fog_albedo(unreal.LinearColor(0.62, 0.66, 0.72, 1.0))
        a.modify()
        log('instance synced', a.get_actor_label())
    unreal.EditorLoadingAndSavingUtils.save_packages([p for p in list(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()) + list(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()) if p.get_name().startswith('/Game/Library')], True)  # so o que e nosso (nunca Stationer/pacotes)
    log('saved', unreal.EditorAssetLibrary.save_asset(BP, False))

try:
    run()
except Exception:
    log(traceback.format_exc())





