# Cidade: plano macro para o jogo completo (2026-11-29)

Base: o mapa de Cedar Point aprovado em 2026-11-28 (`docs/town/1_mapa_cidade.html`, 6 áreas, 4 saídas). Este documento acrescenta
o que faltava para o jogo: **o que cada área faz no gameplay**, **quais interiores existem de verdade na sua biblioteca da Fab**,
onde ficam puzzles, esconderijos e rotas de fuga, e **os limites** com que você vai trabalhar.
Regra de ouro: **todo prédio em que se entra é um ambiente pronto de um pacote que você já tem** (interior + exterior do mesmo autor).
Prédio sem pacote de interior fica só de fachada e fechado com motivo (tapume, porta trancada, vidro escuro).

## Os limites (o que molda todo o resto)
1. **Tamanho:** ~230 × 250 m no total, 6 áreas. A demo usa só a Main Street entre a Elm e a Church St (~100 m de rua).
2. **Interiores possíveis = pacotes com interior.** Os que você tem e que cabem numa cidade americana de 1996:

| Interior | Pacote (seu) | Onde fica no mapa | Papel no jogo |
|---|---|---|---|
| Livraria (hub) | Stationer | Main St, lado oeste | ponto de partida, puzzles das saídas |
| Lavanderia + loja de eletrodomésticos | Meridian King Wash (VOL55) | Main St leste, esquina da Elm | primeiro interior visitável; máquinas, depósito dos fundos |
| Diner | Double Triangle Diner | Main St leste (fundos do 05_B, entrando pela porta lateral) | cozinha, câmara fria, cardápio-pista |
| Delegacia | 1996 Police Headquarters (Dekogon) | Main St oeste, esquina da Church St | arquivo, celas, sala de provas: puzzle de documentos |
| Redação do jornal | 1970 Office Environment (Dekogon) | andar de cima do prédio da esquina da Elm (02_B) | microfilmes/arquivo: história da cidade |
| Apartamentos sobre as lojas | Suburbs VOL.24 Apartment | andares de cima do 05_A (vizinho da livraria) | janela do mezanino → escada de incêndio (saída 3) |
| Farmácia | Pharmacy/Drugstore (só prateleiras) + Stores VOL.1 | térreo do 05_C | itens de cura |
| Casa da Elm St | Meridian 55 Elm Street (VOL21) | Elm St oeste | sótão, porão, quintal: vai e vem de portões |
| Igreja | Meridian Sacred Pines (VOL12) + Church VOL.1/2 | atrás da fileira leste | torre = bússola na névoa; cripta/órgão |
| Cemitério | Church VOL.2 Graveyard, Cemetery VOL.1/3 | em volta da igreja até a mata | perseguição aberta, mausoléus |
| Hotel antigo | Anemoia Manor (interior) | ponta norte da Elm | saguão, quartos, elevador quebrado |
| Trailer | Meridian 14 Widow Street (VOL31) | Widow St / sul | primeiro esconderijo seguro |
| Escola | Meridian Cedar Point School (VOL57) | sul, junto ao lago | área grande do fim do jogo |
| Doca + casa do pescador | Moose's Dock House (VOL1), Seaside Docks VOL.1 | beira do lago | barco = um dos finais |
| Galeria pluvial | City Subway Tunnel (Dekogon) | sob a Main St | saída 4 (porão) até o lago |
| Bicicletaria | Bicycle Repair Shop (Barrel & Bark) | sul | atalho entre o sul e a Widow St |

3. **Fachadas da Main Street:** prédios prontos do demo do **Modular Building Set**, inteiros, só os baixos (3–5 andares:
   01_A, 02_B, 05_A, 05_B, 05_C). Os de 8–17 andares (03, 04, 06, 07) não entram: não existem numa cidade desse tamanho.
   O City Sample foi testado e **descartado** (prédios "Ref" são caixas de rascunho; os "Hero" são de metrópole e o material sai vermelho).
4. **Desempenho:** cada área é um subnível carregado por distância; a livraria é o nível base. Meta: ≤ 17,5 ms de GPU na vista do balcão.
5. **Escala de gente:** porta 2,1 m, andar 3,5 m (térreo 3,9 m), calçada 3–4 m, faixa 3,5 m, vaga 2,4 m, beco 4–6 m.

## Como o jogador circula (anel, nunca beco sem saída)
- **Anel 1 (centro):** Main St ↔ beco de serviço atrás da fileira oeste ↔ Elm St ↔ Main St. É o primeiro laço de fuga:
  o monstro vem por um lado, o jogador dá a volta pelo outro.
- **Anel 2 (leste):** estacionamento da Main St (lote E3) ↔ adro da igreja ↔ cemitério ↔ Church St.
- **Anel 3 (sul):** Church St ↔ Widow St (trailers) ↔ Shore Dr (lago) ↔ galeria pluvial ↔ porão da livraria.
- Portões e portas destrancados **ficam abertos** nas próximas saídas (progresso no mundo).

## Esconderijos (lugares com motivo, não caixas aleatórias)
- Main St: debaixo do balcão do diner, câmara fria (fecha por dentro), atrás das secadoras da lavanderia, cabine telefônica.
- Beco: caçamba de lixo com tampa, vão sob a escada de incêndio, garagens de madeira da Widow St.
- Elm/igreja: armário embutido da casa 55, confessionário, mausoléu aberto.
- Sul: armários (lockers) da escola, debaixo do trailer, casa de barcos.

## Puzzles (lugares fixos; o conteúdo vem depois)
- Delegacia: arquivo com fichas de empréstimo que batem com o histórico da livraria (mesmo tema da pele do monstro).
- Jornal: microfilme com a data do incêndio/acidente da cidade.
- Igreja: hinário com números faltando → combinação da cripta.
- Escola: biblioteca da escola espelha a livraria (o mesmo layout, errado).

## A demo (o que já está montado agora)
Só a Main Street vista pela porta da frente, sem interiores além da livraria:
- **Oeste:** 02_B (esquina da Elm) · beco de serviço de ~4 m · **livraria** · 05_A encostado · terreno baldio · 01_A (esquina da Church St).
- **Leste:** King Wash recuado com estacionamento (esquina da Elm) · 05_B em frente à porta · estacionamento aberto (lote E3, deixa ver a igreja) · 05_C (esquina).
- **Atrás da fileira leste:** a igreja (torre por cima dos telhados). **Elm St:** casas 55 Elm A e B.
- Ruas transversais fechadas por barreiras; névoa e limites do `BP_OutsideFog`.
- Tudo conferido pelo validador (`Tools/town_validate.py`): nenhuma peça de um prédio atravessa outro.

## Ferramentas (use nesta ordem para expandir)
1. `Tools/town_export_boxes.py` (no editor) + `Tools/town_plan_draw.py` (fora) → planta em PNG desenhada pelas medidas reais.
2. `Tools/demo_place.py` → predios prontos por lote (rótulos `DB_<lote>_`).
3. `Tools/town_sublevels.py` → posição dos subníveis (King Wash, igreja, casas).
4. `Tools/town_validate.py` → interseções, flutuantes, vãos suspeitos, escala esticada. **Só mostre ao usuário com zero interseções.**
5. `Tools/town_shot.py` → fotos da vista do jogador.
