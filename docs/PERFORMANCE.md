# Desempenho da demo

## Como medir (2026-12-17)
- **Volta automática:** `Tools/perf_tour.py`. Com o Play rodando e o vigia (`Tools/ed_watch.py`) ligado, ele leva o jogador a 8 pontos fixos. Em cada ponto: espera 4 s, grava 5 s de `csvprofile` (tempo de quadro por thread, chamadas de desenho, luzes), roda um `profilegpu` (marcado no log com `PERF_PT <ponto>`) e tira uma foto (`Saved/Screenshots/WindowsEditor`).
  - Pontos: `balcao`, `terreo_meio`, `porta_dentro`, `mezz_atrio`, `mezz_leitura`, `rua_sul`, `rua_norte` e `rua_fachada` (fachada vista da rua, com o interior pelas janelas).
  - Nome da rodada em `Saved/perf_label.txt`; só alguns pontos com `Saved/perf_points.txt` (ex.: `balcao,mezz_atrio`). Resultado em `Saved/perf_tour_<nome>.json`.
- **Relatório:** `python Tools/perf_tour_report.py dia noite`. Mostra, por ponto, as médias de quadro, game thread, render thread, RHI e GPU, mais o p95, o que mais pesa em cada thread e as contagens (draw calls, sombras, luzes).
- **Noite:** `BP_GameClock.DebugStartMinutes` 1260 na instância antes do Play, e **voltar a 0** no fim.
- **Experimentos sem salvar:** `Tools/perf_experiment.py` muda só o mundo do Play, conforme `Saved/perf_exp.txt`: `props_noshadow`, `books_noshadow`, `trio_one`, `lights_noshadow`.
- **Auditoria de sombras:** `Tools/perf_shadow_audit.py` (mundo do editor) → `Saved/perf_shadow_audit.txt`. Lista as luzes com sombra por região e as malhas sem Nanite que fazem sombra.
- Para ligar o vigia sem digitar no console: ator temporário `BP_PyRunner` com `Cmd` = `py "<projeto>/Tools/ed_watch.py"`, Simulate por 2 s, parar e apagar o ator.
- Unreal em primeiro plano: `Tools/fg.ps1 set` antes da volta.

## Medição de 2026-12-17 (High, RTX 2070 Super + i9-9900KF, PIE no viewport)
Médias em ms. **render** = render thread da CPU.

| ponto | dia: quadro / render / GPU | noite: quadro / render / GPU |
|---|---|---|
| balcao | 31,9 / 31,9 / 16,0 | 33,8 / 33,7 / 15,3 |
| terreo_meio | 27,2 / 27,2 / 15,9 | 25,3 / 25,3 / 14,6 |
| porta_dentro | 18,0 / 18,0 / 16,4 | 17,6 / 17,5 / 16,0 |
| mezz_atrio | 31,2 / 31,2 / 17,3 | 30,5 / 30,1 / 16,3 |
| mezz_leitura | 30,1 / 30,2 / 16,7 | 29,1 / 29,1 / 15,7 |
| rua_sul | 17,3 / 17,3 / 14,2 | 16,6 / 16,2 / 13,0 |
| rua_norte | 16,6 / 11,8 / 14,0 | 16,2 / 11,8 / 12,5 |
| rua_fachada | 30,6 / 31,3 / 15,6 | 30,8 / 30,8 / 13,5 |

**Diagnóstico:**
- O gargalo é a **render thread (CPU)**, não a GPU. A GPU fica entre 13 e 17 ms em todos os pontos.
- Onde a loja aparece, a render thread passa 13–15 ms **esperando o preparo das sombras** (`EventWait/Shadows`), com 3.300–4.200 draw calls só de sombra.
- A causa é a soma de três coisas:
  - as **72 luzes locais da loja fazem sombra** (todas móveis, por causa do `BP_LightRig`);
  - **8.364 instâncias de malha sem Nanite** fazem sombra dentro da loja;
  - a sombra virtual (VSM) redesenha na CPU cada malha sem Nanite para cada luz que a alcança. O aviso de estouro da VSM está escondido no `DefaultEngine.ini` (`r.Shadow.Virtual.AllowScreenOverflowMessages=0`).
- Das 8.364 instâncias, **~5.200 são miudezas do Stationer**: 5.146 atores soltos de canetas, potes de tinta e cadernos nas prateleiras e vitrines. Outras ~2.400 são livros (`BP_Book` e decorativos).

**Experimentos (só no Play, noite, cumulativos; quadro em ms):**

| teste | balcao | mezz_atrio | rua_fachada |
|---|---|---|---|
| como está | 33,8 | 30,5 | 30,8 |
| miudezas sem sombra | 24,9 | 22,9 | 25,3 |
| + 1 sombra por trio de spots | 25,2 | 23,3 | 25,3 |
| + livros sem sombra | 21,3 | 19,9 | 20,6 |
| nenhuma luz da loja com sombra (teto) | 18,7 | 18,3 | 19,6 |

- Nas fotos do balcão (`ScreenShot00723` = hoje, `00731` = sem a sombra das miudezas, `00737` = sem a sombra também dos livros), **a diferença não se vê**.
- Deixar só 1 spot de cada trio com sombra **não ajuda**: a sombra das luzes é barata, o caro é o número de malhas sem Nanite.
- **Depois disso, o limite passa a ser a game thread**, com ~16 ms no editor (UI 2–2,8 ms; o resto é overhead do PIE) **e a GPU**, com ~15 ms.
- Os números do PIE incluem o overhead do editor. Confirmar numa versão empacotada.

⚠️ O experimento `books_noshadow` (e a 1ª passada do `perf_noshadow.py`) filtrava `SM_Book`, que também pega as **estantes** (`SM_Bookshelf_*`). O ganho de −3,6 ms dessa linha inclui a sombra das estantes. O script já foi corrigido.

## Aplicado (2026-12-17, aprovado pelo usuário)
`Tools/perf_noshadow.py` (vigia, mundo do editor; `Saved/perf_noshadow_save.txt` = 1 para salvar só os mapas `/Game/Library`). O script é idempotente e mexe só nos componentes dos atores da loja, não nos assets:
- **5.245 miudezas do Stationer sem sombra**: canetas, lápis, potes de tinta, cadernos etc.
- **~2.270 livros sem sombra**: `BP_Book` e livros decorativos `SM_Book_*`/`SM_BookX_*`.
- **Estantes com sombra** (padrão do BP). A 1ª passada tinha desligado por engano e foi restaurada.
  - ⚠️ Nas estantes, mudar `cast_shadow` com notificação roda o construction script a cada propriedade e reaplica o valor antigo das outras peças. Por isso o script usa `PropertyAccessChangeNotifyMode.NEVER`.

Resultado (quadro em ms, antes → depois):

| ponto | dia | noite |
|---|---|---|
| balcao | 31,9 → 22,2 | 33,8 → 22,0 |
| terreo_meio | 27,2 → 20,5 | 25,3 → 18,7 |
| porta_dentro | 18,0 → 17,7 | 17,6 → 17,1 |
| mezz_atrio | 31,2 → 21,7 | 30,5 → 21,3 |
| mezz_leitura | 30,1 → 21,9 | 29,1 → 20,6 |
| rua_sul / rua_norte | ~17 → ~16,6 | ~16,5 → ~16,5 |
| rua_fachada | 30,6 → 22,1 | 30,8 → 21,0 |

- A render thread ainda é o limite dentro da loja, mas a sobra caiu para ~21 ms.
- Na fila vêm a game thread (~16 ms no editor) e a GPU (~15–17 ms).
- Fotos de noite: `ScreenShot00726` (antes) e `00754` (depois), mezanino. Não há diferença visível; só as prateleiras de potes ficaram um pouco mais chapadas.

## MegaLights (testado no Play em 2026-12-17; adiado)
**Decisão do usuário (2026-12-17):** continua desligado por enquanto. Exige placa com ray tracing e não se sabe quais placas os jogadores terão. Volta quando houver menu de configurações gráficas, como opção (ligado só onde houver RT). Ao fazer o menu, lembre desta opção e teste os sustos com luzes piscando.
- O projeto tem `r.MegaLights.EnableForProject` **0** (desligado). Com ele ligado, as sombras das luzes locais são feitas por ray tracing na GPU, com custo fixo. Some o preparo de sombra por luz na CPU (`ShadowInitDynamic`, ~5 ms nos workers). O sol continua com VSM.
- Teste: `cvar:r.MegaLights.EnableForProject 1` no `perf_experiment.py`. Quadro em ms, sem → com MegaLights:

| ponto | dia | noite |
|---|---|---|
| balcao | 23,2 → 18,5 | 21,7 → **16,7** |
| terreo_meio | — | 18,9 → **16,0** |
| mezz_atrio | 21,8 → 17,6 | 20,7 → **16,4** |
| mezz_leitura | — | 20,6 → **16,1** |
| rua_fachada | 22,1 → 18,0 | — |

- **A GPU não ficou mais cara:** 16–17 ms de dia e 14–15 ms à noite com MegaLights, contra 15–18 ms sem. À noite a render thread cai para ~11 ms, e o limite passa a ser a game thread (~16 ms no PIE).
- **Visual:** fotos `ScreenShot00760` × `00763` (dia, mezanino), `00768` × `00772` (noite, balcão) e `00771` × `00775` (noite, mezanino). Quase igual: um pouco mais de contraste e sombra de contato nas estantes, e o fundo do mezanino um pouco mais escuro. Não há ruído visível nas fotos paradas.
- **Riscos a testar em jogo antes de aprovar:**
  - luzes piscando (`BP_DarkZone`, apagões, `LightRig`): o MegaLights tem `LightPowerDelta` para luz que acende de repente, mas pode dar rastro ou ruído;
  - a `FaceLight` dos sustos;
  - o cabelo do MetaHuman;
  - a névoa volumétrica.
  - O próprio cvar diz "Experimental feature" e exige ray tracing por hardware: placas sem RT ficam sem ele. Nesse caso, precisa de opção no menu de qualidade.
- Para ligar de vez: `r.MegaLights.EnableForProject=1` em `[/Script/Engine.RendererSettings]` do `DefaultEngine.ini`.

## Game thread no PIE
- Com MegaLights, o quadro fica limitado pela game thread (~16 ms).
- O que se mede dela soma uns 6 ms: UI 2–3, TickActors ~1,2, Animation ~0,6, física ~0,5. O resto é overhead do editor.
- A "UI" no PIE inclui o Slate do editor inteiro, não só os widgets do jogo.
- **Só a versão empacotada mostra o custo real.** Não vale otimizar a game thread antes dessa medida.

## Próximos passos possíveis
1. Juntar as miudezas em malhas instanciadas (ISM/HISM) ou Merge Actors: menos atores e draw calls no passe base também.
2. Ver o que sobrou de sombra: 2.400–3.000 draw calls de `ShadowDepths` dentro da loja; listar de novo com o `perf_shadow_audit.py`.
3. Juntar as miudezas em malhas instanciadas (ISM/HISM) ou Merge Actors: menos atores e draw calls no passe base também.
4. Game thread: ver o custo de UI (2–2,8 ms) e o tick dos atores.
5. Medir numa versão empacotada (Development e Shipping) e no PSO cache.
