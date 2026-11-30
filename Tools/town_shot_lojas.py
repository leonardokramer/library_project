"""Vistas das lojas da Main Street para o critico (rodada 8 em diante; as da rodada 7 nao tinham ficado gravadas).
Rodar com o Simulate ligado e o relogio a noite (BP_GameClock.DebugStartMinutes 1260-1319). Usa town_shot.run;
fotos em Saved/TownShots/<nome>.png."""
import importlib.util, os
spec = importlib.util.spec_from_file_location('town_shot', os.path.join(os.path.dirname(__file__), 'town_shot.py'))
ts = importlib.util.module_from_spec(spec); spec.loader.exec_module(ts)
SHOTS = [
    ('01_porta',         (1150, 207, 170),    (0, 0)),
    ('02_porta_direita', (1150, 207, 170),    (0, -38)),
    ('03_diner_calcada', (2260, -650, 170),   (-4, -55)),
    ('04_diner_vidro',   (2240, -1180, 215),  (-4, -13)),
    ('05_vazia_vidro',   (2330, -330, 170),   (-6, 0)),
    ('06_rua_norte',     (1750, -2300, 170),  (0, 90)),
    ('07_rua_sul',       (1750, 2300, 170),   (0, -90)),
    ('08_fachada_e2',    (1700, -700, 150),   (14, -10)),
    ('09_kingwash',      (3150, 2050, 170),   (6, 10)),
    ('10_neon',          (2300, -1400, 230),  (0, 0)),
    ('11_bike',          (2150, -1580, 260),  (-38, -40)),
    ('12_lease',         (2330, -267, 160),   (0, 0)),
    ('14_poca',          (1640, -1330, 170),  (-33, -145)),   # poca da sarjeta oeste, de perto
    ('15_asfalto',       (1750, -600, 170),   (-35, 90)),     # asfalto de perto (como a foto do usuario)
    ('16_slw_perto',     (2075, -280, 170),   (-20, -92)),     # de frente para o poste PR_StreetLight_25: o reflexo aparece   # poca Single Layer Water de teste, de perto
    ('17_slw_longe',     (1700, -3300, 170),  (-3, 88)),      # a mesma poca de longe (nao pode parecer flutuar)
    ('13_elm',           (1500, 3700, 170),   (0, 0)),       # rua lateral (Elm) a partir da Main
]
import unreal
ts.run(SHOTS, delay=float(getattr(unreal, 'SHOT_DELAY', 0.0)))
unreal.SHOT_DELAY = 0.0
