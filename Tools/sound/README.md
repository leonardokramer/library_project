# Scripts de som

Passos (2026-12-17). Rodar pelo vigia (`Saved/ed_cmd.txt`), nesta ordem, só para refazer do zero:
1. `Tools/sound_steps_build.py`: cria `ATT_Footsteps` e o `BPC_Footsteps` com as variáveis.
2. `Tools/sound/steps_run.py`: escreve as funções e o tick a partir de `steps_dsl.json` (modo `new`: pula as funções que já existem; para reescrever uma, ponha `"replace"` como 5º item dela).
3. `Tools/sound_steps_attach.py`: valores padrão e componente `Footsteps` no jogador e no `BP_Customer`.

Ambiente (fase 2, 2026-12-17), na mesma lógica:
1. `python Tools/sound/hum_synth.py` (fora do editor, precisa de numpy): gera `RawAudio/Ambience/S_LightHum.wav`.
2. `ambience_assets.py`: importa o zumbido (em laço) e cria o reverb `RE_Library`.
3. `ambience_build.py`: cria o `BP_Ambience`, os 4 `AudioComponent` e as variáveis.
4. `ambience_setters.py`: funções `AudioVol`/`AudioLPF` (o nó do `AudioComponent` criado com `create_node(declaring_class=...)`; o DSL pega o do `SynthComponent`).
5. `ambience_run.py`: escreve as funções de `ambience_dsl.json` e aplica `ambience_defaults.py`.
6. `ambience_place.py`: põe o ator `Ambience` na `L_Library` e salva o mapa.
Teste: `ambience_test.py` com o PIE ligado (log em `Saved/amb_test.log`).

Luz (2026-12-17): `python Tools/sound/lights_cut.py` (corta `RawAudio/Lights/src`, com `audio_io.py`, que lê AIFF sem ffmpeg) → `lights_build.py` (importa, troca o zumbido e escreve a falha). Cena para ouvir: `listen_test.py`.
