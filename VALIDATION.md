# Walidacja edycji 0.8.0
<!-- Autor: [CODEX] | Utworzony: 2026-10-26 -->

Źródło autora: `01fbd85b2ec810b39de22483838878b19c2433f7`, stabilny katalog
`Wersja stabilna rozpakowana 07.10.2026`, Git tree `8d22905837eeec701c1ece4897e090b5df1241b1`.

| Kontrola | Wynik i zakres |
|---|---|
| Oficjalne skille w Codex 0.164.0-alpha.11.1 | 32/32 wykryte; 0/32 poprawnie odczytanych dodatkowych metadanych UI z powodu products: api |
| Ta edycja w tym samym Codex | 32/32 wykryte, 32/32 metadanych UI, bez błędów skilli |
| Natywny fs/readFile | Router, adapter autora, skill świadka i adapter edycji zgodne bajtowo z izolowaną instalacją |
| GPT 6.1 - scenariusz fikcyjny | Poprawnie rozpoznany router 3.67 i PRIMARY przesluchanie-swiadkow-v2-min90 z zasobów odczytanych przez klienta |
| Kontrakty integracji | 6/6 PASS: zachowanie YAML, wersje/metadane, widget, prywatność fikstury, pozytywny i negatywny test rejestracji Windows |
| T21 | 32 skille, zero rozjazdów sum kontrolnych |
| Pełna odziedziczona suita | PASS STRUKTURALNY; T4 i T5 pozostają ręczne, zgodnie z oryginalnym kontraktem |
| T38 | PASS na oryginalnym skrypcie; metadane porównawcze generowane z oryginalnego YAML |
| Publikacyjny validate_port.py | 32 skille, zero błędów manifestu, licencji i skanu publikacyjnego |
| Kontrola aktualizacji | Stary lock sygnalizuje zmianę źródła; nowy manifest jest zgodny z przypiętym katalogiem autora |

Pierwszy test modelowy z odczytem przez shell został zablokowany przez politykę
uruchamiania powłoki w sesji CLI. Nie jest zaliczony. Końcowy test odczytu użył
natywnego fs/readFile; model otrzymał odczytane publiczne zasoby i wykonał tylko
routing, bez używania shell. Nie jest to pełny test samodzielnej analizy akt.

Próba wykonania opcjonalnego przykładu konektora KRS zatrzymała się na braku
`@modelcontextprotocol/sdk` w środowisku przykładu. Nie instalowano konektora.
Syntetyczne identyfikatory i zachowanie funkcji ręcznych są sprawdzone testami
pakietu, ale nie deklarujemy pełnego uruchomienia wszystkich przykładów MCP.

Nie wykonano nowego benchmarku prawnego K1-K5 ani ręcznych T4/T5. Wyniki powyżej
potwierdzają integrację techniczną, nie aktualność każdego przepisu lub przewagę
merytoryczną nad oficjalną wersją. Zachowano pełne lokalne logi i wcześniejszą instalację.
