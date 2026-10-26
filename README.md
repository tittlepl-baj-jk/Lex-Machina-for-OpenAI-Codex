<!-- Autor: [CODEX] | Utworzony: 2026-08-23 -->
# Lex Machina for OpenAI Codex

Utrzymywana, nieoficjalna edycja integracyjna projektu **Lex Machina Michała Wiatraka**.
Źródło autora: https://github.com/michaleiatrak-star/Lex-Machina

Opiekun integracji: **Jacek Kurzawa (Jack BAI EMM System)**, GitHub `tittlepl-baj-jk`.
Ta edycja nie jest oficjalnym produktem autora, OpenAI ani Anthropic.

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

- wydanie integracji: `v0.8.0-codex`;
- kanał domyślny: oficjalny stabilny `Wersja stabilna rozpakowana 07.10.2026`;
- przypięty commit autora: `01fbd85b2ec810b39de22483838878b19c2433f7`;
- router stabilny: `3.67`; oryginalny frontmatter pozostaje zachowany;
- 32 aktywne skille; dokładne wersje i hashe w `manifest.json`.

Zmiana commitu `main` u autora nie musi oznaczać zmiany stabilnego pakietu.
Kontrola porównuje Git tree wybranego katalogu źródłowego, a nie tylko tagi portu.
Kanał rozwojowy można wybrać jawnie; nie jest mieszany ze stabilnym.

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
python scripts/check_upstream.py --manifest manifest.json --channel stable
```

`source_update_available` dotyczy wybranego pakietu autora. Polecenie pobiera
publiczne źródło do katalogu tymczasowego i nie zmienia aktywnej instalacji.
Nie wykonujemy samoczynnej instalacji ani publikacji w tle.

## Odtworzenie edycji ze źródła

Potrzebne: Git, Python i PyYAML (`requirements-build.txt`).
Checkout autora musi być czysty i przypięty do sprawdzonego commitu.

```text
python scripts/build_port.py --checkout PATH_TO_OFFICIAL_CHECKOUT --output NEW_CANDIDATE --channel stable --date 2026-10-26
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
