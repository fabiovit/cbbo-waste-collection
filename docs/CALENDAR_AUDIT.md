# Calendar audit / Verifica calendari — 2026-12-24

Source: direct HTTP downloads of each official municipality page and the site’s [calendar JavaScript](https://www.cbbo.it/themes/custom/megaw/js/calendario-comuni.js?v=1). Each published date is mapped by its array name; closure and non-door-to-door events are excluded. Both Mazzano zones are independently checked. The comparison counts days with a different set of waste types in 2026, not individual pickups. Holiday differences include the listed national public holidays only; all other date differences are also counted in the total.

| Municipality | 2026 differing days (old fallback) | Holiday days differing | 25 Dec | 26 Dec | 1 Jan 2027 | 6 Jan 2027 | Last published pickup |
|---|---:|---:|---|---|---|---|---|
| [acquafredda ](https://www.cbbo.it/acquafredda) | 2 | 0 | — | organic | — | plastic | 2028-01-08 |
| [barbariga ](https://www.cbbo.it/barbariga) | 62 | 0 | — | organic | — | organic, paper | 2028-01-08 |
| [calvisano ](https://www.cbbo.it/calvisano) | 5 | 3 | — | organic, residual, sanitary | — | plastic | 2028-01-08 |
| [capriano-del-colle ](https://www.cbbo.it/capriano-del-colle) | 3 | 3 | — | organic | — | — | 2028-01-07 |
| [carpenedolo ](https://www.cbbo.it/carpenedolo) | 6 | 3 | — | organic, sanitary | — | residual | 2028-01-08 |
| [castenedolo ](https://www.cbbo.it/castenedolo) | 35 | 4 | — | residual, sanitary | — | paper | 2028-01-07 |
| [flero ](https://www.cbbo.it/flero) | 55 | 1 | — | — | residual | — | 2028-01-07 |
| [ghedi ](https://www.cbbo.it/ghedi) | 11 | 3 | — | glass_cans, sanitary | — | paper | 2028-01-07 |
| [isorella ](https://www.cbbo.it/isorella) | 107 | 5 | — | — | — | plastic | 2028-01-07 |
| [mazzano north](https://www.cbbo.it/mazzano) | 13 | 3 | — | paper, sanitary | — | glass_cans, residual, sanitary | 2028-01-07 |
| [mazzano south](https://www.cbbo.it/mazzano) | 13 | 3 | — | paper, sanitary | — | glass_cans, sanitary | 2028-01-07 |
| [montichiari ](https://www.cbbo.it/montichiari) | 82 | 3 | — | paper | — | glass_cans | 2028-01-07 |
| [montirone ](https://www.cbbo.it/montirone) | 262 | 8 | — | — | — | plastic | 2028-01-06 |
| [nuvolento ](https://www.cbbo.it/nuvolento) | 23 | 2 | — | organic, plastic | — | — | 2028-01-08 |
| [nuvolera ](https://www.cbbo.it/nuvolera) | 24 | 3 | — | organic, plastic | — | — | 2028-01-08 |
| [poncarale ](https://www.cbbo.it/poncarale) | 157 | 4 | — | organic, paper | — | — | 2028-01-08 |
| [remedello ](https://www.cbbo.it/remedello) | 19 | 3 | — | plastic | — | residual, sanitary | 2028-01-06 |
| [san-zeno-naviglio ](https://www.cbbo.it/sanzeno-naviglio) | 105 | 0 | — | — | — | — | 2028-01-06 |
| [visano ](https://www.cbbo.it/visano) | 1 | 0 | — | organic | — | plastic | 2027-02-27 |

The previous parser returned zero events on all 18 downloaded HTML pages; the old coordinator therefore used cache or the inferred weekly fallback. The new parser and snapshot were compared directly for every published date from 2026 onward, with exact agreement for every municipality and both Mazzano zones.

The snapshot is exact for the retrieved date arrays, not a guarantee of future changes. Visano only publishes dates through February 2027 in the retrieved page. The live parser remains authoritative. No dates are extrapolated past the available schedule. The official page contains an invalid year (0202) in Capriano del Colle; it is ignored.
