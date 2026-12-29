<!-- Autor: [CODEX] | Utworzony: 2026-08-23 -->
# Lex Machina for OpenAI Codex

Utrzymywana, nieoficjalna edycja integracyjna projektu **Lex Machina Michała Wiatraka**.
Źródło autora: https://github.com/michaleiatrak-star/Lex-Machina

Opiekun integracji: **Jacek Kurzawa (Jack BAI EMM System)**, GitHub `tittlepl-baj-jk`.
Ta edycja nie jest oficjalnym produktem autora, OpenAI ani Anthropic.

## Aktualizacja aplikacji Lex Machina - listopad 2026

Autor rozwija także osobną aplikację desktopową. Według informacji autora
wydania z przełomu października i listopada przynoszą szybszy OCR, możliwość
wykorzystania karty graficznej, transkrypcję mowy i odczyt zaszyfrowanych
plików. Autor podał wynik z własnego komputera: 137 s/stronę przed zmianą
i 3,1 s/stronę po zmianie; wynik zależy od sprzętu i dokumentu.

W historii zmian do wersji 0.1.69 opisano także m.in. stały proces OCR,
transkrypcję z rozmówcami i edytorem protokołu oraz kategorie plików w sprawie.
Są to funkcje aplikacji autora, a nie zmiany pakietu skilli Codex w tym repozytorium.
Wydanie autora: https://github.com/michaleiatrak-star/Lex-machina-aplikacja/releases/tag/v0.1.69

Instalator aplikacji pobiera brakujące składniki przez internet. Opis wydania
zastrzega, że instalacja aktualizacji aplikacji z jej wnętrza jest obecnie
wyłączona do czasu skonfigurowania produkcyjnego podpisu Authenticode. Nasz
pakiet skilli Codex ma osobną procedurę aktualizacji opisaną poniżej.

## Dlaczego ta edycja pozostaje utrzymywana

Oficjalne skille już działają z Codex: test wykrywania przez `codex-cli
0.164.0-alpha.11.1` potwierdził 32/32 bez błędów. `agents/openai.yaml` nie jest
certyfikatem zgodności. Pomocniczy `quick_validate.py` ma bardziej restrykcyjny
schemat niż rzeczywisty loader; jego odrzucenie dodatkowych pól YAML nie oznacza,
że Codex nie obsługuje oficjalnych skilli.

Własna edycja zachowuje przydatne dodatki techniczne:

- jawne rozwiązywanie ścieżek skilli i artefaktów w Codex na Windows;
- poprawny UTF-8 w podprocesach pełnej suity regresyjnej;
- wyłączenie bezpośredniego wywołania API AI z kreatora HTML; ręczne wypełnianie pozostaje;
- syntetyczne identyfikatory w przykładach testowych konektora KRS;
- odtwarzalną budowę, manifest integralności i osobną kontrolę źródła autora;
- lokalny proces EMM z lockiem, backupem i kontrolowaną instalacją (EMM nie jest wymagany do używania skilli).

Nie deklarujemy dodatkowej wiedzy prawnej ani większej trafności analiz.
Metodologia i treść skilli pochodzą z oficjalnego źródła. Pełna lista różnic:
[CODEX-DIFFERENCES.md](CODEX-DIFFERENCES.md).
Wyniki testów oraz ich ograniczenia: [VALIDATION.md](VALIDATION.md).

## Źródło i wydanie

- wydanie integracji: `v0.11.0-codex`;
- kanał: oficjalny rozwojowy `Wersja rozwojowa rozpakowana`;
- przypięty commit autora: `34d87650cbe58f319492b6c99146f149b7c06f08`;
- router: `3.91`; oryginalny frontmatter pozostaje zachowany;
- 33 aktywne skille, w tym nowy pakiet modułów prawa polskiego; pakiet Rwandy zachowany w katalogu jurysdykcji. Dokładne wersje i hashe w `manifest.json`.

Zmiana commitu `main` u autora nie musi oznaczać zmiany stabilnego pakietu.
Kontrola porównuje Git tree wybranego katalogu źródłowego, a nie tylko tagi portu.
Kanał rozwojowy został wybrany przez użytkownika; nie jest mieszany ze stabilnym.

## Instalacja

1. Pobierz oznaczone wydanie tego repozytorium.
2. Uruchom `python scripts/validate_port.py` i wymagaj `pass: true`.
3. Zrób backup istniejących skilli o tych samych nazwach.
4. Skopiuj całe 32 katalogi z `skills/` do `.agents/skills/` swojego projektu.
5. Otwórz nową sesję Codex. Zachowaj jedną aktywną kopię każdego skilla.

Dla każdej sprawy prawnej wczytuj najpierw `prawny-router-v3/SKILL.md`.
Nie używaj instrukcji instalacji pluginów Claude jako komend Codex.
Możesz też użyć bezpośrednio oficjalnego pakietu autora, jeśli nie potrzebujesz
opisanych dodatków tej edycji.

## Sprawdzanie aktualności u autora

```text
python scripts/check_upstream.py --manifest manifest.json --channel development
```

`source_update_available` dotyczy wybranego pakietu autora. Polecenie pobiera
publiczne źródło do katalogu tymczasowego i nie zmienia aktywnej instalacji.
Nie wykonujemy samoczynnej instalacji ani publikacji w tle.

## Odtworzenie edycji ze źródła

Potrzebne: Git, Python i PyYAML (`requirements-build.txt`).
Checkout autora musi być czysty i przypięty do sprawdzonego commitu.

```text
python scripts/build_port.py --checkout PATH_TO_OFFICIAL_CHECKOUT --output NEW_CANDIDATE --channel development --date 2026-12-12
python NEW_CANDIDATE/scripts/validate_port.py
```

Generator nie modyfikuje checkoutu autora i odmawia nadpisania istniejącego
kandydata. Każda aktualizacja wymaga ponownego testu różnic oraz walidacji.
Nie wystarczy sprawdzić, że tag naszej edycji jest najnowszy.

## Licencja i granice

GNU GPL version 3, `SPDX-License-Identifier: GPL-3.0-only`. Pełny tekst: [LICENSE](LICENSE).
Autorstwo: [AUTHORS.md](AUTHORS.md), pochodzenie: [UPSTREAM.md](UPSTREAM.md).
Lex Machina wspiera pracę ze źródłami i nie zastępuje profesjonalnej pomocy prawnej.
Walidacja techniczna nie potwierdza aktualności każdego przepisu ani jakości każdej analizy.
