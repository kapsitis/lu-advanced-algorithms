---
layout: default
title: "Sufiksu koki un sufiksu masīvi"
lang: lv
permalink: /lectures/strings_suffix_structures/lv/
---
# 14. Sufiksu koki un sufiksu masīvi

Šajā nodaļā aplūkojam datu struktūras, kas ļauj vienā un tajā pašā tekstā ātri meklēt daudzus dažādus paraugus:

1. Traji (burtu koki) un saspiestie traji.
2. Sufiksu traji un sufiksu koki; to lietojumi.
3. Vispārinātie sufiksu koki un dokumentu izgūšana.
4. Sufiksu masīvi un LCP masīvs: meklēšana, veidošana, sufiksu koks no tiem; LCA un RMQ vaicājumi konstantā laikā.
5. FM indekss: meklēšana Berouza-Vīlera transformācijā.
6. LZ77 saspiešana ar sufiksu masīvu.

Visā nodaļā pozīcijas tekstā numurējam no $0$, un $T[i:]$ ir teksta $T$ sufikss, kas sākas pozīcijā $i$ (kā Python valodā). Teksta garums ir $n = \lvert T\rvert$.

## Vienreizēja un atkārtota meklēšana

**Stringu meklēšanas problēma:** Dotas divas virknes (teksts $T$ un paraugs $P$) kādā alfabētā $\Sigma$. Jāatrod dažas vai visas nobīdes, kurās $P$ sakrīt ar $T$ (vai jāsaskaita tās). Vēlamies atrast arī savstarpēji pārklājošos parauga parādījumus. (Varianti -- meklēt regulāras izteiksmes vai citus paraugus, aptuvenu sakritību.)

**Algoritmi vienreizējai meklēšanai:**

* Knuta-Morisa-Prata algoritms
* Bojera-Mūra algoritms
* Rabina-Karpa algoritms

Tie veic *parauga* priekšapstrādi -- izrēķina prefiksu funkciju, labā sufiksa un sliktā simbola tabulas vai parauga hešvērtību (sk. [13. Stringu meklēšana]({{ '/lectures/strings_search/' | relative_url }})). KMP algoritms vienmēr strādā laikā $O(\lvert T\rvert + \lvert P\rvert)$; Rabina-Karpa algoritms -- vidējā gadījumā, bet Bojera-Mūra algoritms praksē bieži nolasa tikai daļu teksta, lai gan tā vienkāršākā varianta sliktākais gadījums ir $O(\lvert T\rvert \cdot \lvert P\rvert)$.

**Atkārtotā meklēšana (datu struktūru uzdevums):** Uzdevums ir identisks, bet apgriezts: teksta dokuments $T$ nemainās, un tajā jāmeklē visādi paraugi $P$. Tāpēc veic *teksta* $T$ priekšapstrādi, un pēc tam atbild uz vaicājumiem ar dažādiem paraugiem $P$.

* Vienai meklēšanai gribam tērēt $O(\lvert P\rvert + k)$ laiku, kur $k$ ir atrasto parādījumu skaits (paraugu jāizlasa vienreiz, un katrs parādījums jāizvada), nevis $O(\lvert T\rvert )$ laiku (katrreiz no jauna skriet cauri tekstam).
* Gribam $O(\lvert T\rvert )$ vietu, lai nav jāglabā daudz lielāka datu struktūra nekā pats teksts.

## Traji

* Trajs (*trie*) ir koks, kas glabā nevis pilnas atslēgas (kā binārās meklēšanas koks), bet dala atslēgu sīkāk, izmantojot tās struktūru. Tas ir sakņots koks, kura šķautnes marķētas ar alfabēta $\Sigma$ burtiem.
* Stringu gadījumā trajs analizē meklējamo stringu pa atsevišķiem burtiem: katrs mezgls atbilst virknei, ko nolasa ceļā no saknes līdz šim mezglam.
* Sufiksu traji ļauj atbildēt uz vairākiem interesantiem vaicājumiem.
* Lai traji neaizņemtu pārāk daudz vietas, tos saspiež, iegūstot *sufiksu kokus*.

### Priekšteča problēma

**Uzdevums:** Priekšteča problēma ([Predecessor problem](https://en.wikipedia.org/wiki/Predecessor_problem)): Doti teksta gabali $T_1<T_2 <\ldots <T_k$ (alfabētiski sakārtoti) un arī meklējamais paraugs $P$. Atrast priekšteci un pēcteci:

* $\text{predecessor}(P)$ - lielāko indeksu $i$, kuram $T_i \leq P$.
* $\text{successor}(P)$ - mazāko indeksu $j$, kuram $T_j \geq P$.

Priekšteča meklēšanas uzdevums ir praktiski noderīgs: ievadām kādu virknes prefiksu un vēlamies redzēt grāmatas nosaukumu, kas alfabētiskā katalogā ir tūlīt pirms vai aiz tā.

Vai to atrisina binārie meklēšanas koki? Virknes var sakārtot vai uzbūvēt bināro meklēšanas koku, bet tas ir neefektīvi, jo divu virkņu salīdzināšana var aizņemt ilgu laiku.

Tāpēc virknes $T_i$ attēlo kā ceļus trajā no saknes līdz lapai. Katras virknes beigās pievieno jaunu simbolu (dolāru $\mathtt{\\$}$), kas nepieder alfabētam un ir mazāks par visiem burtiem. Tad neviena virkne nebeidzas iekšējā mezglā (pat ja tā ir citas virknes prefikss), un virknes atbilst traja lapām.

**Piemērs:** Trajs virknēm $\lbrace \mathtt{ANA}, \mathtt{ANN}, \mathtt{ANNA}, \mathtt{ANNE} \rbrace$ ir veidots 4 burtu alfabētā $\mathtt{\\$} < \mathtt{A} < \mathtt{E} < \mathtt{N}$ (attēlā $\mathtt{\\$}$-lapas ir melnas; katra mezgla bērni ir sakārtoti alfabētiski no kreisās uz labo). Meklējam paraugu $P = \mathtt{ANNC}$: nolasām $\mathtt{ANN}$, bet mezglam $\mathtt{ANN}$ nav bērna $\mathtt{C}$ -- paraugs "nokrīt" no traja (zilais aplis). No šī mezgla bērniem $\mathtt{\\$}$ un $\mathtt{A}$ ir mazāki par $\mathtt{C}$, bet $\mathtt{E}$ -- lielāks. Priekštecis ir maksimālā lapa tuvākajā mazākajā apakškokā ($\mathtt{ANNA}$), pēctecis -- minimālā lapa tuvākajā lielākajā apakškokā ($\mathtt{ANNE}$); abi atzīmēti ar zaļiem apļiem.

<img
  alt="Trajs virknēm ANA, ANN, ANNA, ANNE un parauga ANNC meklēšana"
  src="{{ '/lectures/strings_suffix_structures/figs/trie-anna.svg' | relative_url }}"
  style="width: 100%; max-width: 180px; border:none; background-color:#FFFFFF;"
/>

Ja katrā mezglā glabā tā apakškoka minimālo un maksimālo lapu, priekšteci un pēcteci var atrast ar $O(\lvert P\rvert)$ soļiem (ja bērnus glabā masīvā).

### Kā attēlot traja mezglus

Ja alfabēts $\Sigma$ ir liels, svarīgi, kā glabāt viena traja mezgla bērnus. Tipiskie risinājumi ir masīvs, koks un heštabula. Šeit $\lvert T\rvert = \lvert T_1\rvert +\ldots +\lvert T_k\rvert$ (visu tekstu kopgarums):

| Mezgla attēlojums | Vaicājuma laiks | Vieta |
| --- | --- | --- |
| Masīvs (garumā $\lvert\Sigma\rvert$) | $O(\lvert P\rvert)$ | $O(\lvert T\rvert \cdot \lvert\Sigma\rvert)$ |
| Binārās meklēšanas koks | $O(\lvert P\rvert \log \lvert\Sigma\rvert)$ | $O(\lvert T\rvert)$ |
| Heštabula | $O(\lvert P\rvert)$ | $O(\lvert T\rvert)$ |
| Van Emde Boasa koks (vEB koks) | $O(\lvert P\rvert \cdot \log \log \lvert\Sigma\rvert)$ | $O(\lvert T\rvert)$ |
| "Treji" (*trays*) | $O(\lvert P\rvert + \log \lvert\Sigma\rvert)$ | $O(\lvert T\rvert)$ |

Heštabula ir labākā no abām pasaulēm (vaicājums $O(\lvert P\rvert )$ un vieta $O(\lvert T\rvert )$), tomēr tā neatrisina priekšteča sameklēšanas problēmu, jo sajauc burtu kārtību.

M.Farahs-Koltons (*Martin Farach-Colton*) izmantoja LCA (zemāko kopīgo priekšteci, sk. tālāk) un svara līdzsvarotu bināro meklēšanas koku (katra mezgla svars ir visu tā pēcnācēju lapu skaits). Tas sasniedz $O(\lvert P\rvert  + \log_2 k)$ laiku, kur $k$ ir tekstu skaits.

### Saspiestais trajs

Saspiestajā trajā katru ceļu bez sazarošanās aizstāj ar vienu šķautni, uz kuras uzrakstīta virkne (attēlā -- tas pats trajs, kas iepriekšējā piemērā). Visi mezgli, izņemot sakni un lapas, sazarojas, tāpēc $k$ virknēm ir $k$ lapas un ne vairāk kā $k-1$ iekšējo mezglu jeb kopā $O(k)$ mezglu.

<img
  alt="Saspiestais trajs virknēm ANA, ANN, ANNA, ANNE"
  src="{{ '/lectures/strings_suffix_structures/figs/trie-anna-compressed.svg' | relative_url }}"
  style="width: 100%; max-width: 210px; border:none; background-color:#FFFFFF;"
/>

Meklēšana notiek tāpat kā nesaspiestā trajā, tikai paraugu salīdzina ar šķautnes virkni pa burtam -- paraugs var "nokrist no koka" arī šķautnes vidū. Šķautņu virknes atsevišķi nav jāglabā: pietiek ar norādi uz vietu tekstā, kur tās atrodas (sk. sufiksu kokus).

## Sufiksu traji

**Definīcija:** Teksta $T$ *sufiksu trajs* ir trajs, kurā ievietoti visi $T$ sufiksi $T[i:]$. Teksta beigās pievieno īpašu simbolu -- dolāru $\mathtt{\\$}$, kas nepieder alfabētam un ir mazāks par visiem burtiem. Tad katrs sufikss beidzas ar $\mathtt{\\$}$, un katram sufiksam atbilst sava lapa.

Attēlā ir sufiksu trajs tekstam $\mathtt{abaaba\\$}$: melnās lapas ir sufiksu beigas, zem katras lapas -- sufiksa sākuma pozīcija $i$.

<img
  alt="Sufiksu trajs tekstam abaaba$"
  src="{{ '/lectures/strings_suffix_structures/figs/abaaba-suffix-trie.svg' | relative_url }}"
  style="width: 100%; max-width: 270px; border:none; background-color:#FFFFFF;"
/>

**Kāpēc vajag dolāru:** Ja dolāru nelietotu, vairs neeksistētu 1:1 atbilstība starp koka lapām un sufiksiem, un daži lietojumi kļūtu neiespējami (nevarētu atšķirt, vai virkne ir sufikss vai arī iekšējs apakšstrings). Attēlā ir sufiksu trajs tekstam $\mathtt{abaaba}$ bez dolāra; ar apļiem atzīmēti mezgli, kuros beidzas sufiksi. Sufiksi $\mathtt{a}$, $\mathtt{ba}$ un $\mathtt{aba}$ ir garāku sufiksu prefiksi, tāpēc tie beidzas iekšējos mezglos. Tālāk $\mathtt{\\$}$ lietosim visur.

<img
  alt="Sufiksu trajs tekstam abaaba bez dolāra"
  src="{{ '/lectures/strings_suffix_structures/figs/abaaba-suffix-trie-no-dollars.svg' | relative_url }}"
  style="width: 100%; max-width: 130px; border:none; background-color:#FFFFFF;"
/>

### Sufiksa links

* Katra lapa atbilst vienam sufiksam.
* Katrs mezgls atbilst kādam teksta $T$ apakšstringam (t.i. kāda sufiksa prefiksam).
* Ja mezgls atbilst virknei $c\alpha$ (kur $c$ ir burts, $\alpha$ -- virkne), tad tā *sufiksa links* (*suffix link*) norāda uz mezglu, kas atbilst virknei $\alpha$ (nodzēsts pirmais burts). Tāds mezgls vienmēr eksistē: ja $c\alpha$ ir $T$ apakšstrings, tad arī $\alpha$ ir $T$ apakšstrings. Saknei (tukšajai virknei) sufiksa linka nav.

**Piemērs:** Vārda $\mathtt{abaaba}$ sufiksu trajā mezgla $\mathtt{aab}$ sufiksa links rāda uz $\mathtt{ab}$, tā links -- uz $\mathtt{b}$, bet tā links -- uz sakni (attēlā -- sarkanās bultiņas). Ejot pa sufiksu linkiem, apstaigājam visus virknes sufiksus no garākā līdz tukšajam.

<img
  alt="Sufiksu linki aab, ab, b sufiksu trajā tekstam abaaba$"
  src="{{ '/lectures/strings_suffix_structures/figs/abaaba-suffix-trie-suffix-links.svg' | relative_url }}"
  style="width: 100%; max-width: 270px; border:none; background-color:#FFFFFF;"
/>

### Sufiksu traja veidošana pa burtam

Sufiksu traju var veidot, pievienojot teksta burtus pa vienam. Kad $\textsf{SufTrie}(s)$ pārveido par $\textsf{SufTrie}(sc)$, katram virknes $s$ sufiksam (ieskaitot tukšo) jāpievieno bērns $c$, ja tāda vēl nav. Visu $s$ sufiksu mezgli atrodas uz viena ceļa pa sufiksu linkiem -- no garākā sufiksa (pašas virknes $s$) līdz saknei. Šo ceļu sauc par *robežceļu* (*boundary path*).

Attēlā pa kreisi ir $\textsf{SufTrie}(\mathtt{abba})$ ar robežceļu (sarkanās bultiņas), pa labi -- $\textsf{SufTrie}(\mathtt{abbac})$. Zilie mezgli ir jaunie: burtu $\mathtt{c}$ tekstā vēl nebija, tāpēc bērns $\mathtt{c}$ jāpievieno visiem robežceļa mezgliem, ieskaitot sakni.

<img
  alt="Sufiksu traji SufTrie(abba) un SufTrie(abbac)"
  src="{{ '/lectures/strings_suffix_structures/figs/building-tries.svg' | relative_url }}"
  style="width: 100%; max-width: 340px; border:none; background-color:#FFFFFF;"
/>

**Agrāka apstāšanās:** Pa robežceļu var iet tikai līdz pirmajam mezglam (*current*), kuram jau ir bērns $c$. Visiem īsākajiem sufiksiem bērns $c$ arī jau ir: ja $x\alpha c$ ir apakšstrings, tad arī $\alpha c$ ir apakšstrings. Attēlā $\textsf{SufTrie}(\mathtt{abba})$ pārveido par $\textsf{SufTrie}(\mathtt{abbab})$: jauni bērni $\mathtt{b}$ rodas mezgliem $\mathtt{abba}$, $\mathtt{bba}$ un $\mathtt{ba}$, bet mezglam $\mathtt{a}$ (oranžs) bērns $\mathtt{b}$ jau ir, un gājiens apstājas.

<img
  alt="Robežceļa gājiens apstājas mezglā a: SufTrie(abba) un SufTrie(abbab)"
  src="{{ '/lectures/strings_suffix_structures/figs/boundary-path.svg' | relative_url }}"
  style="width: 100%; max-width: 270px; border:none; background-color:#FFFFFF;"
/>

Jaunie mezgli arī jāsavieno ar sufiksu linkiem. Pseidokodā $\textit{link}(v)$ ir mezgla $v$ sufiksa links ($\textit{link}(\text{sakne}) = \bot$), bet $\textit{longest}$ ir mezgls, kas atbilst visam līdz šim apstrādātajam tekstam $s$:

$\textsf{SufTrieAppend}(c)$ $\quad$ *// pārveido $\textsf{SufTrie}(s)$ par $\textsf{SufTrie}(sc)$*
1. $v = \textit{longest}$; $\;\textit{prev} = \bot$
2. **while** $v \neq \bot$ **and** mezglam $v$ nav bērna $c$:
3. $\quad w$ = jauns mezgla $v$ bērns ar burtu $c$
4. $\quad$ **if** $\textit{prev} \neq \bot$: $\;\textit{link}(\textit{prev}) = w$
5. $\quad$ **if** $v = \textit{longest}$: $\;\textit{newLongest} = w$
6. $\quad \textit{prev} = w$; $\;v = \textit{link}(v)$
7. **if** $v = \bot$: $\;\textit{link}(\textit{prev}) = \text{sakne}$; $\;$ **else** $\textit{link}(\textit{prev}) = \textit{child}(v, c)$ $\quad$ *// mezgla $v$ bērns ar burtu $c$*
8. $\textit{longest} = \textit{newLongest}$

Viena soļa laiks ir proporcionāls jauno mezglu skaitam, tāpēc viss trajs tiek uzbūvēts laikā, kas proporcionāls tā izmēram. Bet sufiksu traja izmērs var būt $O(n^2)$ (sk. tālāk).

**Viens pilns piemērs:** Sufiksu traja veidošana tekstam $\mathtt{abaaba\\$}$, pievienojot burtus pa vienam. Katrā solī zilie mezgli ir jaunie, oranžs ir mezgls *current*, kurā gājiens apstājās (ja tas apstājās pirms saknes), bet sarkanās bultiņas ir jaunā traja robežceļš. Pēdējā solī burts $\mathtt{\\$}$ ir jauns, tāpēc tas tiek pievienots visiem sufiksiem, un katrs sufikss beidzas lapā.

<img
  alt="Sufiksu traja veidošana tekstam abaaba$ pa burtam"
  src="{{ '/lectures/strings_suffix_structures/figs/building-tries-dollar-at-end.svg' | relative_url }}"
  style="width: 100%; max-width: 560px; border:none; background-color:#FFFFFF;"
/>

## Sufiksu traju lietojumi

**Apakšstringa pārbaude:** Pārbaudīt, vai strings $Q$ ir teksta $T$ apakšstrings. Sāk traja saknē, seko parauga $Q$ burtiem. Ja to visu var trajā nolasīt, "neizkrītot" no tā, tad $Q$ ir $T$ apakšstrings. Pēc sufiksu traja izveides vaicājuma ilgums ir $O(\lvert Q\rvert )$, pat ja teksts ir ļoti garš.

**Piemērs:** Vai $\mathtt{baa}$ ir $\mathtt{abaaba}$ apakšstrings? Ceļu $\mathtt{b}, \mathtt{a}, \mathtt{a}$ var nolasīt (attēlā zilā krāsā), tātad ir.

<img
  alt="Apakšstringa baa meklēšana sufiksu trajā"
  src="{{ '/lectures/strings_suffix_structures/figs/abaaba-suffix-search-baa.svg' | relative_url }}"
  style="width: 100%; max-width: 270px; border:none; background-color:#FFFFFF;"
/>

**Sufiksa pārbaude:** Pārbaudīt, vai strings $Q$ ir teksta $T$ sufikss. Tā ir tad un tikai tad, ja trajā var nolasīt $Q\mathtt{\\$}$, t.i. no mezgla $Q$ iziet $\mathtt{\\$}$ šķautne uz lapu.

**Piemērs:** Vai $\mathtt{ba}$ un $\mathtt{baa}$ ir $\mathtt{abaaba}$ sufiksi? Virkni $\mathtt{ba\\$}$ var nolasīt (attēlā), tāpēc $\mathtt{ba}$ ir sufikss. Bet no mezgla $\mathtt{baa}$ iziet tikai šķautne $\mathtt{b}$ (sk. iepriekšējo attēlu), tāpēc $\mathtt{baa}$ nav sufikss.

<img
  alt="Sufiksa pārbaude: ceļš ba$ sufiksu trajā"
  src="{{ '/lectures/strings_suffix_structures/figs/abaaba-suffix-trie-suffix.svg' | relative_url }}"
  style="width: 100%; max-width: 270px; border:none; background-color:#FFFFFF;"
/>

**Parādījumu skaitīšana:** Saskaitīt, cik reizes paraugs $Q$ ietilpst tekstā $T$. Seko parauga $Q$ ceļam no saknes. Ja "nokrīt" no traja, atbilde ir $0$; citādi parādījumu skaits ir lapu skaits zem sasniegtā mezgla, un lapu numuri ir parādījumu pozīcijas.

**Piemērs:** Cik reizes tekstā $\mathtt{abaaba}$ ietilpst $\mathtt{aba}$? Zem mezgla $\mathtt{aba}$ ir $2$ lapas (zaļie apļi) -- parādījumi pozīcijās $0$ un $3$.

<img
  alt="Parauga aba parādījumu skaitīšana sufiksu trajā"
  src="{{ '/lectures/strings_suffix_structures/figs/abaaba-suffix-trie-count.svg' | relative_url }}"
  style="width: 100%; max-width: 270px; border:none; background-color:#FFFFFF;"
/>

**Garākais atkārtojums:** Atrast garāko apakšstringu, kurš tekstā $T$ parādās vismaz divreiz. Jāatrod dziļākais mezgls, zem kura ir vismaz $2$ lapas. Tekstā $\mathtt{abaaba}$ tas ir $\mathtt{aba}$ (sk. iepriekšējo attēlu).

**Mazākais sufikss:** Atrast leksikogrāfiski (alfabētiski) mazāko netukšo sufiksu. No saknes iet pa mazāko burtu šķautni, kas nav $\mathtt{\\$}$, un tālāk katrā mezglā -- pa mazāko šķautni (ja ir $\mathtt{\\$}$ šķautne, tad pa to). Tekstā $\mathtt{abaaba}$ tas ir sufikss $\mathtt{a}$. (Ja arī pirmajā solī ietu pa $\mathtt{\\$}$, iegūtu tukšo sufiksu.)

## Sufiksu koki

**Sliktākais traja gadījums:**

* Virknei $S = \mathtt{a}^n\mathtt{b}^n$ dažādie apakšstringi ir visas virknes $\mathtt{a}^i\mathtt{b}^j$, kur $0 \leq i, j \leq n$; to skaits (ieskaitot tukšo virkni) ir $(n+1)^2$, un sufiksu trajā ir vismaz tikpat mezglu.
* Vispār virknei garumā $n$ ir ne vairāk kā $n(n+1)/2 + 1$ dažādu apakšstringu jeb $O(n^2)$, un tik daudz var arī būt.
* Praksē sastopamiem tekstiem traja izmērs arī aug kvadrātiski (parasti drusku lēnāk nekā sliktākajā gadījumā), un aizņemtā atmiņa ir milzīga.

<img
  alt="Sufiksu trajs tekstam aaabbb$"
  src="{{ '/lectures/strings_suffix_structures/figs/aaabbb-suffix-trie.svg' | relative_url }}"
  style="width: 100%; max-width: 270px; border:none; background-color:#FFFFFF;"
/>

**Sufiksu koki:** Tie ir saspiesti sufiksu traji.

* Saspiež ceļus, kuros nav izvēles (kā saspiestajā trajā).
* Tekstam garumā $n$ (ieskaitot $\mathtt{\\$}$) ir $n$ lapas, un katrā iekšējā mezglā, izņemot, iespējams, sakni, notiek zarošanās.
* Tāpēc iekšējo mezglu ir mazāk nekā lapu, un kopējais mezglu skaits ir mazāks par $2n$.
* Šķautņu virknes neizraksta, bet glabā kā indeksu pāri tekstā $T$, tāpēc aizņemtā vieta ir $O(n)$.
* Ukonena (*Esko Ukkonen*, 1995) algoritms uzbūvē sufiksu koku $O(n)$ laikā (fiksētam alfabētam). Tas ir iepriekš aprakstītā sufiksu traja veidošanas algoritma saspiestais variants: tas arī pievieno burtus pa vienam, iet pa robežceļu ar sufiksu linkiem un apstājas mezglā *current*, bet neveido mezglus saspiestajās šķautnēs. Cits ceļš ir uzbūvēt sufiksu masīvu un LCP masīvu un no tiem iegūt sufiksu koku (sk. tālāk).

Iekšējo mezglu sufiksu linki sufiksu kokā arī ir definēti: ja $c\alpha$ ir iekšējs mezgls (no tā iziet vismaz divas šķautnes, piemēram, $c\alpha x$ un $c\alpha y$), tad arī $\alpha$ ir iekšējs mezgls.

<img
  alt="Sufiksu koks tekstam abaaba$ ar sufiksu linkiem"
  src="{{ '/lectures/strings_suffix_structures/figs/suffix-tree.svg' | relative_url }}"
  style="width: 100%; max-width: 380px; border:none; background-color:#FFFFFF;"
/>

*Sufiksu koks tekstam $\mathtt{abaaba\\$}$ (tas pats trajs kā sadaļas sākumā, tikai saspiests). Kvadrātos ir sufiksu sākuma pozīcijas, sarkanās bultiņas ir iekšējo mezglu sufiksu linki.*

**Piemērs:** Tekstam $\mathtt{banana}$ dolāra zīmi pievienojam tikai vienreiz -- teksta beigās. Tad tā ir visu sufiksu beigās:

```text
banana$
0123456
```

Sufikss $T[6:] = \mathtt{\\$}$ ir atsevišķa lapa; tukšais sufikss atbilst saknei, un to atsevišķi neglabā.

<img
  alt="Sufiksu koks tekstam banana$ ar sufiksu linkiem"
  src="{{ '/lectures/strings_suffix_structures/figs/suffix-tree-banana.svg' | relative_url }}"
  style="width: 100%; max-width: 380px; border:none; background-color:#FFFFFF;"
/>

Šajā kokā var meklēt $\mathtt{nan}$, $\mathtt{an}$ vai pat $\mathtt{ana}$ (divi pārklājoši parādījumi pozīcijās $1$ un $3$). Paraugu $P$ atrod $O(\lvert P\rvert)$ laikā (fiksētam alfabētam), neatkarīgi no teksta garuma.

### Sufiksu koku lietojumi

**Definīcijas:** Mezgla *burtu dziļums* (*letter depth*) ir garums virknei, ko nolasa ceļā no saknes līdz šim mezglam. *Zemākais kopīgais priekštecis* (*lowest common ancestor*, LCA) diviem koka mezgliem ir dziļākais mezgls, kas ir abu priekštecis -- vieta, kur abu ceļi no saknes atzarojas. Pēc koka priekšapstrādes $O(n)$ laikā LCA var atrast $O(1)$ laikā (sk. "LCA un RMQ konstantā laikā" sadaļā "Sufiksu masīvi").

* **Meklēšana un skaitīšana.** Parauga $P$ meklēšana beidzas mezglā (vai šķautnes vidū); apakškoka lapas ir visi $P$ parādījumi tekstā $T$. Ja katrā mezglā glabā lapu skaitu, parādījumu skaitu uzzina $O(\lvert P\rvert)$ laikā. Ja lapas no kreisās uz labo savieno saistītā sarakstā un katrā mezglā glabā norādi uz apakškoka pirmo lapu, pirmos $k$ parādījumus var izvadīt $O(\lvert P\rvert + k)$ laikā. Lieliem alfabētiem ar "trejiem" (*trays*) meklēšana prasa $O(\lvert P\rvert  + \log_2 \lvert \Sigma\rvert )$ laiku.
* **Garākais atkārtotais apakšstrings.** Ja $T$ ir ļoti garš dokuments (piemēram, Merriam-Webster vārdnīca), atrast garāko apakšstringu, kas tajā parādās vismaz divas reizes: jāatrod iekšējais mezgls ar lielāko burtu dziļumu.
* **Divu sufiksu garākais kopīgais prefikss.** Doti divi sufiksi (pozīcijas $i$ un $j$ tekstā) -- noskaidrot, cik garā prefiksā tie sakrīt. To var noteikt konstantā laikā -- jāatrod abu lapu zemākais kopīgais priekštecis, un tā burtu dziļums ir garākais kopīgais prefikss:

  $$
  \mathrm{lcp}(T[i:], T[j:]) = \text{burtu dziļums}\left(\mathrm{LCA}(i, j)\right).
  $$

* **Visi apakšstringa $T[i:j]$ parādījumi.** Paraugu $T[i:j]$ nav jāmeklē no saknes: no lapas $i$ jākāpj uz augšu līdz augstākajam priekštecim, kura burtu dziļums ir vismaz $j-i$; tā apakškoka lapas ir visi parādījumi. Tas ir *svērtais līmeņa priekšteča vaicājums* (*weighted level ancestor*). Ar *lēkšanas rādītājiem* (*jump pointers*) -- norādēm uz priekštečiem $1, 2, 4, 8, \ldots$ līmeņus augstāk -- to atrod $O(\log n)$ laikā, bet ar sarežģītākām datu struktūrām (piemēram, *kāpņu dekompozīciju*, *ladder decomposition*) -- gandrīz konstantā laikā.

### Vispārinātie sufiksu koki

Vairākus dokumentus attēlo, savienojot tos vienā tekstā un aiz katra pievienojot savu dolāra zīmi:

$$
T = T_1\mathtt{\$}_1T_2\mathtt{\$}_2\cdots{}T_k\mathtt{\$}_k.
$$

Dažādus dolārus ($\mathtt{\\$}_1 < \mathtt{\\$}_2 < \ldots$, visi mazāki par burtiem) izmanto, lai katrs sufikss beigtos ar unikālu simbolu un no lapas varētu noteikt, kuram dokumentam tā pieder.

**Piemērs:** Vārdi $\mathtt{at}$, $\mathtt{tag}$, $\mathtt{gat}$. Izveido konkatenāciju $\mathtt{at\\$_1tag\\$_2gat\\$_3}$ un būvē tai sufiksu koku. Lapas ir iekrāsotas pēc dokumenta, kurā sākas sufikss; kvadrātos ir sufiksa sākuma pozīcija šajā dokumentā.

<img
  alt="Vispārinātais sufiksu koks vārdiem at, tag, gat"
  src="{{ '/lectures/strings_suffix_structures/figs/generalized-suffix-tree.svg' | relative_url }}"
  style="width: 100%; max-width: 820px; border:none; background-color:#FFFFFF;"
/>

Teksts aiz pirmā dolāra jau pieder nākamajam dokumentam un meklēšanā nav vajadzīgs. Tāpēc katrai lapai nomet tekstu aiz pirmā $\mathtt{\\$}_i$ simbola; koka struktūra no tā nemainās, jo iekšējo mezglu virknēs dolāru nav.

<img
  alt="Vispārinātais sufiksu koks vārdiem at, tag, gat bez teksta aiz pirmā dolāra"
  src="{{ '/lectures/strings_suffix_structures/figs/generalized-suffix-tree-truncated.svg' | relative_url }}"
  style="width: 100%; max-width: 520px; border:none; background-color:#FFFFFF;"
/>

**Garākais kopīgais apakšstrings:** Atrast garāko kopīgo apakšstringu tekstiem $S$ un $T$ (garumi $n_1$ un $n_2$).

* Uzbūvē vispārināto sufiksu koku tekstam $S\mathtt{\\$}_1T\mathtt{\\$}_2$ laikā $O(n_1 + n_2)$.
* Atrod mezglu ar lielāko burtu dziļumu, zem kura ir gan tādas lapas, kas beidzas ar $\mathtt{\\$}_1$, gan arī tādas, kas beidzas ar $\mathtt{\\$}_2$. Tā virkne ir garākais kopīgais apakšstrings.
* Tas ir efektīvāk nekā dinamiskā programmēšana, kas prasa $O(n_1 \cdot n_2)$ laiku (sk. 14.1. uzdevumu).

### Dokumentu izgūšana

Kā atrast visus dokumentus, kas satur doto paraugu? Vispārinātajā sufiksu kokā var atrast visus parauga parādījumus. Bet kas notiek, ja ir divi dokumenti, kas atbilst paraugam, un vienā dokumentā tas parādās miljardu reižu, bet otrajā -- tikai vienu reizi?

**Dokumentu izgūšanas problēma:** Uzskaitīt visus dokumentus, kas satur paraugu $P$, laikā $O(\lvert P\rvert  + k')$, kur $k' \leq k$ ir to dokumentu skaits, kas satur paraugu (nevis parādījumu skaits).

**Algoritms** (S.Mutukrišnans -- *S. Muthukrishnan*, 2002):

1. Uzbūvē vispārināto sufiksu koku un sanumurē tā lapas no kreisās uz labo: $r = 0, 1, \ldots, N-1$. Katrai lapai $r$ glabā tās dokumenta numuru $D[r]$ un $\textit{prev}[r]$ -- iepriekšējās tā paša dokumenta lapas numuru (vai $-1$, ja tādas nav). Tādējādi viena dokumenta lapas veido saistīto sarakstu.
2. Paraugu $P$ atrod kokā. Lapas zem sasniegtā mezgla ir intervālā $[s, e]$ (katrā mezglā glabā tā pirmās un pēdējās lapas numuru).
3. Katram dokumentam, kas parādās intervālā, tā *pirmā* lapa intervālā ir tieši tā lapa $r$, kurai $\textit{prev}[r] < s$. Tātad jāatrod visi $r \in [s, e]$, kuriem $\textit{prev}[r] < s$.
4. Ar intervāla minimuma vaicājumu (RMQ, *range minimum query*; pēc masīva priekšapstrādes tas prasa $O(1)$ laiku, sk. "LCA un RMQ konstantā laikā") atrod $m$ -- pozīciju ar mazāko $\textit{prev}[m]$ intervālā $[s, e]$. Ja $\textit{prev}[m] \geq s$, šajā intervālā vairs nav neviena jauna dokumenta. Citādi izvada dokumentu $D[m]$ un to pašu rekursīvi atkārto intervāliem $[s, m-1]$ un $[m+1, e]$.

Katrs RMQ vaicājums vai nu izvada jaunu dokumentu, vai pārtrauc vienu rekursijas zaru, tāpēc vaicājumu ir $O(k')$, un kopējais laiks ir $O(\lvert P\rvert + k')$.

**Piemērs:** Dokumenti $\mathtt{banana}$ un $\mathtt{guanabana}$, paraugs $P = \mathtt{ana}$. Lapas zem mezgla $\mathtt{ana}$ ir intervālā $[5, 8]$ ($s = 5$):

| $r$ | Sufikss (līdz pirmajam dolāram) | $D[r]$ | $\textit{prev}[r]$ |
| --- | --- | --- | --- |
| $5$ | $\mathtt{ana\\$_1}$ | $1$ | $2$ |
| $6$ | $\mathtt{ana\\$_2}$ | $2$ | $4$ |
| $7$ | $\mathtt{anabana\\$_2}$ | $2$ | $6$ |
| $8$ | $\mathtt{anana\\$_1}$ | $1$ | $5$ |

Minimums intervālā $[5, 8]$ ir $\textit{prev}[5] = 2 < 5$: izvada dokumentu $1$; kreisais intervāls $[5, 4]$ ir tukšs. Intervālā $[6, 8]$ minimums ir $\textit{prev}[6] = 4 < 5$: izvada dokumentu $2$. Intervālā $[7, 8]$ minimums ir $\textit{prev}[8] = 5 \geq 5$ -- beidz. Paraugam ir $4$ parādījumi, bet tikai $2$ dokumenti, un tie atrasti ar $3$ RMQ vaicājumiem.

## Sufiksu masīvi

Sufiksu koka lapas, izrakstītas no kreisās uz labo (katra mezgla bērnus apstaigājot alfabētiskā secībā), veido *sufiksu masīvu*.

**Definīcija:** *Sufiksu masīvs* (*suffix array*) $SA$ ir visu teksta $T$ sufiksu sākuma indeksu saraksts, sakārtots sufiksu alfabētiskā secībā. Pašus sufiksus nav jāizraksta (jo tas aizņemtu $O(n^2)$ vietu) -- pietiek uzrakstīt indeksus.

**Definīcija:** *LCP masīvs* satur garāko kopīgo prefiksu (*longest common prefix*) garumus diviem sufiksiem, kas sufiksu masīvā ir blakus:

$$
LCP[r] = \mathrm{lcp}\left(T[SA[r-1]:],\; T[SA[r]:]\right), \quad 1 \leq r < n.
$$

**Piemērs:** Tekstam $\mathtt{banana\\$}$ sufiksu masīvs ir $[6, 5, 3, 1, 0, 4, 2]$:

| $r$ | $SA[r]$ | Sufikss $T[SA[r]:]$ | $LCP[r]$ |
| --- | --- | --- | --- |
| $0$ | $6$ | $\mathtt{\\$}$ | -- |
| $1$ | $5$ | $\mathtt{a\\$}$ | $0$ |
| $2$ | $3$ | $\mathtt{ana\\$}$ | $1$ |
| $3$ | $1$ | $\mathtt{anana\\$}$ | $3$ |
| $4$ | $0$ | $\mathtt{banana\\$}$ | $0$ |
| $5$ | $4$ | $\mathtt{na\\$}$ | $0$ |
| $6$ | $2$ | $\mathtt{nana\\$}$ | $2$ |

Salīdziniet ar sufiksu koku tekstam $\mathtt{banana\\$}$: lapas no kreisās uz labo ir $6, 5, 3, 1, 0, 4, 2$, bet $LCP[r]$ ir blakus esošo lapu LCA burtu dziļums.

**Apgalvojums:** Ja sufiksi $T[SA[r_1]:]$ un $T[SA[r_2]:]$ ir sufiksu masīva rindās $r_1 < r_2$, tad

$$
\mathrm{lcp}\left(T[SA[r_1]:],\; T[SA[r_2]:]\right) = \min\left(LCP[r_1+1], LCP[r_1+2], \ldots, LCP[r_2]\right).
$$

Tātad, attālinoties no kādas rindas sufiksu masīvā, kopīgais prefikss ar tās sufiksu var tikai saīsināties.

### Meklēšana sufiksu masīvā

Visi sufiksi, kas sākas ar paraugu $P$ (garumā $m$), sufiksu masīvā aizņem vienu nepārtrauktu rindu intervālu $[sp, ep)$, jo sufiksi ir sakārtoti alfabētiski. Šī intervāla galus atrod ar divām binārajām meklēšanām; katrā solī paraugu salīdzina ar sufiksa pirmajiem $m$ burtiem $T[SA[\textit{mid}]:SA[\textit{mid}]+m]$.

$\textsf{SA-Search}(P)$
1. $lo = 0$; $\;hi = n$ $\quad$ *// $sp$ -- pirmā rinda, kuras sufikss (pirmie $m$ burti) ir $\geq P$*
2. **while** $lo < hi$:
3. $\quad \textit{mid} = \lfloor (lo + hi)/2 \rfloor$
4. $\quad$ **if** $T[SA[\textit{mid}]:SA[\textit{mid}]+m] < P$: $\;lo = \textit{mid} + 1$ $\;$ **else** $hi = \textit{mid}$
5. $sp = lo$; $\;hi = n$ $\quad$ *// $ep$ -- pirmā rinda, kuras sufikss (pirmie $m$ burti) ir $> P$*
6. **while** $lo < hi$:
7. $\quad \textit{mid} = \lfloor (lo + hi)/2 \rfloor$
8. $\quad$ **if** $T[SA[\textit{mid}]:SA[\textit{mid}]+m] \leq P$: $\;lo = \textit{mid} + 1$ $\;$ **else** $hi = \textit{mid}$
9. $ep = lo$; **return** $[sp, ep)$ $\quad$ *// parādījumu skaits ir $ep - sp$; ja $sp = ep$, paraugs neparādās*

**Piemērs:** Meklējam $P = \mathtt{ana}$ tekstā $\mathtt{banana\\$}$ ($SA = [6, 5, 3, 1, 0, 4, 2]$).

| Meklēšana | $[lo, hi)$ | $\textit{mid}$ | $T[SA[\textit{mid}]:]$ | Pirmie $3$ burti salīdzinājumā ar $\mathtt{ana}$ |
| --- | --- | --- | --- | --- |
| $sp$ | $[0, 7)$ | $3$ | $\mathtt{anana\\$}$ | $\mathtt{ana} \geq \mathtt{ana}$, tātad $hi = 3$ |
| $sp$ | $[0, 3)$ | $1$ | $\mathtt{a\\$}$ | $\mathtt{a\\$} < \mathtt{ana}$, tātad $lo = 2$ |
| $sp$ | $[2, 3)$ | $2$ | $\mathtt{ana\\$}$ | $\mathtt{ana} \geq \mathtt{ana}$, tātad $hi = 2$; $\;sp = 2$ |
| $ep$ | $[2, 7)$ | $4$ | $\mathtt{banana\\$}$ | $\mathtt{ban} > \mathtt{ana}$, tātad $hi = 4$ |
| $ep$ | $[2, 4)$ | $3$ | $\mathtt{anana\\$}$ | $\mathtt{ana} \leq \mathtt{ana}$, tātad $lo = 4$; $\;ep = 4$ |

Intervāls ir $[2, 4)$: paraugs parādās pozīcijās $SA[2] = 3$ un $SA[3] = 1$ (to pašu intervālu sadaļā "FM indekss" atrod meklēšana atpakaļgaitā).

**Laiks:** $O(\log n)$ soļi, katrā -- ne vairāk kā $m$ burtu salīdzināšanas, kopā $O(m \log n)$. Paātrinājums: glabā $l$ un $r$ -- cik garā prefiksā $P$ sakrīt ar intervāla $[lo, hi)$ galējiem sufiksiem. Visiem sufiksiem starp tiem ar $P$ sakrīt vismaz $\min(l, r)$ burti (tie ir sakārtoti), tāpēc salīdzināšanu var sākt no burta $\min(l, r)$. Praksē tad meklēšana prasa $O(m + \log n)$, bet sliktākajā gadījumā joprojām $O(m \log n)$. U.Manbers un Dž.Maierss (*Udi Manber, Gene Myers*, 1990) iepriekš aprēķina vēl $2n$ LCP vērtības (starp sufiksiem, kas binārajā meklēšanā var būt $lo$, $\textit{mid}$ un $hi$) un garantē $O(m + \log n)$. Salīdzinājumam: sufiksu koks dod $O(m)$, bet aizņem vairākas reizes vairāk atmiņas.

### Sufiksu masīva un LCP masīva veidošana

**Naivi:** Sakārtot sufiksus ar parastu šķirošanu (kā 14.2. uzdevuma Python kodā). Divu sufiksu salīdzināšana var prasīt $O(n)$ burtu salīdzināšanu (piemēram, tekstā $\mathtt{aaa\ldots{}a\\$}$), tāpēc sliktākajā gadījumā laiks ir $O(n^2 \log n)$.

**Prefiksu dubultošana** (*prefix doubling*; U.Manbers, Dž.Maierss, 1990): Ar $\textit{rank}_k[i]$ apzīmējam virknes $T[i:i+k]$ vietu (rangu) starp visām dažādajām $k$ burtu virknēm tekstā; virknes, kas sniedzas pāri teksta beigām, ir īsākas, un dolārs nodrošina, ka arī tās ir korekti sakārtotas. Galvenā ideja: $T[i:i+2k]$ ir divu $k$ burtu virkņu salikums $T[i:i+k]$ un $T[i+k:i+2k]$, tāpēc

$$
T[i:i+2k] < T[j:j+2k] \iff \left(\textit{rank}_k[i], \textit{rank}_k[i+k]\right) < \left(\textit{rank}_k[j], \textit{rank}_k[j+k]\right)
$$

(pāri salīdzina leksikogrāfiski; ja $i + k \geq n$, otrais elements ir $-1$).

1. $\textit{rank}_1[i]$ ir burta $T[i]$ vieta alfabētā.
2. Kamēr kāds rangs atkārtojas: sakārto pārus $(\textit{rank}_k[i], \textit{rank}_k[i+k])$ un sanumurē dažādos pārus ar $0, 1, 2, \ldots$ -- tie ir $\textit{rank}_{2k}[i]$; $k = 2k$.
3. Kad visi rangi ir dažādi, $SA[\textit{rank}[i]] = i$.

**Piemērs:** $T = \mathtt{banana\\$}$, rangi burtiem: $\mathtt{\\$} = 0$, $\mathtt{a} = 1$, $\mathtt{b} = 2$, $\mathtt{n} = 3$.

| $i$ | $0$ | $1$ | $2$ | $3$ | $4$ | $5$ | $6$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| $T[i]$ | $\mathtt{b}$ | $\mathtt{a}$ | $\mathtt{n}$ | $\mathtt{a}$ | $\mathtt{n}$ | $\mathtt{a}$ | $\mathtt{\\$}$ |
| $\textit{rank}_1[i]$ | $2$ | $1$ | $3$ | $1$ | $3$ | $1$ | $0$ |
| pāris $(\textit{rank}_1[i], \textit{rank}_1[i+1])$ | $(2,1)$ | $(1,3)$ | $(3,1)$ | $(1,3)$ | $(3,1)$ | $(1,0)$ | $(0,-1)$ |
| $\textit{rank}_2[i]$ | $3$ | $2$ | $4$ | $2$ | $4$ | $1$ | $0$ |
| pāris $(\textit{rank}_2[i], \textit{rank}_2[i+2])$ | $(3,4)$ | $(2,2)$ | $(4,4)$ | $(2,1)$ | $(4,0)$ | $(1,-1)$ | $(0,-1)$ |
| $\textit{rank}_4[i]$ | $4$ | $3$ | $6$ | $2$ | $5$ | $1$ | $0$ |

Rangi $\textit{rank}_2$ vēl atkārtojas ($\mathtt{an}$ pozīcijās $1$ un $3$, $\mathtt{na}$ pozīcijās $2$ un $4$), bet $\textit{rank}_4$ visi ir dažādi. Tātad $SA = [6, 5, 3, 1, 0, 4, 2]$ (rangam $0$ atbilst $i = 6$, rangam $1$ -- $i = 5$ utt.).

Pēc $\lceil \log_2 n\rceil$ dubultošanām visi rangi ir dažādi. Ja pārus šķiro ar *radix sort* (divas skaitīšanas šķirošanas pēc kārtas -- vispirms pēc otrā, tad pēc pirmā elementa; rangi ir mazi skaitļi), katrs solis prasa $O(n)$, un kopā $O(n \log n)$; ar parastu šķirošanu -- $O(n \log^2 n)$. Ir arī $O(n)$ algoritmi: DC3 (J.Kerkeinens, P.Sanderss -- *Juha Kärkkäinen, Peter Sanders*, 2003) un SA-IS (Ž.Nongs, Š.Džangs, V.Čans -- *Ge Nong, Sen Zhang, Wai Hong Chan*, 2009); SA-IS ir arī ātrs praksē.

**LCP masīvs lineārā laikā** (T.Kasai u.c., 2001): Ja LCP vērtības rēķina katru atsevišķi, salīdzinot blakus esošos sufiksus no sākuma, kopā var vajadzēt $O(n^2)$ burtu salīdzināšanu. Kasai algoritms apstrādā sufiksus *teksta* secībā $T[0:], T[1:], \ldots$ un izmanto šādu faktu:

**Apgalvojums:** Ja sufiksam $T[i:]$ un tā priekštecim sufiksu masīvā ir kopīgs prefikss garumā $h > 0$, tad sufiksam $T[i+1:]$ un tā priekštecim sufiksu masīvā ir kopīgs prefikss garumā vismaz $h - 1$.

**Pierādījums:** Lai $T[j:]$ ir sufiksa $T[i:]$ priekštecis. Tie sākas ar vienu un to pašu burtu, tāpēc, nometot to, $T[j+1:] < T[i+1:]$ un tiem ir kopīgs prefikss garumā $h - 1$. Sufiksa $T[i+1:]$ priekštecis sufiksu masīvā ir vai nu $T[j+1:]$, vai kāds sufikss starp tiem, un pēc apgalvojuma par minimumu intervālā tam ar $T[i+1:]$ ir kopīgi vismaz $h - 1$ burti. $\square$

$\textsf{Kasai}(T, SA)$
1. **for** $r = 0$ **to** $n-1$: $\;\textit{rank}[SA[r]] = r$ $\quad$ *// inversais sufiksu masīvs*
2. $h = 0$
3. **for** $i = 0$ **to** $n-1$: $\quad$ *// sufiksi teksta secībā*
4. $\quad$ **if** $\textit{rank}[i] > 0$:
5. $\quad\quad j = SA[\textit{rank}[i] - 1]$ $\quad$ *// iepriekšējais sufikss sufiksu masīvā*
6. $\quad\quad$ **while** $T[i+h] = T[j+h]$: $\;h = h + 1$ $\quad$ *// pirmie $h$ burti jau zināmi*
7. $\quad\quad LCP[\textit{rank}[i]] = h$
8. $\quad\quad$ **if** $h > 0$: $\;h = h - 1$
9. $\quad$ **else**: $\;h = 0$

Cikls 6.rindā apstājas, vēlākais, sasniedzot unikālo $\mathtt{\\$}$. Mainīgais $h$ nepārsniedz $n$, un katrā ārējā cikla solī tas samazinās ne vairāk kā par $1$, tāpēc kopā tas palielinās ne vairāk kā $2n$ reizes -- laiks ir $O(n)$.

**Piemērs:** $T = \mathtt{banana\\$}$, $SA = [6, 5, 3, 1, 0, 4, 2]$, $\textit{rank} = [4, 3, 6, 2, 5, 1, 0]$.

| $i$ | $T[i:]$ | $\textit{rank}[i]$ | Priekštecis $T[j:]$ | $h$ sākumā | $LCP[\textit{rank}[i]]$ |
| --- | --- | --- | --- | --- | --- |
| $0$ | $\mathtt{banana\\$}$ | $4$ | $\mathtt{anana\\$}$ ($j = 1$) | $0$ | $0$ |
| $1$ | $\mathtt{anana\\$}$ | $3$ | $\mathtt{ana\\$}$ ($j = 3$) | $0$ | $3$ |
| $2$ | $\mathtt{nana\\$}$ | $6$ | $\mathtt{na\\$}$ ($j = 4$) | $2$ | $2$ |
| $3$ | $\mathtt{ana\\$}$ | $2$ | $\mathtt{a\\$}$ ($j = 5$) | $1$ | $1$ |
| $4$ | $\mathtt{na\\$}$ | $5$ | $\mathtt{banana\\$}$ ($j = 0$) | $0$ | $0$ |
| $5$ | $\mathtt{a\\$}$ | $1$ | $\mathtt{\\$}$ ($j = 6$) | $0$ | $0$ |
| $6$ | $\mathtt{\\$}$ | $0$ | -- | -- | -- |

Rindā $i = 2$ pirmos $2$ burtus nesalīdzina: no $LCP = 3$ iepriekšējā rindā zināms, ka $\mathtt{nana\\$}$ un tā priekštecim kopīgi ir vismaz $\mathtt{na}$.

### Sufiksu koks no sufiksu masīva un LCP masīva

Sufiksu koka lapas no kreisās uz labo ir sufiksu masīva secībā, bet $LCP[r]$ ir burtu dziļums mezglam, kurā atzarojas lapas $r-1$ un $r$. Tāpēc koku var uzbūvēt, pievienojot lapas pa vienai no kreisās uz labo. Stekā glabā koka *labējo malu* -- ceļu no saknes līdz pēdējai pievienotajai lapai; katram mezglam zināms tā burtu dziļums $\textit{depth}$.

$\textsf{SA-to-SuffixTree}(T, SA, LCP)$
1. $S$ = steks, kurā ir tikai sakne ($\textit{depth} = 0$)
2. **for** $r = 0$ **to** $n-1$:
3. $\quad h = LCP[r]$ (ja $r = 0$, tad $h = 0$); $\;\textit{last} = \bot$
4. $\quad$ **while** $\textit{depth}(S.\textsf{top}) > h$: $\;\textit{last} = S.\textsf{pop}()$ $\quad$ *// nokāpj pa labējo malu līdz dziļumam $h$*
5. $\quad$ **if** $\textit{depth}(S.\textsf{top}) < h$: $\quad$ *// atzarojuma punkts ir šķautnes $S.\textsf{top} \to \textit{last}$ vidū*
6. $\quad\quad v$ = jauns iekšējs mezgls ar $\textit{depth} = h$; $\;v$ aizstāj $\textit{last}$ kā $S.\textsf{top}$ bērns, $\textit{last}$ kļūst par $v$ bērnu
7. $\quad\quad S.\textsf{push}(v)$
8. $\quad$ jauna lapa (sufikss $SA[r]$, $\textit{depth} = n - SA[r]$) kļūst par $S.\textsf{top}$ pēdējo bērnu; to ieliek stekā

Šķautnes virkni nosaka abu galu dziļumi: ja mezgla $u$ apakškokā ir lapa $SA[r]$, tad šķautne no $p$ uz $u$ ir $T[SA[r] + \textit{depth}(p) : SA[r] + \textit{depth}(u)]$. Katrs mezgls stekā tiek ielikts un izņemts vienreiz, tāpēc laiks ir $O(n)$.

**Piemērs:** $T = \mathtt{banana\\$}$, $SA = [6, 5, 3, 1, 0, 4, 2]$, $LCP = [-, 0, 1, 3, 0, 0, 2]$. Mezglus apzīmējam ar to virknēm, lapas -- ar sufiksa numuru.

| $r$ | Lapa | $h$ | Izņem no steka | Jauns iekšējs mezgls | Steks pēc soļa |
| --- | --- | --- | --- | --- | --- |
| $0$ | $6$ | $0$ | -- | -- | $\varepsilon, 6$ |
| $1$ | $5$ | $0$ | $6$ | -- | $\varepsilon, 5$ |
| $2$ | $3$ | $1$ | $5$ | $\mathtt{a}$ (bērni $5$, $3$) | $\varepsilon, \mathtt{a}, 3$ |
| $3$ | $1$ | $3$ | $3$ | $\mathtt{ana}$ (bērni $3$, $1$) | $\varepsilon, \mathtt{a}, \mathtt{ana}, 1$ |
| $4$ | $0$ | $0$ | $1, \mathtt{ana}, \mathtt{a}$ | -- | $\varepsilon, 0$ |
| $5$ | $4$ | $0$ | $0$ | -- | $\varepsilon, 4$ |
| $6$ | $2$ | $2$ | $4$ | $\mathtt{na}$ (bērni $4$, $2$) | $\varepsilon, \mathtt{na}, 2$ |

Rezultāts ir tas pats koks, kas attēlā sadaļā "Sufiksu koki". Iekšējie mezgli šeit rodas tieši tā, kā **Dekarta kokā** (*Cartesian tree*) LCP masīvam: mazākā LCP vērtība intervālā ir dziļums mezglam, kas šo intervālu sadala (vienādas vērtības apvieno vienā mezglā).

### LCA un RMQ konstantā laikā

Vairākos šīs nodaļas lietojumos pieņēmām, ka divu jautājumu atbildes var uzzināt $O(1)$ laikā:

* **LCA:** zemākais kopīgais priekštecis diviem koka mezgliem (divu sufiksu $\mathrm{lcp}$ sufiksu kokā);
* **RMQ** (*range minimum query*, intervāla minimuma vaicājums): $\textsf{RMQ}_A(i, j)$ ir pozīcija ar mazāko vērtību masīva $A$ intervālā $A[i..j]$ (divu sufiksu $\mathrm{lcp}$ ar LCP masīvu, dokumentu izgūšana).

Abi uzdevumi ir savstarpēji reducējami, un abiem pēc $O(n)$ priekšapstrādes pietiek ar $O(1)$ laiku vaicājumam.

**Retā tabula** (*sparse table*): Katram $i$ un katram $k$, kuram $2^k \leq N$, iepriekš aprēķina minimumu intervālā garumā $2^k$, kas sākas pozīcijā $i$:

$$
M[k][i] = \min\left(A[i], \ldots, A[i + 2^k - 1]\right), \qquad M[k][i] = \min\left(M[k-1][i],\; M[k-1][i + 2^{k-1}]\right).
$$

Tabulā ir $O(N \log N)$ vērtību, un katru aprēķina $O(1)$ laikā. Vaicājumam $[i, j]$ izvēlas lielāko $k$, kuram $2^k \leq j - i + 1$; divi intervāli garumā $2^k$ -- viens sākas pozīcijā $i$, otrs beidzas pozīcijā $j$ -- kopā pārklāj visu $[i, j]$ (tie var pārklāties, bet minimumu tas neietekmē):

$$
\min\left(A[i..j]\right) = \min\left(M[k][i],\; M[k][j - 2^k + 1]\right), \qquad k = \lfloor \log_2 (j - i + 1) \rfloor.
$$

(Praksē tabulā glabā minimuma *pozīciju*, nevis vērtību.)

**Piemērs:** $A = [3, 8, 6, 4, 2, 5, 9, 7]$.

| $i$ | $0$ | $1$ | $2$ | $3$ | $4$ | $5$ | $6$ | $7$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $M[0][i] = A[i]$ | $3$ | $8$ | $6$ | $4$ | $2$ | $5$ | $9$ | $7$ |
| $M[1][i]$ (garums $2$) | $3$ | $6$ | $4$ | $2$ | $2$ | $5$ | $7$ | |
| $M[2][i]$ (garums $4$) | $3$ | $2$ | $2$ | $2$ | $2$ | | | |
| $M[3][i]$ (garums $8$) | $2$ | | | | | | | |

Vaicājums $[1, 3]$: garums $3$, $k = 1$, $\min(M[1][1], M[1][2]) = \min(6, 4) = 4$. Vaicājums $[0, 6]$: garums $7$, $k = 2$, $\min(M[2][0], M[2][3]) = \min(3, 2) = 2$.

**LCA ar RMQ (Eilera apgaita):** Apstaigā koku dziļumā un izraksta mezglu ikreiz, kad tajā nonāk -- gan ienākot pirmo reizi, gan atgriežoties no katra bērna. Koku ar $N$ mezgliem apstaigā $2N - 1$ soļos; masīvā $E$ ir apmeklētie mezgli, masīvā $D$ -- to dziļumi (šķautņu skaits līdz saknei), bet $\textit{first}[v]$ ir pirmā pozīcija, kurā $E$ parādās mezgls $v$. Tad

$$
\mathrm{LCA}(u, v) = E\left[\textsf{RMQ}_D(\textit{first}[u], \textit{first}[v])\right] \quad (\text{ja } \textit{first}[u] \leq \textit{first}[v]).
$$

Pamatojums: ceļā no $u$ līdz $v$ apgaita nepamet $\mathrm{LCA}(u, v)$ apakškoku, bet iziet caur pašu $\mathrm{LCA}(u, v)$ -- tas ir seklākais mezgls šajā apgaitas posmā.

**Piemērs:** Sufiksu koks tekstam $\mathtt{banana\\$}$ (attēls sadaļā "Sufiksu koki"); iekšējos mezglus apzīmējam ar to virknēm ($\varepsilon$ -- sakne), lapas -- ar sufiksu numuriem.

| Pozīcija | $0$ | $1$ | $2$ | $3$ | $4$ | $5$ | $6$ | $7$ | $8$ | $9$ | $10$ | $11$ | $12$ | $13$ | $14$ | $15$ | $16$ | $17$ | $18$ | $19$ | $20$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $E$ | $\varepsilon$ | $6$ | $\varepsilon$ | $\mathtt{a}$ | $5$ | $\mathtt{a}$ | $\mathtt{ana}$ | $3$ | $\mathtt{ana}$ | $1$ | $\mathtt{ana}$ | $\mathtt{a}$ | $\varepsilon$ | $0$ | $\varepsilon$ | $\mathtt{na}$ | $4$ | $\mathtt{na}$ | $2$ | $\mathtt{na}$ | $\varepsilon$ |
| $D$ | $0$ | $1$ | $0$ | $1$ | $2$ | $1$ | $2$ | $3$ | $2$ | $3$ | $2$ | $1$ | $0$ | $1$ | $0$ | $1$ | $2$ | $1$ | $2$ | $1$ | $0$ |

$\mathrm{LCA}(5, 3)$: $\textit{first}[5] = 4$, $\textit{first}[3] = 7$; minimums $D[4..7] = (2, 1, 2, 3)$ ir pozīcijā $5$, tātad LCA ir $\mathtt{a}$, un $\mathrm{lcp}(\mathtt{a\\$}, \mathtt{ana\\$}) = 1$ (mezgla $\mathtt{a}$ burtu dziļums). $\mathrm{LCA}(1, 4)$: minimums $D[9..16]$ ir pozīcijā $12$ -- sakne, un $\mathrm{lcp}(\mathtt{anana\\$}, \mathtt{na\\$}) = 0$.

**RMQ ar LCA (Dekarta koks):** Masīva $A$ Dekarta koka sakne ir minimuma pozīcija, kreisais apakškoks ir Dekarta koks masīva daļai pa kreisi no minimuma, labais -- pa labi. Tad $\textsf{RMQ}_A(i, j) = \mathrm{LCA}(i, j)$ Dekarta kokā, un Dekarta koku var uzbūvēt $O(N)$ laikā ar steku (kā iepriekšējā apakšsadaļā). Tātad abi uzdevumi ir ekvivalenti.

**Priekšapstrāde $O(n)$ laikā** (M.Benders, M.Farahs-Koltons -- *Michael Bender, Martin Farach-Colton*, 2000): Retā tabula prasa $O(N \log N)$ vietu. Eilera apgaitas masīvā $D$ blakus esošās vērtības atšķiras tieši par $\pm 1$, un to izmanto:

1. $D$ sadala blokos garumā $b = \frac{1}{2}\log_2 N$. Katra bloka minimumi veido masīvu garumā $N/b$; tam uzbūvē reto tabulu -- $O\left(\frac{N}{b} \log N\right) = O(N)$.
2. Vaicājums, kas aptver vairākus blokus, ir minimums no trim daļām: pirmā bloka beigām, veseliem blokiem pa vidu (retā tabula) un pēdējā bloka sākuma.
3. Vaicājumi viena bloka iekšienē: blokā minimuma pozīcija ir atkarīga tikai no $\pm 1$ soļu virknes, un tādu virkņu ir $2^{b-1} \leq \sqrt{N}$. Katrai no tām iepriekš aprēķina atbildes visiem $O(b^2)$ intervāliem -- kopā $O(\sqrt{N} \log^2 N) = o(N)$.

Tātad LCA pēc $O(n)$ priekšapstrādes var atrast $O(1)$ laikā, bet ar Dekarta koku -- arī RMQ jebkuram masīvam.

Sufiksu masīvi ir cieši saistīti ar Berouza-Vīlera transformāciju (sk. [4. Berouza-Vīlera transformācija]({{ '/lectures/lossless_burrows_wheeler/' | relative_url }})).

### FM indekss

Sufiksu masīvs teksta garumā $n$ aizņem $n$ veselus skaitļus, t.i. $4n$ vai $8n$ baitus -- daudzkārt vairāk nekā pats teksts. Cilvēka genomā ir ap $3 \cdot 10^9$ burtu $\mathtt{A}, \mathtt{C}, \mathtt{G}, \mathtt{T}$, un tā sufiksu masīvs neietilpst parasta datora atmiņā. P.Feraržina un Dž.Manzīni (*Paolo Ferragina, Giovanni Manzini*, 2000) atklāja, ka paraugu meklēšanai pietiek ar Berouza-Vīlera transformāciju un dažām nelielām tabulām. Šo datu struktūru sauc par *FM indeksu* (*FM-index*).

**BWT no sufiksu masīva:** Sakārtotās cikliskās permutācijas (4. lekcijā) atbilst sakārtotiem sufiksiem, jo $\mathtt{\\$}$ ir mazākais simbols. Tāpēc BWT pēdējā kolonna ir burti, kas atrodas tieši *pirms* katra sufiksa:

$$
L[r] = T[SA[r] - 1] \quad (\text{ja } SA[r] = 0, \text{ tad } L[r] = \mathtt{\$}).
$$

Tekstam $\mathtt{banana\\$}$:

| $r$ | $SA[r]$ | Sufikss ($F$ kolonna ir tā pirmais burts) | $L[r]$ |
| --- | --- | --- | --- |
| $0$ | $6$ | $\mathtt{\\$}$ | $\mathtt{a}$ |
| $1$ | $5$ | $\mathtt{a\\$}$ | $\mathtt{n}$ |
| $2$ | $3$ | $\mathtt{ana\\$}$ | $\mathtt{n}$ |
| $3$ | $1$ | $\mathtt{anana\\$}$ | $\mathtt{b}$ |
| $4$ | $0$ | $\mathtt{banana\\$}$ | $\mathtt{\\$}$ |
| $5$ | $4$ | $\mathtt{na\\$}$ | $\mathtt{a}$ |
| $6$ | $2$ | $\mathtt{nana\\$}$ | $\mathtt{a}$ |

Tātad $L = \mathtt{annb\\$aa}$ (tas pats, kas BWT($\mathtt{BANANA\\$}$) = $\mathtt{ANNB\\$AA}$ 4. lekcijā).

**Divas palīgtabulas:**

* $C[c]$ -- to teksta burtu skaits, kas alfabētiski ir mazāki par $c$. Rindas, kuru sufiksi sākas ar burtu $c$, aizņem sufiksu masīvā intervālu no $C[c]$ (ieskaitot) līdz $C[c] + (\text{burta } c \text{ biežums})$ (neieskaitot). Piemērā $C[\mathtt{\\$}] = 0$, $C[\mathtt{a}] = 1$, $C[\mathtt{b}] = 4$, $C[\mathtt{n}] = 5$.
* $\textit{Occ}(c, i)$ -- burta $c$ parādījumu skaits virknes $L$ prefiksā $L[0]\ldots{}L[i-1]$ (pirmajos $i$ burtos).

Ar šīm tabulām izsaka 4. lekcijas LF attēlojumu: $\textit{LF}(r) = C[L[r]] + \textit{Occ}(L[r], r)$. Tas balstās uz to pašu faktu, ko apgrieztā BWT: vienādi burti kolonnā $L$ un kolonnā $F$ ir sakārtoti vienā un tajā pašā secībā.

**Meklēšana atpakaļgaitā (*backward search*):** Visi sufiksi, kas sākas ar paraugu $P$, sufiksu masīvā aizņem vienu nepārtrauktu intervālu $[sp, ep)$. Šo intervālu atrod, lasot paraugu *no beigām*: ja zināms intervāls sufiksiem, kas sākas ar $P[j+1]\ldots{}P[m-1]$, tad tajā esošās rindas, kuru $L$ burts ir $c = P[j]$, ar LF attēlojumu pāriet tieši uz sufiksiem, kas sākas ar $cP[j+1]\ldots{}P[m-1]$. Turklāt tās pāriet uz nepārtrauktu intervālu, ko nosaka tikai tā galapunkti.

$\textsf{BackwardSearch}(P)$
1. $sp = 0$; $\;ep = n$ $\quad$ *// sākumā -- visas rindas*
2. **for** $j = m-1$ **downto** $0$:
3. $\quad c = P[j]$
4. $\quad sp = C[c] + \textit{Occ}(c, sp)$
5. $\quad ep = C[c] + \textit{Occ}(c, ep)$
6. $\quad$ **if** $sp \geq ep$: **return** "nav atrasts"
7. **return** $[sp, ep)$ $\quad$ *// parādījumu skaits ir $ep - sp$*

**Piemērs:** Meklējam $P = \mathtt{ana}$ tekstā $\mathtt{banana\\$}$ ($L = \mathtt{annb\\$aa}$).

| Solis | Burts $c$ | $sp = C[c] + \textit{Occ}(c, sp)$ | $ep = C[c] + \textit{Occ}(c, ep)$ | Sufiksi intervālā |
| --- | --- | --- | --- | --- |
| sākums | | $0$ | $7$ | visi |
| $j = 2$ | $\mathtt{a}$ | $1 + 0 = 1$ | $1 + 3 = 4$ | $\mathtt{a\\$}, \mathtt{ana\\$}, \mathtt{anana\\$}$ |
| $j = 1$ | $\mathtt{n}$ | $5 + 0 = 5$ | $5 + 2 = 7$ | $\mathtt{na\\$}, \mathtt{nana\\$}$ |
| $j = 0$ | $\mathtt{a}$ | $1 + 1 = 2$ | $1 + 3 = 4$ | $\mathtt{ana\\$}, \mathtt{anana\\$}$ |

Paraugs $\mathtt{ana}$ parādās $ep - sp = 2$ reizes; pozīcijas ir $SA[2] = 3$ un $SA[3] = 1$.

**Laiks un atmiņa:**

* Parādījumu skaitīšana prasa $m$ soļus, katrā -- divus $\textit{Occ}$ vaicājumus. Ja $\textit{Occ}$ vērtības glabā tikai ik pēc $b$ pozīcijām (kontrolpunktos), bet pārējo saskaita no $L$, tad vaicājums prasa $O(b)$ laiku; ar bitu operācijām to panāk konstantā laikā.
* Lai atrastu parādījumu *pozīcijas*, glabā tikai katru $s$-to sufiksu masīva elementu; trūkstošo $SA[r]$ atrod, ejot ar LF soļiem atpakaļ, līdz sastop saglabātu elementu ($\leq s$ soļi).
* Pati virkne $L$ labi saspiežas (sk. 4. lekcijā -- pārvietošana uz priekšu un entropijas kodi), tāpēc FM indekss var aizņemt *mazāk* vietas nekā oriģinālais teksts un tomēr ļauj meklēt jebkuru paraugu. Šādas datu struktūras sauc par *saspiestiem indeksiem*.

FM indeksu izmanto DNS lasījumu salīdzināšanas programmas (*read aligners*) Bowtie un BWA: miljoniem īsu DNS fragmentu jāatrod cilvēka genomā, un viss genoma indekss ietilpst dažos gigabaitos atmiņas.

### LZ77 ar sufiksu masīvu

LZ77 kodētājs (sk. [3. Lempela-Ziva algoritmi]({{ '/lectures/lossless_lempel_ziv/' | relative_url }})) katrā kursora pozīcijā $i$ risina stringu meklēšanas uzdevumu: atrast garāko virkni, kas sākas pozīcijā $i$ un kas jau ir parādījusies tekstā agrāk (sākas kādā pozīcijā $j < i$; sakritība drīkst pārklāties ar kodējamo daļu). Praktiskie kodētāji to dara ar heštabulām un ierobežotu logu. Sufiksu masīvs ļauj šo uzdevumu atrisināt *visām* pozīcijām kopā lineārā laikā un bez loga ierobežojuma.

**Definīcija:** *Garākā iepriekšējā faktora* masīvs (*longest previous factor*, LPF) ir

$$
\textit{LPF}[i] = \max \left\lbrace \mathrm{lcp}(T[i:], T[j:]) \,:\, 0 \leq j < i \right\rbrace,
$$

kur $\mathrm{lcp}$ ir divu sufiksu garākā kopīgā prefiksa garums (ja $i = 0$, tad $\textit{LPF}[0] = 0$). Pozīciju $j$, kurā maksimums sasniegts, sauc par *avotu* $\textit{src}[i]$.

**Galvenā ideja:** Divu sufiksu $\mathrm{lcp}$ ir minimums no LCP vērtībām starp to rindām sufiksu masīvā. Tāpēc, attālinoties no sufiksa $T[i:]$ rindas, $\mathrm{lcp}$ var tikai samazināties. No visiem agrākajiem sufiksiem ($j < i$) garākais kopīgais prefikss ir vienam no diviem *tuvākajiem* -- tuvākajam augstāk sufiksu masīvā un tuvākajam zemāk:

* $\textit{PSV}(i)$ (*previous smaller value*) -- tuvākā rinda virs sufiksa $T[i:]$ rindas, kurā $SA[r] < i$;
* $\textit{NSV}(i)$ (*next smaller value*) -- tuvākā rinda zem sufiksa $T[i:]$ rindas, kurā $SA[r] < i$.

Tad $\textit{LPF}[i] = \max\left(\mathrm{lcp}(T[i:], T[SA[\textit{PSV}(i)]:]),\; \mathrm{lcp}(T[i:], T[SA[\textit{NSV}(i)]:])\right)$, un avots ir tas no abiem sufiksiem, kas dod lielāko vērtību. Visas $\textit{PSV}$ un $\textit{NSV}$ vērtības var atrast vienā gājienā pa sufiksu masīvu ar steku (līdzīgi kā veidojot Dekarta koku), un arī $\textit{LPF}$ masīvu var aprēķināt $O(n)$ laikā (M.Krošmors, L.Ilie -- *Maxime Crochemore, Lucian Ilie*, 2008).

**LZ77 kodēšana ar LPF:** Kodētājs izvada tos pašus trijniekus $(d, \ell, x)$ kā 3. lekcijā: sakritība sākas $d$ pozīcijas pirms kursora, tās garums ir $\ell$, un $x$ ir simbols aiz sakritības.

$\textsf{LZ77-SA}(T)$ $\quad$ *// $T[0:n]$; pēdējais simbols $T[n-1] = \mathtt{\\$}$ vajadzīgs tikai sufiksu masīvam*
1. Izveido $SA$, $LCP$ un $\textit{LPF}$ (kopā ar avota pozīcijām $\textit{src}[i]$)
2. $i = 0$ $\quad$ *// kursora pozīcija*
3. **while** $i < n-1$:
4. $\quad \ell = \min(\textit{LPF}[i],\; n-2-i)$ $\quad$ *// atstāj vismaz vienu burtu $x$ (pirms dolāra)*
5. $\quad$ **if** $\ell = 0$: izvada $(0, 0, T[i])$
6. $\quad$ **else** izvada $(i - \textit{src}[i], \ell, T[i+\ell])$
7. $\quad i = i + \ell + 1$

**Salīdzinājums ar 3. lekciju:** $\textsf{LZ77-SA}$ dara to pašu, ko $\textsf{LZ77-Encode}(T, n, W, L)$ ar neierobežotu logu un priekšskata buferi ($W = L = \infty$): logs ir viss jau iekodētais teksts $T[0:i]$, priekšskata buferis -- viss pārējais teksts. Atšķirības ir tikai pierakstā:

* Šeit pozīcijas numurētas no $0$ (kā sufiksu masīvos), 3. lekcijā -- no $1$. Trijnieki $(d, \ell, x)$ no numerācijas nav atkarīgi, jo $d$ ir attālums, nevis pozīcija.
* Dolāru neiekodē: tas vajadzīgs tikai sufiksu masīvam.
* Ja vairākas agrākas pozīcijas dod vienāda garuma sakritību, $\textsf{LZ77-Encode}$ izvēlas tuvāko (mazāko $d$), bet $\textsf{LZ77-SA}$ -- to, ko atrod ar $\textit{PSV}$ vai $\textit{NSV}$. Tāpēc $d$ var atšķirties, bet $\ell$ un $x$ ir tie paši.

**Piemērs:** $T = \mathtt{abcabcabd\\$}$ ($n = 10$). Sufiksu masīvs ir $[9, 0, 3, 6, 1, 4, 7, 2, 5, 8]$.

| $i$ | Sufikss | $\textit{PSV}$ avots | $\textit{NSV}$ avots | $\textit{LPF}[i]$ | $\textit{src}[i]$ |
| --- | --- | --- | --- | --- | --- |
| $0$ | $\mathtt{abcabcabd\\$}$ | -- | -- | $0$ | -- |
| $1$ | $\mathtt{bcabcabd\\$}$ | $0$ | -- | $0$ | -- |
| $2$ | $\mathtt{cabcabd\\$}$ | $1$ | -- | $0$ | -- |
| $3$ | $\mathtt{abcabd\\$}$ | $0$ | $1$ | $5$ | $0$ |
| $4$ | $\mathtt{bcabd\\$}$ | $1$ | $2$ | $4$ | $1$ |
| $5$ | $\mathtt{cabd\\$}$ | $2$ | -- | $3$ | $2$ |

(Kolonnās "avots" ir pozīcija $SA[r]$ attiecīgajā rindā $r$; tabulā parādītas tikai tās pozīcijas, kas vajadzīgas kodēšanai.) Piemēram, sufiksam $T[3:] = \mathtt{abcabd\\$}$ sufiksu masīvā tieši virs tā ir $T[0:] = \mathtt{abcabcabd\\$}$ ($0 < 3$, kopīgais prefikss $\mathtt{abcab}$ garumā $5$), tāpēc $\textit{LPF}[3] = 5$.

Kodētājs izvada $(0,0,\mathtt{a})$, $(0,0,\mathtt{b})$, $(0,0,\mathtt{c})$, un tad pozīcijā $i = 3$ -- $(3, 5, \mathtt{d})$: $5$ burtus $\mathtt{abcab}$ kopē no $3$ pozīcijām atpakaļ (sakritība pārklājas ar kodējamo daļu), un pievieno $\mathtt{d}$.

**Kur to lieto:** Praktiskie kompresori (gzip, zstd) ierobežo logu un meklē ar heštabulām vai binārajiem kokiem, jo tas ir ātrāk un prasa mazāk atmiņas. Sufiksu masīvus izmanto, ja vajag *optimālu* faktorizāciju vai ļoti garu logu, piemēram, saspiežot lielas līdzīgu tekstu kolekcijas (daudzu cilvēku genomus, dokumentu versiju vēsturi). LZ77 frāžu skaits $z$ ir teksta atkārtotības mērs. Uz tā balstās LZ indekss, bet r-indekss balstās uz līdzīgu mēru -- vienādu burtu virkņu (*runs*) skaitu $r$ BWT virknē $L$. Abi, līdzīgi FM indeksam, ļauj meklēt tieši saspiestā tekstā.

## Uzdevumi

Rīks paraugu meklēšanai vārdnīcā: [Pattern Match](https://www.litscape.com/word_tools/pattern_match.php).

**14.1. uzdevums (Garākie kopīgie apakšstringi):** Garākais kopīgais apakšstrings tekstiem $T_1$ un $T_2$ ir garākais strings, kas ietilpst abos tekstos. Dinamiskā programmēšana dod $O(n_1 \cdot n_2)$ laika algoritmu, kur $\lvert T_1\rvert  = n_1$ un $\lvert T_2\rvert  = n_2$. (Sk. [tabulas veidošanas piemēru](https://bit.ly/3rcGUev).)

<img
  alt="Garākā kopīgā apakšstringa dinamiskās programmēšanas tabula"
  src="{{ '/lectures/strings_suffix_structures/figs/longest-common-substring-matrix.png' | relative_url }}"
  style="width: 100%; max-width: 480px; border:none; background-color:#FFFFFF;"
/>

*Dinamiskās programmēšanas tabula virknēm $\mathtt{ABCXYZAY}$ un $\mathtt{XYZABCB}$: šūnā ir garākā kopīgā sufiksa garums abu virkņu prefiksiem. Lielākā vērtība $4$ atbilst garākajam kopīgajam apakšstringam $\mathtt{XYZA}$.*

Aplūkot virknes $T_1 = \mathtt{banana\\$}_1$ un $T_2 = \mathtt{guanabana\\$}_2$. Tās ir uzrakstītas šādā alfabētā:

$$
\Sigma = \lbrace \mathtt{\$}_1, \mathtt{\$}_2, \mathtt{a}, \mathtt{b}, \mathtt{g}, \mathtt{n}, \mathtt{u} \rbrace.
$$

* **(A)** Uzzīmēt sufiksu koku tekstam $\mathtt{banana\\$}_1$.
* **(B)** Pievienot esošajam kokam sufiksus arī no teksta $\mathtt{guanabana\\$}_2$. (Var arī izveidot sufiksu koku uzreiz tekstam $\mathtt{banana\\$}_1\mathtt{guanabana\\$}_2$.)
* **(C)** Vizuāli noteikt garāko kopīgo apakšstringu virknēm $\mathtt{banana}$ un $\mathtt{guanabana}$. Atzīmēt atbilstošo mezglu sufiksu kokā. Kāda ir šī mezgla apakškoka īpašība?
* **(D)** Aprakstīt, kā ar vienu koka apstaigāšanu atrast šo mezglu, un pamatot, ka viss algoritms prasa $O(n_1+n_2)$ laiku. Kā to vispārināt $k$ tekstiem?

*Piezīme:* Attēlot sufiksu kokus saspiestā formā; tekstu aiz pirmā dolāra lapās var nerakstīt.

**Risinājums:**

* **(A)** Sk. sufiksu koku tekstam $\mathtt{banana\\$}$ sadaļā "Sufiksu koki" ($\mathtt{\\$}$ vietā raksta $\mathtt{\\$}_1$).
* **(B)** Attēlā ir vispārinātais sufiksu koks (lapas iekrāsotas pēc teksta; kvadrātos -- sufiksa sākuma pozīcija savā tekstā).

<img
  alt="Vispārinātais sufiksu koks tekstiem banana un guanabana"
  src="{{ '/lectures/strings_suffix_structures/figs/banana-guanabana-suffix-tree.svg' | relative_url }}"
  style="width: 100%; max-width: 830px; border:none; background-color:#FFFFFF;"
/>

* **(C)** Garākais kopīgais apakšstrings ir $\mathtt{bana}$ (attēlā zilā krāsā). Mezgla $\mathtt{bana}$ apakškokā ir gan lapa no $\mathtt{banana\\$}_1$, gan lapa no $\mathtt{guanabana\\$}_2$, un starp visiem mezgliem ar šo īpašību tam ir lielākais burtu dziļums ($4$). (Mezglam $\mathtt{ana}$ arī ir abu tekstu lapas, bet tā burtu dziļums ir $3$.)
* **(D)** Apstaigājot koku dziļumā (DFS), katram mezglam no bērniem aprēķina divus bitus: vai apakškokā ir $\mathtt{\\$}_1$ lapa un vai ir $\mathtt{\\$}_2$ lapa; vienlaikus aprēķina burtu dziļumu (vecāka dziļums plus šķautnes garums). Starp mezgliem ar abiem bitiem izvēlas dziļāko. Katru mezglu apstrādā vienreiz, un mezglu skaits ir $O(n_1 + n_2)$. Tekstiem $T_1, \ldots, T_k$ bitu pāra vietā glabā $k$ bitu vektoru, un mezgls der, ja tajā ir visi $k$ biti (vai vismaz $m$ biti, ja meklē apakšstringu, kas ir vismaz $m$ tekstos).

**14.2. uzdevums (Sufiksu masīva izveidošana):** Aplūkot tekstu $\mathtt{mississippi\\$}$ alfabētā $\Sigma = \lbrace \mathtt{\\$}, \mathtt{i}, \mathtt{m}, \mathtt{p}, \mathtt{s} \rbrace$ (simboli uzrakstīti alfabētiskā secībā).

* **(A)** Izveidot sufiksu masīvu šim tekstam.
* **(B)** Izveidot LCP masīvu -- atrast garākos kopīgos prefiksus jebkuriem diviem alfabētiski blakus esošiem sufiksiem.
* **(C)** Izmantot sufiksu masīvu un LCP masīvu, lai izveidotu (saspiestu) sufiksu koku šim tekstam.

**Risinājums:**

```python
T = 'mississippi$'
SA = sorted(range(len(T)), key=lambda i: T[i:])
for r, i in enumerate(SA):
    print(r, i, T[i:])
```

| $r$ | $SA[r]$ | Sufikss | $LCP[r]$ |
| --- | --- | --- | --- |
| $0$ | $11$ | $\mathtt{\\$}$ | -- |
| $1$ | $10$ | $\mathtt{i\\$}$ | $0$ |
| $2$ | $7$ | $\mathtt{ippi\\$}$ | $1$ |
| $3$ | $4$ | $\mathtt{issippi\\$}$ | $1$ |
| $4$ | $1$ | $\mathtt{ississippi\\$}$ | $4$ |
| $5$ | $0$ | $\mathtt{mississippi\\$}$ | $0$ |
| $6$ | $9$ | $\mathtt{pi\\$}$ | $0$ |
| $7$ | $8$ | $\mathtt{ppi\\$}$ | $1$ |
| $8$ | $6$ | $\mathtt{sippi\\$}$ | $0$ |
| $9$ | $3$ | $\mathtt{sissippi\\$}$ | $2$ |
| $10$ | $5$ | $\mathtt{ssippi\\$}$ | $1$ |
| $11$ | $2$ | $\mathtt{ssissippi\\$}$ | $3$ |

* **(A)** $SA = [11, 10, 7, 4, 1, 0, 9, 8, 6, 3, 5, 2]$.
* **(B)** $LCP = [-, 0, 1, 1, 4, 0, 0, 1, 0, 2, 1, 3]$.
* **(C)** Koku būvē no kreisās uz labo: lapas ir sufiksu masīva secībā, un katra $LCP[r]$ vērtība ir burtu dziļums mezglam, kurā atzarojas lapas $r-1$ un $r$. Piemēram, $LCP[4] = 4$ nozīmē, ka $\mathtt{issippi\\$}$ un $\mathtt{ississippi\\$}$ atzarojas mezglā $\mathtt{issi}$; $LCP[2] = LCP[3] = 1$ -- ka lapas $1$, $2$ un mezgls $\mathtt{issi}$ ir mezgla $\mathtt{i}$ bērni; $LCP[r] = 0$ -- ka lapa $r$ sāk jaunu saknes apakškoku. Tieši tā darbojas algoritms $\textsf{SA-to-SuffixTree}$ (sadaļa "Sufiksu koks no sufiksu masīva un LCP masīva").

<img
  alt="Sufiksu koks, sufiksu masīvs un LCP masīvs tekstam mississippi$"
  src="{{ '/lectures/strings_suffix_structures/figs/mississippi-suffix-tree.svg' | relative_url }}"
  style="width: 100%; max-width: 730px; border:none; background-color:#FFFFFF;"
/>

**14.3. uzdevums (Prefiksu dubultošana un Kasai algoritms):** Aplūkot tekstu $T = \mathtt{ababaa\\$}$ alfabētā $\mathtt{\\$} < \mathtt{a} < \mathtt{b}$.

* **(A)** Ar prefiksu dubultošanu atrast rangus $\textit{rank}_1$, $\textit{rank}_2$, $\textit{rank}_4$ un sufiksu masīvu. Cik dubultošanas soļu vajag?
* **(B)** Ar Kasai algoritmu atrast LCP masīvu. Katram $i$ norādīt sufiksa $T[i:]$ priekšteci sufiksu masīvā un $h$ vērtību, ar kuru sākas salīdzināšana.
* **(C)** Pamatot, kāpēc tekstam $\mathtt{a}^{n-1}\mathtt{\\$}$ naivā sufiksu šķirošana prasa $\Theta(n^2 \log n)$ burtu salīdzināšanu (ja šķirošana prasa $\Theta(n \log n)$ salīdzināšanu), bet prefiksu dubultošana -- tikai $O(n \log n)$ laiku.

**Risinājums:**

* **(A)** Burtu rangi: $\mathtt{\\$} = 0$, $\mathtt{a} = 1$, $\mathtt{b} = 2$.

  | $i$ | $0$ | $1$ | $2$ | $3$ | $4$ | $5$ | $6$ |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | $T[i]$ | $\mathtt{a}$ | $\mathtt{b}$ | $\mathtt{a}$ | $\mathtt{b}$ | $\mathtt{a}$ | $\mathtt{a}$ | $\mathtt{\\$}$ |
  | $\textit{rank}_1[i]$ | $1$ | $2$ | $1$ | $2$ | $1$ | $1$ | $0$ |
  | pāris $(\textit{rank}_1[i], \textit{rank}_1[i+1])$ | $(1,2)$ | $(2,1)$ | $(1,2)$ | $(2,1)$ | $(1,1)$ | $(1,0)$ | $(0,-1)$ |
  | $\textit{rank}_2[i]$ | $3$ | $4$ | $3$ | $4$ | $2$ | $1$ | $0$ |
  | pāris $(\textit{rank}_2[i], \textit{rank}_2[i+2])$ | $(3,3)$ | $(4,4)$ | $(3,2)$ | $(4,1)$ | $(2,0)$ | $(1,-1)$ | $(0,-1)$ |
  | $\textit{rank}_4[i]$ | $4$ | $6$ | $3$ | $5$ | $2$ | $1$ | $0$ |

  Pēc pirmās dubultošanas rangi vēl atkārtojas ($\mathtt{ab}$ pozīcijās $0$ un $2$, $\mathtt{ba}$ pozīcijās $1$ un $3$), pēc otrās visi ir dažādi. Vajag $2$ dubultošanas soļus, un $SA = [6, 5, 4, 2, 0, 3, 1]$ (sufiksi $\mathtt{\\$}$, $\mathtt{a\\$}$, $\mathtt{aa\\$}$, $\mathtt{abaa\\$}$, $\mathtt{ababaa\\$}$, $\mathtt{baa\\$}$, $\mathtt{babaa\\$}$).
* **(B)** $\textit{rank} = [4, 6, 3, 5, 2, 1, 0]$.

  | $i$ | $T[i:]$ | Priekštecis $T[j:]$ | $h$ sākumā | $LCP[\textit{rank}[i]]$ |
  | --- | --- | --- | --- | --- |
  | $0$ | $\mathtt{ababaa\\$}$ | $\mathtt{abaa\\$}$ ($j = 2$) | $0$ | $LCP[4] = 3$ |
  | $1$ | $\mathtt{babaa\\$}$ | $\mathtt{baa\\$}$ ($j = 3$) | $2$ | $LCP[6] = 2$ |
  | $2$ | $\mathtt{abaa\\$}$ | $\mathtt{aa\\$}$ ($j = 4$) | $1$ | $LCP[3] = 1$ |
  | $3$ | $\mathtt{baa\\$}$ | $\mathtt{ababaa\\$}$ ($j = 0$) | $0$ | $LCP[5] = 0$ |
  | $4$ | $\mathtt{aa\\$}$ | $\mathtt{a\\$}$ ($j = 5$) | $0$ | $LCP[2] = 1$ |
  | $5$ | $\mathtt{a\\$}$ | $\mathtt{\\$}$ ($j = 6$) | $0$ | $LCP[1] = 0$ |
  | $6$ | $\mathtt{\\$}$ | -- | -- | -- |

  $LCP = [-, 0, 1, 1, 3, 0, 2]$. Rindās $i = 1$ un $i = 2$ salīdzināšana sākas nevis no sākuma, bet no $h = 2$ un $h = 1$.
* **(C)** Sufiksu $\mathtt{a}^k\mathtt{\\$}$ un $\mathtt{a}^l\mathtt{\\$}$ salīdzināšana prasa $\min(k, l) + 1$ burtu salīdzināšanu, un vairumam pāru tas ir $\Theta(n)$; tātad $\Theta(n \log n)$ sufiksu salīdzināšanas prasa $\Theta(n^2 \log n)$ burtu salīdzināšanu. Prefiksu dubultošana nesalīdzina burtus, bet rangu pārus (katrs pāris -- $O(1)$), un tai vajag $\lceil \log_2 n \rceil$ soļus pa $O(n)$ (ar *radix sort*), neatkarīgi no tā, cik garas ir atkārtotās daļas.

**14.4. uzdevums (Meklēšana sufiksu masīvā):** Izmantot teksta $\mathtt{mississippi\\$}$ sufiksu masīvu no 14.2. uzdevuma.

* **(A)** Ar $\textsf{SA-Search}$ atrast intervālu $[sp, ep)$ paraugam $P = \mathtt{ssi}$. Katram solim pierakstīt $[lo, hi)$, $\textit{mid}$ un salīdzināmo sufiksu. Kurās pozīcijās $P$ parādās tekstā?
* **(B)** To pašu izdarīt paraugam $P = \mathtt{ppa}$. Kā no rezultāta redzams, ka paraugs neparādās? Starp kuriem sufiksiem tas būtu sufiksu masīvā?
* **(C)** Cik burtu salīdzināšanu $\textsf{SA-Search}$ prasa sliktākajā gadījumā tekstam garumā $n$ un paraugam garumā $m$?

**Risinājums:**

* **(A)**

  | Meklēšana | $[lo, hi)$ | $\textit{mid}$ | $T[SA[\textit{mid}]:]$ | Salīdzinājums ar $\mathtt{ssi}$ |
  | --- | --- | --- | --- | --- |
  | $sp$ | $[0, 12)$ | $6$ | $\mathtt{pi\\$}$ | $\mathtt{pi\\$} < \mathtt{ssi}$, tātad $lo = 7$ |
  | $sp$ | $[7, 12)$ | $9$ | $\mathtt{sissippi\\$}$ | $\mathtt{sis} < \mathtt{ssi}$, tātad $lo = 10$ |
  | $sp$ | $[10, 12)$ | $11$ | $\mathtt{ssissippi\\$}$ | $\mathtt{ssi} \geq \mathtt{ssi}$, tātad $hi = 11$ |
  | $sp$ | $[10, 11)$ | $10$ | $\mathtt{ssippi\\$}$ | $\mathtt{ssi} \geq \mathtt{ssi}$, tātad $hi = 10$; $\;sp = 10$ |
  | $ep$ | $[10, 12)$ | $11$ | $\mathtt{ssissippi\\$}$ | $\mathtt{ssi} \leq \mathtt{ssi}$, tātad $lo = 12$; $\;ep = 12$ |

  Intervāls $[10, 12)$: $\mathtt{ssi}$ parādās $2$ reizes, pozīcijās $SA[10] = 5$ un $SA[11] = 2$ ($\mathtt{mi\underline{ssi}ssippi}$, $\mathtt{missi\underline{ssi}ppi}$).
* **(B)**

  | Meklēšana | $[lo, hi)$ | $\textit{mid}$ | $T[SA[\textit{mid}]:]$ | Salīdzinājums ar $\mathtt{ppa}$ |
  | --- | --- | --- | --- | --- |
  | $sp$ | $[0, 12)$ | $6$ | $\mathtt{pi\\$}$ | $\mathtt{pi\\$} < \mathtt{ppa}$, tātad $lo = 7$ |
  | $sp$ | $[7, 12)$ | $9$ | $\mathtt{sissippi\\$}$ | $\mathtt{sis} \geq \mathtt{ppa}$, tātad $hi = 9$ |
  | $sp$ | $[7, 9)$ | $8$ | $\mathtt{sippi\\$}$ | $\mathtt{sip} \geq \mathtt{ppa}$, tātad $hi = 8$ |
  | $sp$ | $[7, 8)$ | $7$ | $\mathtt{ppi\\$}$ | $\mathtt{ppi} \geq \mathtt{ppa}$, tātad $hi = 7$; $\;sp = 7$ |
  | $ep$ | $[7, 12)$ | $9$ | $\mathtt{sissippi\\$}$ | $\mathtt{sis} > \mathtt{ppa}$, tātad $hi = 9$ |
  | $ep$ | $[7, 9)$ | $8$ | $\mathtt{sippi\\$}$ | $\mathtt{sip} > \mathtt{ppa}$, tātad $hi = 8$ |
  | $ep$ | $[7, 8)$ | $7$ | $\mathtt{ppi\\$}$ | $\mathtt{ppi} > \mathtt{ppa}$, tātad $hi = 7$; $\;ep = 7$ |

  $sp = ep = 7$, tātad intervāls ir tukšs un paraugs neparādās. Sufiksu masīvā $\mathtt{ppa}$ būtu starp rindām $6$ ($\mathtt{pi\\$}$) un $7$ ($\mathtt{ppi\\$}$).
* **(C)** Katra binārā meklēšana veic $\lceil \log_2 (n+1) \rceil$ soļus, katrā solī -- ne vairāk kā $m$ burtu salīdzināšanu. Kopā $O(m \log n)$, šeit ne vairāk kā $2 \cdot 4 \cdot 3 = 24$ burtu salīdzināšanas.

**14.5. uzdevums (Berouza-Vīlera transformācija):** Aplūkot tekstu $T = \mathtt{ananas\\$}$ alfabētā $\mathtt{\\$} < \mathtt{a} < \mathtt{n} < \mathtt{s}$.

* **(A)** Izrakstīt visas teksta $T$ cikliskās permutācijas, sakārtot tās alfabētiski un atrast BWT -- sakārtotās matricas pēdējo kolonnu $L$. Kurā rindā ir pats $T$?
* **(B)** Atrast sufiksu masīvu un pārbaudīt, ka $L[r] = T[SA[r]-1]$.
* **(C)** Atjaunot tekstu $T$ no $L$ ar LF attēlojumu $\textit{LF}(r) = C[L[r]] + \textit{Occ}(L[r], r)$.

**Risinājums:**

* **(A)** Cikliskās permutācijas ir $\mathtt{ananas\\$}$, $\mathtt{nanas\\$a}$, $\mathtt{anas\\$an}$, $\mathtt{nas\\$ana}$, $\mathtt{as\\$anan}$, $\mathtt{s\\$anana}$, $\mathtt{\\$ananas}$. Sakārtotas:

  | $r$ | Cikliskā permutācija | $F[r]$ | $L[r]$ |
  | --- | --- | --- | --- |
  | $0$ | $\mathtt{\\$ananas}$ | $\mathtt{\\$}$ | $\mathtt{s}$ |
  | $1$ | $\mathtt{ananas\\$}$ | $\mathtt{a}$ | $\mathtt{\\$}$ |
  | $2$ | $\mathtt{anas\\$an}$ | $\mathtt{a}$ | $\mathtt{n}$ |
  | $3$ | $\mathtt{as\\$anan}$ | $\mathtt{a}$ | $\mathtt{n}$ |
  | $4$ | $\mathtt{nanas\\$a}$ | $\mathtt{n}$ | $\mathtt{a}$ |
  | $5$ | $\mathtt{nas\\$ana}$ | $\mathtt{n}$ | $\mathtt{a}$ |
  | $6$ | $\mathtt{s\\$anana}$ | $\mathtt{s}$ | $\mathtt{a}$ |

  BWT($\mathtt{ananas\\$}$) $= \mathtt{s\\$nnaaa}$; pats teksts ir rindā $1$ (tajā rindā, kur $L[r] = \mathtt{\\$}$). Vienādi burti $L$ kolonnā sagrupējas ($\mathtt{nn}$, $\mathtt{aaa}$), jo tiem seko līdzīgi konteksti: visiem $\mathtt{n}$ seko $\mathtt{a}$, bet visiem $\mathtt{a}$ seko $\mathtt{n}$ vai $\mathtt{s}$.
* **(B)** Sakārtotie sufiksi ir $\mathtt{\\$}$ (6), $\mathtt{ananas\\$}$ (0), $\mathtt{anas\\$}$ (2), $\mathtt{as\\$}$ (4), $\mathtt{nanas\\$}$ (1), $\mathtt{nas\\$}$ (3), $\mathtt{s\\$}$ (5), tātad $SA = [6, 0, 2, 4, 1, 3, 5]$. Burti pirms sufiksiem: $T[5] = \mathtt{s}$, $\mathtt{\\$}$ (jo $SA[1] = 0$), $T[1] = \mathtt{n}$, $T[3] = \mathtt{n}$, $T[0] = \mathtt{a}$, $T[2] = \mathtt{a}$, $T[4] = \mathtt{a}$ -- tas ir tas pats $L = \mathtt{s\\$nnaaa}$.
* **(C)** Kolonna $F$ ir $L$ burti sakārtoti: $\mathtt{\\$aaanns}$, tāpēc $C[\mathtt{\\$}] = 0$, $C[\mathtt{a}] = 1$, $C[\mathtt{n}] = 4$, $C[\mathtt{s}] = 6$. LF attēlojums:

  | $r$ | $0$ | $1$ | $2$ | $3$ | $4$ | $5$ | $6$ |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | $L[r]$ | $\mathtt{s}$ | $\mathtt{\\$}$ | $\mathtt{n}$ | $\mathtt{n}$ | $\mathtt{a}$ | $\mathtt{a}$ | $\mathtt{a}$ |
  | $\textit{LF}(r)$ | $6+0=6$ | $0+0=0$ | $4+0=4$ | $4+1=5$ | $1+0=1$ | $1+1=2$ | $1+2=3$ |

  Rindā $0$ ir permutācija, kas sākas ar $\mathtt{\\$}$, tāpēc $L[0]$ ir teksta pēdējais burts. No tās ar LF soļiem ejam pa tekstu atpakaļ: rindas $0 \to 6 \to 3 \to 5 \to 2 \to 4 \to 1$, un to $L$ burti ir $\mathtt{s}, \mathtt{a}, \mathtt{n}, \mathtt{a}, \mathtt{n}, \mathtt{a}, \mathtt{\\$}$. Nolasot no beigām, iegūst $\mathtt{ananas}$ (un rindā $1$, kur ir $\mathtt{\\$}$, apstājas).

**14.6. uzdevums (Meklēšana ar FM indeksu):** Aplūkot tekstu $T = \mathtt{abaaba\\$}$ alfabētā $\Sigma = \lbrace \mathtt{\\$}, \mathtt{a}, \mathtt{b} \rbrace$.

* **(A)** Atrast sufiksu masīvu un BWT virkni $L$ (izmantot $L[r] = T[SA[r]-1]$).
* **(B)** Atrast tabulu $C[c]$.
* **(C)** Ar meklēšanu atpakaļgaitā noteikt, cik reižu tekstā parādās $\mathtt{aba}$ un kurās pozīcijās.
* **(D)** Ar meklēšanu atpakaļgaitā pārliecināties, ka $\mathtt{bb}$ tekstā neparādās.

**Risinājums:**

* **(A)** Sakārtotie sufiksi: $\mathtt{\\$}$ (6), $\mathtt{a\\$}$ (5), $\mathtt{aaba\\$}$ (2), $\mathtt{aba\\$}$ (3), $\mathtt{abaaba\\$}$ (0), $\mathtt{ba\\$}$ (4), $\mathtt{baaba\\$}$ (1). Tātad $SA = [6, 5, 2, 3, 0, 4, 1]$ un $L = \mathtt{abba\\$aa}$.
* **(B)** Tekstā ir viens $\mathtt{\\$}$, četri $\mathtt{a}$ un divi $\mathtt{b}$, tāpēc $C[\mathtt{\\$}] = 0$, $C[\mathtt{a}] = 1$, $C[\mathtt{b}] = 5$.
* **(C)** Sākums $[0, 7)$. Burts $\mathtt{a}$: $sp = 1 + \textit{Occ}(\mathtt{a}, 0) = 1$, $ep = 1 + \textit{Occ}(\mathtt{a}, 7) = 1 + 4 = 5$. Burts $\mathtt{b}$: $sp = 5 + \textit{Occ}(\mathtt{b}, 1) = 5$, $ep = 5 + \textit{Occ}(\mathtt{b}, 5) = 5 + 2 = 7$. Burts $\mathtt{a}$: $sp = 1 + \textit{Occ}(\mathtt{a}, 5) = 1 + 2 = 3$, $ep = 1 + \textit{Occ}(\mathtt{a}, 7) = 5$. Intervāls $[3, 5)$: $\mathtt{aba}$ parādās $2$ reizes, pozīcijās $SA[3] = 3$ un $SA[4] = 0$.
* **(D)** Burts $\mathtt{b}$: $[5, 7)$ (kā iepriekš). Nākamais burts $\mathtt{b}$: $sp = 5 + \textit{Occ}(\mathtt{b}, 5) = 7$, $ep = 5 + \textit{Occ}(\mathtt{b}, 7) = 7$. Tā kā $sp \geq ep$, paraugs neparādās. (Rindās $5$ un $6$, kuru sufiksi sākas ar $\mathtt{b}$, $L$ burti ir $\mathtt{a}$ -- nevienam $\mathtt{b}$ neiet pa priekšu $\mathtt{b}$.)

**14.7. uzdevums (LZ77 ar garāko iepriekšējo faktoru):** Aplūkot tekstu $T = \mathtt{abababb\\$}$ ($n = 8$; dolārs vajadzīgs tikai sufiksu masīvam).

* **(A)** Atrast sufiksu masīvu un LCP masīvu.
* **(B)** Ar $\textit{PSV}$ un $\textit{NSV}$ atrast $\textit{LPF}[2]$ un tā avota pozīciju $\textit{src}[2]$.
* **(C)** Atrast LZ77 trijniekus $(d, \ell, x)$, ko izvada $\textsf{LZ77-SA}$. Pierakstīt kodēšanu tabulā tāpat kā 3. lekcijas 3.1. uzdevumā (kursors, logs, garākā sakritība, izvade).
* **(D)** Atkodēt iegūtos trijniekus ar $\textsf{LZ77-Decode}$ un pierakstīt tos arī *gzip* formātā no 3.1. uzdevuma (burts $x$ kā $(1, x)$, sakritība garumā vismaz $3$ kā $(0, d, \ell)$).

**Risinājums:**

* **(A)** Sakārtotie sufiksi un LCP ar iepriekšējo sufiksu:

  | $r$ | $0$ | $1$ | $2$ | $3$ | $4$ | $5$ | $6$ | $7$ |
  | --- | --- | --- | --- | --- | --- | --- | --- | --- |
  | $SA[r]$ | $7$ | $0$ | $2$ | $4$ | $6$ | $1$ | $3$ | $5$ |
  | Sufikss | $\mathtt{\\$}$ | $\mathtt{abababb\\$}$ | $\mathtt{ababb\\$}$ | $\mathtt{abb\\$}$ | $\mathtt{b\\$}$ | $\mathtt{bababb\\$}$ | $\mathtt{babb\\$}$ | $\mathtt{bb\\$}$ |
  | $LCP[r]$ | -- | $0$ | $4$ | $2$ | $0$ | $1$ | $3$ | $1$ |

* **(B)** Sufikss $T[2:] = \mathtt{ababb\\$}$ ir rindā $2$. Tuvākā rinda virs tās ar $SA[r] < 2$ ir rinda $1$ ($SA[1] = 0$), $\mathrm{lcp} = LCP[2] = 4$. Tuvākā rinda zem tās ar $SA[r] < 2$ ir rinda $5$ ($SA[5] = 1$), $\mathrm{lcp} = \min(LCP[3], LCP[4], LCP[5]) = \min(2, 0, 1) = 0$. Tātad $\textit{LPF}[2] = 4$ un $\textit{src}[2] = 0$: virkne $\mathtt{abab}$, kas sākas pozīcijā $2$, jau ir sākusies pozīcijā $0$.
* **(C)** Kursors $i$ sadala tekstu divās daļās: logs $T[0:i]$ ir jau iekodētais teksts (logs nav ierobežots), priekšskata buferis $T[i:n-1]$ -- vēl neiekodētais (bez dolāra). Garākā sakritība sākas logā pozīcijā $\textit{src}[i]$, tāpēc $d = i - \textit{src}[i]$, un $\ell = \min(\textit{LPF}[i], n-2-i)$.

  | Kursors $i$ | Logs | Priekšskata buferis | Garākā sakritība | Izvade |
  | --- | --- | --- | --- | --- |
  | $0$ | -- | $\mathtt{abababb}$ | nav ($\textit{LPF}[0] = 0$) | $(0, 0, \mathtt{a})$ |
  | $1$ | $\mathtt{a}$ | $\mathtt{bababb}$ | nav ($\textit{LPF}[1] = 0$) | $(0, 0, \mathtt{b})$ |
  | $2$ | $\mathtt{ab}$ | $\mathtt{ababb}$ | $\mathtt{abab}$ no pozīcijas $0$: $d = 2$, $\ell = \min(4, 8-2-2) = 4$ | $(2, 4, \mathtt{b})$ |

  Pēc tam $i = 2 + 4 + 1 = 7 = n - 1$, un kodēšana beidzas. Sakritība $\mathtt{abab}$ sākas logā, bet turpinās priekšskata buferī: $d = 2 < \ell = 4$. 3. lekcijas numerācijā (no $1$) kursors būtu pozīcijās $1, 2, 3$, bet trijnieki ir tie paši. Arī $\textsf{LZ77-Encode}$ ar $W = L = \infty$ izvada tieši šos trijniekus.
* **(D)** Atkodētājs neko nemeklē, tikai kopē pa vienam burtam:

  | Trijnieks | Ko dara atkodētājs | Atkodētais teksts |
  | --- | --- | --- |
  | $(0, 0, \mathtt{a})$ | pieraksta $\mathtt{a}$ | $\mathtt{a}$ |
  | $(0, 0, \mathtt{b})$ | pieraksta $\mathtt{b}$ | $\mathtt{ab}$ |
  | $(2, 4, \mathtt{b})$ | $T[2] = T[0]$, $T[3] = T[1]$, $T[4] = T[2]$, $T[5] = T[3]$, pieraksta $\mathtt{b}$ | $\mathtt{abababb}$ |

  Burtus $T[4]$ un $T[5]$ kopē no pozīcijām, kas atkodētas tikai šī paša trijnieka laikā -- tāpēc kopē pa vienam. *gzip* formātā simbols aiz sakritības nav jāizvada, tāpēc pēdējo $\mathtt{b}$ izvada kā atsevišķu burtu: $(1,\mathtt{a}), (1,\mathtt{b}), (0,2,4), (1,\mathtt{b})$.

## Atsauces

* [MIT 6.851 Advanced Data Structures: Session 16 -- Strings](https://ocw.mit.edu/courses/electrical-engineering-and-computer-science/6-851-advanced-data-structures-spring-2012/lecture-videos/session-16-strings/)
* [Suffix tries (video)](https://youtu.be/hLsrPsFHPcQ)
* [CMU: Suffix Trees (prezentācija)](https://www.cs.cmu.edu/~ckingsf/bioinfo-lectures/suffixtrees.pdf)
* [Suffix Arrays (Yale, J.Aspnes)](https://www.cs.yale.edu/homes/aspnes/pinewiki/SuffixArrays.html) -- par sufiksu masīviem un Berouza-Vīlera transformāciju.
* [Suffix arrays: papildu paskaidrojumi (arXiv:1311.1762)](https://arxiv.org/pdf/1311.1762.pdf)
* E.Ukkonen. [On-line construction of suffix trees](https://doi.org/10.1007/BF01206331). *Algorithmica* 14(3), 1995.
* S.Muthukrishnan. Efficient algorithms for document retrieval problems. *SODA 2002*, 657--666.
* P.Ferragina, G.Manzini. [Opportunistic data structures with applications](https://doi.org/10.1109/SFCS.2000.892127). *FOCS 2000* -- FM indeksa oriģinālraksts.
* M.Crochemore, L.Ilie. [Computing Longest Previous Factor in linear time and applications](https://doi.org/10.1016/j.ipl.2007.10.006). *Information Processing Letters* 106(2), 2008.
* [MIT 6.854J Advanced Algorithms (1999)](https://dspace.mit.edu/bitstream/handle/1721.1/36897/6-854JFall-1999/OcwWeb/Electrical-Engineering-and-Computer-Science/6-854JAdvanced-AlgorithmsFall1999/CourseHome/index.htm)
