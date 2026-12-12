<!-- Autor: [CODEX] | Utworzony: 2026-08-23 -->

# Upstream i synchronizacja


## Źródło pierwotne

- Projekt: **Lex Machina**
- Autor: **Michał Wiatrak**
- Repozytorium: <https://github.com/michaleiatrak-star/Lex-Machina>
- Bazowa gałąź: `main`
- Ostatni zsynchronizowany commit:
  `211b61797f96137701dc0941ca403771dcf4e4c6`
- Drzewo źródłowe: `Wersja rozwojowa rozpakowana`
- Git tree źródła: `1db078b3627127f309ab9474efef1dfd0bdbbcd7`
- Data synchronizacji pełnego drzewa: 2026-12-12
- Data utworzenia portu: 2026-08-23

## Konfiguracja Git

```powershell
git remote add upstream https://github.com/michaleiatrak-star/Lex-Machina.git
git fetch upstream
```

`origin` powinien wskazywać repozytorium portu, a `upstream` repozytorium
Michała Wiatraka. Port nie powinien wykonywać automatycznego push do upstream.

## Procedura aktualizacji

1. Pobierz zmiany przez `git fetch upstream`.
2. Porównaj nowy upstream z commitem zapisanym powyżej.
3. Sklasyfikuj zmiany jako:
   - wspólna metodologia i treść prawna;
   - element specyficzny dla Claude/Cowork;
   - element wymagający odpowiednika Codex;
   - zmiana nieprzenoszona do portu wraz z uzasadnieniem.
4. Przenieś właściwe zmiany na osobnej gałęzi `codex/upstream-sync-*`.
5. Zachowaj oryginalne informacje o autorstwie i licencji.
6. Zaktualizuj `CHANGELOG.md`, `manifest.json` i commit w tym pliku.
7. Wykonaj walidację statyczną i testy K1-K5 na danych fikcyjnych.
8. Zastosuj `RELEASE_CHECKLIST.md` przed utworzeniem wydania.

Od 0.8.0 kroki 3-6 realizuje odtwarzalny `scripts/build_port.py`, a listę
adaptacji zapisuje manifest. `scripts/check_upstream.py` sprawdza bieżący
katalog źródłowy u autora. Brak nowego tagu portu nie dowodzi aktualności źródła.
Wydanie 0.10.0 używa kanału rozwojowego, wybranego przez użytkownika.

## Konwencja commitów

```text
upstream-sync: zmiany przejęte z Lex Machina
codex-port: adaptacja dla OpenAI Codex
feature: nowa funkcja portu
fix: poprawka portu
docs: dokumentacja i informacje licencyjne
```

Commit przenoszący cudzą zmianę powinien wskazywać autora lub źródłowy commit,
jeżeli jest to technicznie możliwe. Nie należy przepisywać historii tak, aby
zmiana upstream wyglądała jak samodzielnie stworzona w porcie.
