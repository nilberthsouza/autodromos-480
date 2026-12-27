# Autódromos 480 — Corrida 3D

Jogo de corrida 3D em um único arquivo HTML, com carros comuns e seis circuitos de traçado e elevação reais. Renderiza em baixa resolução (**480×272 estilo PSP** ou **854×480**) com iluminação PBR, sombras, céu com nuvens e reflexos.

Feito com [Three.js](https://threejs.org/) r128 (carregado de CDN). Sem build, sem dependências locais: abra o `index.html` num navegador com internet.

| Interlagos | Spa-Francorchamps | Le Mans |
|---|---|---|
| ![Interlagos](screenshots/interlagos.jpg) | ![Spa](screenshots/spa.jpg) | ![Le Mans](screenshots/lemans.jpg) |

| Nürburgring GP | Nordschleife | Monaco |
|---|---|---|
| ![Nürburgring GP](screenshots/nurburgring-gp.jpg) | ![Nordschleife](screenshots/nordschleife.jpg) | ![Monaco](screenshots/monaco.jpg) |

## Pistas

| Pista | Extensão | Observação |
|---|---|---|
| Interlagos | 4,3 km | |
| Spa-Francorchamps | 7,0 km | Eau Rouge / Raidillon com a subida real |
| Le Mans | 13,6 km | Circuito de La Sarthe completo, com a ponte Dunlop |
| Nürburgring GP | 5,1 km | |
| Nordschleife | 20,8 km | Desnível de cerca de 290 m |
| Monaco | 3,3 km | Circuito de rua, com a subida até o Casino |

Os nomes das curvas aparecem na tela quando você passa por elas.

## Carros

Quatro modelos genéricos (sem marcas): compacto, sedã, hatch esportivo e perua. A carroceria é gerada por seções, com vincos laterais, caixas de roda com acabamento, vidros translúcidos que deixam ver o interior (bancos, painel, volante), grade, faróis, lanternas em barra, difusor, escapamento, placa, frisos e maçanetas. As rodas têm liga de 5 raios, disco e pinça de freio. Oito cores.

## Opções da corrida

- **Adversários:** de 0 a 15 carros controlados pela IA.
- **Posição de largada:** da pole (1º) até o último lugar do grid.
- **Voltas:** 1, 2, 3 ou 5.
- **Resolução:** PSP 480×272 ou 480p 854×480.

## Controles

| Ação | Teclado |
|---|---|
| Acelerar / frear e ré | ↑ `W` / ↓ `S` |
| Direção | ← → `A` `D` |
| Freio de mão | `Espaço` |
| Câmera | `C` |
| Reposicionar na pista | `R` |
| Pausa | `P` |
| Filtro suave / pixel | `F` |

Também funciona com controle (gamepad) e com toque no celular.

## Como os dados foram obtidos

- **Traçado:** [TUM racetrack-database](https://github.com/TUMFTM/racetrack-database) (Spa, Interlagos, Nürburgring GP), alinhado ao [OpenStreetMap](https://www.openstreetmap.org/) por correlação e ICP; Le Mans, Nordschleife e Monaco vêm direto do OpenStreetMap.
- **Elevação:** SRTM 30 m, via [OpenTopoData](https://www.opentopodata.org/).
- Os scripts Python que geram os dados estão em [`tools/`](tools). Eles são de referência: usam arquivos intermediários que não estão no repositório. O resultado já está embutido no `index.html`.

## Limitações

- A largura da pista, as áreas de escape e as arquibancadas são aproximadas; o cenário é genérico (sem box, sem o porto de Monaco).
- A elevação tem resolução de 30 m, então saltos curtos (como o do Flugplatz) aparecem suavizados.
- É um visual "realista de baixa resolução", não fotorrealista. Os modelos e as texturas são todos procedurais.
- As voltas de Le Mans (cerca de 6 min) e da Nordschleife (cerca de 11 min) são longas; comece com 1 volta.

## Licença e créditos

O código é distribuído sob a licença MIT (ver [LICENSE](LICENSE)).

Os dados de traçado embutidos no jogo têm licenças próprias:

- © colaboradores do OpenStreetMap, [ODbL](https://opendatacommons.org/licenses/odbl/)
- TUM racetrack-database, LGPL-3.0
- SRTM (NASA / USGS), domínio público

As placas de patrocínio e os nomes de marcas do jogo são fictícios.
