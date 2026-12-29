# Integracja Lex Machina z Codex
<!-- Autor: [CODEX] | Utworzony: 2026-10-26 -->

Uzupełnienie techniczne oficjalnego UNIVERSAL-RUNTIME-ADAPTER.md. Metodologia,
routing i bramki merytoryczne pozostają takie jak w przypiętej wersji autora.

## Rozwiązywanie zasobów

Katalogiem skilli jest katalog nadrzędny tego `shared`. Dla logicznego
`<skill>/PLIK` odczytaj `<katalog skilli>/<skill>/PLIK`. Historyczne ścieżki
`/mnt/skills/user/` i `/mnt/skills/plugins/` są adresami logicznymi; nie wykonuj
odziedziczonych poleceń bash szukających tych katalogów na Windows.
W Codex preferuj ścieżkę skilla z katalogu dostępnych skilli. Używaj jednej
kopii każdego skilla w sesji. Wersję odczytuj z oryginalnego YAML w SKILL.md.
Nie odczytuj starego CODEX-SOURCE-FRONTMATTER.yaml: ta edycja zachowuje źródłowe
metadane bez przepisywania i nie wymaga hotfixu T38.

`view JUR:<klucz>` rozwiąż według aktywnej jurysdykcji przez jej plik
`JURYSDYKCJA.md`, jak opisuje UNIVERSAL-RUNTIME-ADAPTER.md §1B. Polska:
`prawo-polskie-v2/JURYSDYKCJA.md`; moduły mogą należeć także do
`prawo-polskie-moduly-v1`. Pakiety innych krajów znajdują się pod
`jurysdykcje/<kraj>/`; nie zastępuj brakującego modułu prawem innego kraju.

## Operacje i artefakty

`view` oznacza świeży odczyt pliku; web_search/web_fetch odpowiadają narzędziom
internetowym hosta. show_widget wykorzystuje dostępny widok lub raport tekstowy.
create_file i present_files korzystają z dostępnych narzędzi i klikalnych ścieżek.
Historyczny skill `/mnt/skills/public/docx/SKILL.md` zastępuje dostępny w Codex
skill dokumentów. Brak narzędzia nie zwalnia z walidacji merytorycznej.

## Kreator HTML

Bezpośrednie wywołanie zewnętrznego API AI przez widget jest wyłączone w tej
edycji. Wypełnienie ręczne i analiza przez bieżącą sesję Codex pozostają dostępne.
Nie dodawaj klucza API ani transmisji akt do widgetu. Reguły prywatności autora
oraz jawna decyzja użytkownika dla konkretnej transmisji pozostają obowiązujące.
