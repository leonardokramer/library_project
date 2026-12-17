# Setup — clonar e abrir o projeto

## Requisitos
- **Unreal Engine 5.8** (`EngineAssociation: 5.8` no `.uproject`).
- **Git + Git LFS.** Rode `git lfs install` uma vez por máquina. Os `.uasset`/`.umap` vão pelo LFS (veja `.gitattributes`).
- **Pacote da Fab "Stationer" (Barrel & Bark):** https://www.fab.com/listings/367b3203-faa7-4f94-8302-0d87f7768c25
- **Pacote da Fab "1996 Police Headquarters" (Dekogon):** https://www.fab.com/listings/ca315ca8-0bee-4e2c-846e-6995f029c797 (classificação Mature: precisa liberar o filtro de conteúdo maduro na conta). Só usamos o computador do balcão.
- **Pacote da Fab "Jobsite VOL.12 - Office" (Dekogon):** https://www.fab.com/listings/c657df25-2ce6-4a62-a147-58778e3085ac (ainda não usado na cena).
- **Pacote da Fab "Jobsite VOL.3 - Postal Service" (Dekogon):** https://www.fab.com/listings/0d1140d4-9ce8-4f6f-9b39-449f9a32c80d (entra em `/Content/JOBSITE/VOL3_PostalService/`; ainda não usado).
- **Pacotes da Fab "Suburbs VOL.24 - Apartment" (https://www.fab.com/listings/7788e6f4-2221-4e1d-9f3e-59614b969474, Mature) e "Suburbs VOL.1 - Wall Decor" (https://www.fab.com/listings/8ba1a4aa-011c-470d-9408-7e22d77b95f5), da Dekogon:** o Apartment entra em `/Content/SUBURBS/VOL24_Apartment/` (1,3 GB) e o Wall Decor em `/Content/House_Decor/`. Ainda não usados.

## O que NÃO está no git
- `/Content/Stationer/` (cerca de 2 GB). Ignorado de propósito: a licença da Fab não permite redistribuir os assets, e o tamanho estoura a cota de LFS. **Todo o nível `L_Library` depende dele.**
- `/Content/PoliceDepartment/` (cerca de 57 MB, só os meshes e materiais do computador, telefone e mouse pad migrados do projeto da delegacia) , `/Content/JOBSITE/` (Jobsite VOL.12 e VOL.3) , `/Content/SUBURBS/` (Apartment) e `/Content/House_Decor/` (Wall Decor). Ignorados pelo mesmo motivo. **O computador do balcão (`Computer_Counter`) e o `MI_ComputerScreen` dependem do `PoliceDepartment`**; sem ele a tela e o computador aparecem como referência quebrada.
- **Roupas de MetaHuman da Fab** (`/Content/Fab/MetaHuman/`: `WI_SleevelessShirt`, `WI_OA_Cargopants`, `WI_OA_Runningshoes`, `WI_OA_Jeansakn`, `WI_SleevelessTurtleneck` e outras): baixe de novo pela biblioteca da Fab (*Add to Project*). Licença da Fab.
- **Clientes MetaHuman (2026-11-26):** os 9 `MHC_<Nome>` (bases do Creator) e as montagens `MH_<Nome>` em `/Content/Library/Characters/Metahumans/Customers/` ficam fora do git (tamanho). O OneDrive guarda uma cópia. **Para refazer as montagens** a partir dos `MHC_*`: feche o editor e rode `Tools\mh_build_all.ps1 -Names Helena,Marcos,...` (rig, texturas e Assembly por Python). Se os `MHC_*` se perderem, a receita (presets, misturas, roupas e cores) está no [CUSTOMERS_METAHUMAN.md](CUSTOMERS_METAHUMAN.md).
- **`MH_Monster` (2026-11-04):** MetaHuman monstro das aparições (pasta + asset em `/Content/Library/Characters/Metahumans/`, ~200 MB). Ignorado pelo mesmo motivo. Receita completa para refazer em [MONSTER_METAHUMAN.md](MONSTER_METAHUMAN.md).
- Pastas geradas: `Binaries/`, `DerivedDataCache/`, `Intermediate/` e `Saved/`.

## Restaurar numa máquina nova
1. `git clone <repo>` e depois `git lfs pull`.
2. Pela Fab, no launcher ou no próprio editor, adicione o pacote **Stationer** a este projeto. Ele precisa ficar exatamente em **`/Content/Stationer/`**, sem renomear a pasta.
2b. Para o computador do balcão: baixe o projeto **1996 Police Headquarters** como projeto separado (versão 5.7 ou abra com a 5.8 e converta uma cópia) e use *Asset Actions → Migrate* de `SM_ComputerMonitor_01a`, `SM_ComputerCPU_01a`, `SM_ComputerKeyboard_01a`, `SM_ComputerMice_01a`, `SM_Computer_01a` e `SM_Telephone_01a` para `/Content/` deste projeto (vai para `/Content/PoliceDepartment/`, com o `MasterMaterial`). O Jobsite VOL.12 entra por *Add to Project*, em `/Content/JOBSITE/`.
3. Abra o `library_project.uproject`. O mapa padrão é `/Game/Library/Maps/L_Library`.
4. Se o Unreal perguntar sobre `GameFeatureData` no Asset Manager, aceite. A entrada já está no `Config/DefaultGame.ini`.

## O que está no repo e veio do template First Person
`/Content/FirstPerson`, `/Content/Input` e `/Content/Characters/Mannequins` (cerca de 95 MB). Entram no git
normalmente: o template é da Epic. O `BP_LibraryCharacter` e o `BP_LibraryGameMode` herdam dos Blueprints
do `FirstPerson`, então essas pastas **não podem ser apagadas** sem reparentar os dois.
As armas (`/Content/Weapons`), o `LevelPrototyping`, o mapa `Lvl_FirstPerson` e as animações de arma foram
removidos na limpeza de 2026-10-29 (estão no histórico do git se precisar).

## Configs importantes (já no repo)
- `Config/DefaultEngine.ini`:
  - Mapa padrão = L_Library.
  - Object Channel **`PlaceZone`** (`ECC_GameTraceChannel1` = `ObjectTypeQuery7`) e o perfil de colisão `PlaceZone`.
  - Lumen.
  - **Mudanças de canal ou perfil exigem reiniciar o editor.**
- `.mcp.json`: servidor MCP do Unreal em `http://127.0.0.1:8000/mcp`. Depende dos plugins `ModelContextProtocol` e `AllToolsets` (habilitados no `.uproject`). O AllToolsets liga o plugin GameFeatures.

## Pacotes de terceiros reduzidos (2026-10-30)
Depois do enriquecimento, os quatro pacotes (`PoliceDepartment`, `JOBSITE`, `SUBURBS`, `House_Decor`) foram **reduzidos aos 116 assets realmente usados pela cena**, de 1,9 GB para ~460 MB. A lista está em [PACK_ASSETS_IN_USE.txt](PACK_ASSETS_IN_USE.txt). Para usar outra peça de um desses pacotes, adicione o pacote de novo pela Fab (Add to Project) e depois apague o que não for usar, **pelo sistema de arquivos com o editor fechado** (veja a armadilha no MCP_WORKFLOW).

## Pacotes da rua (2026-11-27)
Fora do git, como os outros: `Content/MERIDIAN` (Meridian 1988: King Wash Stripmall VOL 55), `Content/BUILDINGS` (Buildings VOL.13 Sidewalks), `Content/LIGHTING` (Lighting VOL.5 Exterior Lights) e `Content/REALISTIC_MATERIALS` (Realistic Materials VOL.6 Roads & Sidewalks), todos da Dekogon na biblioteca Fab do usuário.
- **Restaurar:** no Epic Launcher, "Adicionar ao projeto" de cada um num projeto vazio 5.8 (o `library_project` não aceita direto) e copiar as pastas para `Content/` com `robocopy /E`.
- **Enxugar:** com o editor aberto, `py "Tools/pack_deps.py"` grava `Saved/pack_keep.txt` (o que `/Game/Library` usa); com o editor **fechado**, `powershell -File Tools/pack_trim.ps1` (simulação) e depois com `-Apply`.

## Limpeza de 2026-11-29
Apagadas (pelo sistema de arquivos, com o editor fechado, depois de simulação) as partes dos pacotes de terceiros que nada em `/Game/Library` usa: `Tools/pack_deps.py` (no editor) grava `Saved/pack_keep.txt`; `Tools/pack_trim.ps1` (sem `-Apply` = simulação). Pacotes cobertos: MERIDIAN, BUILDINGS, LIGHTING, REALISTIC_MATERIALS, Vehicles, CitySampleBuildings, Signage, IndustrialPark_Meshingun, DoubleTriangle, FENCES, DECALS, Foliage_Sets. O Modular Building Set ficou **inteiro** (os prédios prontos de `Saved/DemoBuildings` precisam do kit todo). Para usar de novo algo apagado, reinstale o pacote pela Fab. O cache compartilhado do Unreal (`%LOCALAPPDATA%\UnrealEngine\Common`, ~68 GB) não foi apagado: se refaz sozinho, mas a primeira abertura depois de apagá-lo recompila tudo.

## Pacotes de som (2026-12-17)
Fora do git, instalados pela Fab (licença Personal grátis): *Essential Footsteps SFX* e *Essential Ambience SFX* (Sound Kajiya) e *Sounds of Horror* (LazerSounds). Pastas `Content/Essential_Foosteps_SK` (com o erro de grafia do vendedor), `Content/Essential_Ambience_SK` e `Content/SoundsOfHorror`. Para restaurar, reinstale pela Fab (links no [SOUND_PLAN.md](SOUND_PLAN.md)).

## Limpeza de 2026-12-17 (quarentena)
Signage e REALISTIC_MATERIALS tinham voltado inteiros (reinstalados para as lojas), então a limpeza foi refeita com um levantamento mais completo.
- **Levantar (editor aberto):** `Tools/audit_all_unused.py` parte de todo `/Game/Library` (mapas, subníveis, BPs) e do `L_Stationer`, segue as dependências duras e leves e grava `Saved/audit_reach.txt` (o que fica), `Saved/audit_unreached.txt` e `Saved/audit_library_orphans.txt` (assets nossos que nada referencia, para revisão manual). Antes de mover, confira os caminhos citados nos `Tools/*.py`: os scripts da cidade escolhem peças por pasta.
- **Mover (editor fechado):** `Tools/pack_quarantine.ps1` (sem `-Apply` = simulação). Ele **move** para `C:\Users\krame\LibraryQuarantine_2026-12-17\Content`, mantendo as pastas. Para desfazer, mova de volta para `Content\`.
- **Movidos:** 3.149 arquivos, 22,8 GB (Signage 14,0, REALISTIC_MATERIALS 6,6, DECALS 1,4, Vehicles 0,7, IndustrialPark 0,13). Os 254 pacotes em uso desses pacotes foram conferidos em disco. O editor abriu o mapa sem nenhuma importação falhando, e o Play rodou sem erro.
- **Ficaram de propósito:** ModularBuildingSet (kit inteiro), DoubleTriangle (o `town_shops.py` copia o mapa de demonstração), LIGHTING e Trash (citados por scripts), MERIDIAN (41 GB, todos em uso), Fab/MetaHuman (3,5 GB de roupas sem uso, guardadas para os trajes futuros), MetaHumans/Common e Stationer.
- **Assets nossos sem referência:** 401 (2,4 GB). Quase tudo é sobra da montagem dos MetaHumans (fora do git, sem como recuperar), mais os BPs de Debug, as animações do Mixamo e as peças antigas da caçadora. Nada foi mexido.
- **Falta:** apagar a quarentena depois do teste do usuário em jogo.
