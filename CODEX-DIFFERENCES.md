# Różnice edycji Codex wobec oficjalnej wersji
<!-- Autor: [CODEX] | Utworzony: 2026-10-26 -->

Źródło: `34d87650cbe58f319492b6c99146f149b7c06f08`, katalog
`Wersja rozwojowa rozpakowana`. Integracja nie jest rozszerzeniem
metodologii prawnej autora. Generator `scripts/build_port.py` zapisuje każdą
adaptację w `manifest.json` -> `changes`.

| Element | Stan oficjalny | Decyzja w tej edycji |
|---|---|---|
| Wykrywanie w Codex | 32/32, bez błędów rzeczywistego loadera | Zachować źródłowy YAML; usunąć dawną normalizację |
| openai.yaml | Wartość products: api ignorowana przez aktualny Codex | Usunąć nieobsługiwaną wartość, zachować pozostałe metadane |
| T38 | Stable nie zawiera plugin.json; test go wymaga | Wygenerować metadane porównawcze z oryginalnego YAML; nie podmieniać skryptu T38 |
| Ścieżki | Wspólny adapter, historyczne przykłady bash/Claude | Mały adapter lokalizacji Codex/Windows; zachować źródłowe adresy logiczne |
| Jurysdykcje | Klucze `JUR:` oraz wydzielony pakiet modułów PL i pakiet Rwandy | Zachować pakiety, rozwiązywać klucze według aktywnej jurysdykcji |
| Testy Windows | Podprocesy bez jawnego UTF-8 | Dodać UTF-8 i wyłączyć tworzenie cache Pythona |
| Testy ścieżek Windows | T22/T43/T44 porównują backslash z rejestrem zawierającym slash | Normalizować separator przed porównaniem; nie dodawać wyjątków ani nie wyłączać testów |
| Kontrola treści Windows | Klucze rejestru używają slash, a `Path` na Windows może zwrócić backslash | Normalizować ścieżki zapisu i odczytu rejestru, aby kontrola otwartych znalezisk ich nie pomijała |
| Kreator HTML | Bieżący autoFill działa lokalnie | Zachowano lokalny mechanizm i sprawdzono brak bezpośredniego wywołania API Anthropic |
| Testowe odpisy KRS | Ekstrakty rejestru zawierają jawne identyfikatory w wolnym tekście | Zastąpić syntetycznymi wartościami o błędnej sumie kontrolnej, zachowując test maskowania |
| Aktualizacja | Oficjalne źródło i dwa kanały | Porównywać katalog źródłowy autora; osobno sprawdzać wydanie integracji |
| EMM | Nie jest częścią upstream | Zachować lokalnie; nie dołączać spraw ani prywatnych plików do wydania |

Nie zachowujemy hotfixu T38 z 0.7.2, bo rozwiązywał problem wprowadzony przez
nasze wcześniejsze uproszczenie YAML. Nie przenosimy starych poprawek liczników
ani rejestracji modułów, jeżeli obecne źródło już je naprawiło.

Test `quick_validate.py` odrzuca dodatkowe pola frontmatteru w 32/32 oficjalnych
skillach. W tej edycji nie obchodzimy tego wyniku etykietą PASS: podstawą
kompatybilności jest test rzeczywistego loadera Codex. Regresja, metadane i
integralność plików są sprawdzane oddzielnie.
