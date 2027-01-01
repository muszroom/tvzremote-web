# tvz remote – strona tvzremote.app

Statyczna strona aplikacji **tvz remote** (HTML + CSS, bez frameworków i bez zależności npm na produkcji). Źródło wyglądu: folder [`design/`](design/).

## Strony

Angielski jest domyślny i bez prefiksu. Pozostałe języki: `pl`, `de`, `fr`, `es`, `it`, `pt`, `nl`, `sv`, `tr`, `ru`, `uk`, `ar`, `hi`, `id`, `ms`, `th`, `vi`, `tl`.

| Adres | Plik |
| --- | --- |
| `/` | `index.html` |
| `/support` | `support/index.html` |
| `/privacy` | `privacy/index.html` |
| `/terms` | `terms/index.html` |
| `/<kod>/` | `<kod>/index.html` |
| `/<kod>/support` | `<kod>/support/index.html` |
| `/<kod>/privacy` | `<kod>/privacy/index.html` |
| `/<kod>/terms` | `<kod>/terms/index.html` |
| 404 | `404.html` |

Źródła tłumaczeń: `scripts/i18n/`. Po zmianie tekstu uruchom `python3 scripts/build-site.py`.

Logo na stronie: [`assets/logo.svg`](assets/logo.svg) (kopia [`design/brand/logo.svg`](design/brand/logo.svg)). Podmiana jednego pliku `assets/logo.svg` zmienia logo w nagłówku, na ekranie blokady w makiecie i w Open Graph po ponownym wygenerowaniu `assets/og.png`. Napis **tvz remote** to zwykły tekst (wordmark W2).

## Podgląd lokalny

```sh
python3 -m http.server 4173
```

Potem otwórz http://127.0.0.1:4173/

Obraz Open Graph (1200×630):

```sh
sh scripts/generate-og.sh
```

## Publikacja

Każdy push na `main` uruchamia workflow [`.github/workflows/pages.yml`](.github/workflows/pages.yml) i publikuje stronę na GitHub Pages. Folder `design/` zostaje w repozytorium jako źródło projektu i nie trafia na produkcję.

Plan GitHub Free publikuje Pages tylko z publicznych repozytoriów. Jednorazowo, w tej kolejności:

1. https://github.com/muszroom/tvzremote-web › **Settings › General › Danger Zone › Change repository visibility › Public**
2. **Settings › Pages › Build and deployment › Source: GitHub Actions**. Trzeba to kliknąć ręcznie: token workflow nie ma prawa włączyć Pages.
3. **Settings › Pages › Custom domain**: `tvzremote.app` › **Save**. Przy publikacji przez Actions GitHub nie czyta pliku `CNAME`, domena działa tylko z ustawień.
4. Zakładka **Actions** › **Deploy GitHub Pages** › **Run workflow** (gałąź `main`)

Albo zostaw repo prywatne i przejdź na GitHub Pro.

---

## Domena tvzremote.app – Hostinger + GitHub Pages

Poniższe kroki są dla Filipa. Adresy DNS pochodzą z aktualnej dokumentacji GitHub: [Managing a custom domain for your GitHub Pages site](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site).

Konto GitHub: `muszroom`. Domyślna domena Pages: `muszroom.github.io`. Rekord CNAME dla `www` wskazuje na `muszroom.github.io` (sama nazwa użytkownika, bez nazwy repozytorium).

GitHub zaleca najpierw dodać domenę w ustawieniach repozytorium, a dopiero potem zmieniać DNS.

### 1. Włącz GitHub Pages i wpisz domenę

1. Ustaw repozytorium jako publiczne (albo GitHub Pro) — patrz sekcja Publikacja powyżej
2. Wejdź na https://github.com/muszroom/tvzremote-web
3. **Settings › Pages**
4. **Build and deployment › Source**: wybierz **GitHub Actions**
5. **Actions › Deploy GitHub Pages › Run workflow** i poczekaj, aż zakończy się na zielono
6. W **Custom domain** wpisz `tvzremote.app` i kliknij **Save**
7. Jeśli GitHub pokaże komunikat DNS Check – na tym etapie może być jeszcze czerwony; to normalne, dopóki nie ustawisz rekordów w Hostingerze

Plik `CNAME` z wartością `tvzremote.app` jest już w repozytorium. Przy publikacji przez Actions GitHub go nie czyta, więc krok 6 jest konieczny.

### 2. Usuń w Hostingerze rekordy, które się gryzą

Zaloguj się na https://hpanel.hostinger.com

Ścieżka: **hPanel › Domeny › DNS** (w aktualnym panelu: **Domains › DNS**, potem domena `tvzremote.app` › **DNS / Nameservers** › zakładka **DNS records**).

Usuń (ikona kosza) wszystkie rekordy, które kierują stronę gdzie indziej niż GitHub Pages:

| Typ | Nazwa | Co zwykle jest domyślnie | Dlaczego usunąć |
| --- | --- | --- | --- |
| **A** | `@` | parking Hostingera albo IP hostingu Hostinger | apex ma wskazywać wyłącznie na cztery adresy GitHub Pages |
| **AAAA** | `@` | IPv6 Hostingera, jeśli jest | koliduje z AAAA GitHuba; na start wystarczą rekordy A |
| **CNAME** | `@` | czasem alias na inną domenę | na apex nie może zostać CNAME obok rekordów A |
| **ALIAS / ANAME** | `@` | jeśli Hostinger dodał alias | to samo: apex ma iść na GitHub Pages |
| **A** | `www` | IP parkingu albo hostingu | `www` ma być CNAME, a Hostinger nie trzyma A i CNAME na tej samej nazwie |
| **CNAME** | `www` | `tvzremote.app` albo parking | trzeba zastąpić celem `muszroom.github.io` |
| **CNAME** | `*` | wildcard, jeśli jest | GitHub odradza wildcard; ryzyko przejęcia subdomeny |

Zostaw rekordy poczty i weryfikacji, jeśli ich używasz: **MX**, **TXT** (SPF, DKIM, DMARC), **NS**. Nie ruszaj nameserverów, jeśli DNS ma zostać w Hostingerze.

Jeśli domena jest podpięta pod hosting WWW w Hostingerze, najpierw odłącz stronę / CDN w panelu hostingu – inaczej Hostinger może przywracać stare rekordy A.

### 3. Dodaj rekordy A dla tvzremote.app

W tym samym edytorze DNS kliknij **Add record** i dodaj **cztery** rekordy A (TTL domyślny, np. 14400):

| Typ | Nazwa | Wartość |
| --- | --- | --- |
| A | `@` | `185.199.108.153` |
| A | `@` | `185.199.109.153` |
| A | `@` | `185.199.110.153` |
| A | `@` | `185.199.111.153` |

Opcjonalnie (IPv6, GitHub też je publikuje; dodawaj razem z rekordami A, nie zamiast nich):

| Typ | Nazwa | Wartość |
| --- | --- | --- |
| AAAA | `@` | `2606:50c0:8000::153` |
| AAAA | `@` | `2606:50c0:8001::153` |
| AAAA | `@` | `2606:50c0:8002::153` |
| AAAA | `@` | `2606:50c0:8003::153` |

### 4. Dodaj CNAME dla www

| Typ | Nazwa | Wartość |
| --- | --- | --- |
| CNAME | `www` | `muszroom.github.io` |

W polu wartości wpisz samo `muszroom.github.io`, bez `https://` i bez `/tvzremote-web`.

### 5. Sprawdź DNS

Propagacja trwa od kilku minut do 24 godzin. W Terminalu:

```sh
dig tvzremote.app +noall +answer -t A
dig www.tvzremote.app +noall +answer -t CNAME
```

Oczekiwany wynik: cztery adresy `185.199.108.153` … `185.199.111.153` oraz CNAME `www` → `muszroom.github.io`.

W **Settings › Pages** przy domenie powinien pojawić się zielony DNS check.

### 6. Włącz Enforce HTTPS

1. Wróć do https://github.com/muszroom/tvzremote-web › **Settings › Pages**
2. Gdy certyfikat będzie gotowy (czasem do 24 h po poprawnym DNS), zaznacz **Enforce HTTPS**
3. Od tej chwili http://tvzremote.app i https://www.tvzremote.app przekierowują na https://tvzremote.app

Jeśli **Enforce HTTPS** jest wyszarzone, poczekaj na DNS i odśwież stronę ustawień. Nie wyłączaj Pages i nie usuwaj domeny w trakcie wystawiania certyfikatu.

## Po premierze w sklepach

Do premiery strona pokazuje App Store i Google Play jako „wkrótce”, bez linków i bez daty. Gdy aplikacja będzie w sklepie:

1. W `scripts/build-site.py` zamień `<span class="btn …">` przy `nav_download`, `cta_store`, `cta_play` i `cta_btn` na `<a class="btn …" href="…">` z adresem sklepu
2. Zmień te cztery teksty we wszystkich plikach `scripts/i18n/`
3. Gdy pojawi się App Store ID, odkomentuj w `head_common` znacznik `apple-itunes-app` i wpisz numer
4. Uruchom `python3 scripts/build-site.py`

Przy każdej zmianie polityki prywatności albo regulaminu zmień też datę w `privacy_updated` albo `terms_updated`.
