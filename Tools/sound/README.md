# Scripts de som

Passos (2026-12-17). Rodar pelo vigia (`Saved/ed_cmd.txt`), nesta ordem, só para refazer do zero:
1. `Tools/sound_steps_build.py`: cria `ATT_Footsteps` e o `BPC_Footsteps` com as variáveis.
2. `Tools/sound/steps_run.py`: escreve as funções e o tick a partir de `steps_dsl.json` (modo `new`: pula as funções que já existem; para reescrever uma, ponha `"replace"` como 5º item dela).
3. `Tools/sound_steps_attach.py`: valores padrão e componente `Footsteps` no jogador e no `BP_Customer`.
