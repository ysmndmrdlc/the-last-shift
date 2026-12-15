# Çalışma notları: orijinal proje ile basit sürüm arasındaki farklar

Oyun aynı: hikâye, karakterler, bulmacalar ve sonlar değişmedi. Sadece **yazılış şekli** değişti. Derste görmediğimiz her şey, derste gördüğümüz bir karşılıkla değiştirildi.

## Klasör yapısı

| Orijinal | Basit sürüm | Neden |
|---|---|---|
| `engine/`, `content/`, `systems/`, `security/` klasörleri ve `__init__.py` | Hepsi tek klasörde | Paket (package) yapısı derste yok. Mod 7'de `import dosya_adi` gördük. |
| `from engine.state import GameState` | `from state import GameState` | Aynı şey, klasörsüz. |
| `tests/`, `.github/` | Kaldırıldı | unittest ve GitHub Actions ders konusu değil. |
| `web/` | Duruyor | Sadece sitenin çalışması için. JavaScript; oyunun kendisi değil. Python dosyalarını tarayıcıda çalıştırıyor. |

## Kayıt dosyası: save_load.py

Orijinalde kayıt `savegame.json` dosyasına JSON olarak yazılıyordu. JSON'un adı derste geçti ama nasıl kullanıldığı gösterilmedi. Artık hocanın `loading_saving_gameFile.py` örneğindeki gibi **her değer ayrı bir satırda**, `savegame.txt` dosyasında:

```
server_room           ← location
terminal              ← path
35                    ← minutes
100                   ← health
...
HASH 3f9a...          ← üstteki bütün satırların hash'i
```

| Orijinal | Basit sürüm | Derste nerede |
|---|---|---|
| `json.dumps(vars(state))` | Her değeri `str()` ile metne çevirip listeye koymak, sonra `"\n".join(lines)` | `str`, liste ve `join` (Mod 3), hocanın örneği |
| `vars(state).update(json.loads(...))` | Satırları tek tek okuyup `int()` ile sayıya çevirmek | Hocanın örneği: `int(file.readline().strip())` |
| Listeler JSON içinde | `join_list()`: `["a", "b"]` → `"a,b"`; `split_list()`: `"a,b"` → `["a", "b"]` | Hocanın örneği: `",".join(inventory)` ve `split(",")` |
| `path.write_text()` / `path.read_text()` | `with open(filename, "w")` / `with open(filename, "r")` | Dosyalar (Mod 8) |
| `except (ValueError, KeyError, TypeError, AttributeError):` | Satır sayısını `len(lines) != 17` ile kontrol etmek, sayılar için tek `except ValueError:` | Koşullar (Mod 4), Exceptions (Mod 10) |
| `return None, "SAVE_TAMPERED"` | `return GameState(), "SAVE_TAMPERED"`. Çağıran taraf `if reason == "OK":` diye bakıyor. | Fonksiyondan birden fazla değer döndürmek (Mod 6) |

## security.py

| Orijinal | Basit sürüm | Derste nerede |
|---|---|---|
| `import hmac` + `hmac.new(key, text, sha256)` | `hashlib.sha256((SECRET + text).encode())` | Cybersecurity slaytı: `hashlib.sha256(...).hexdigest()` |
| `secrets.token_hex(32)` ile rastgele anahtar ve `.game_key` dosyası | Kodun içinde sabit bir kelime: `SECRET = "hollow-creek-1961"` | Değişken ve string birleştirme (Mod 2–3) |
| `"".join(ch for ch in text if ch.isprintable())` | `for` döngüsüyle harf harf kontrol | Döngüler (Mod 5) |
| `1 <= number <= highest` | `if number < 1 or number > highest` | Koşullar (Mod 4) |
| Geçersiz girişte `return None` | Geçersiz girişte `return 0`, çağıran taraf `if number > 0:` diye bakıyor | Koşullar (Mod 4) |
| `row.rpartition(" \| ")[::2]` | `row.strip().split(" \| ")` | String metodları, hocanın örnek kodu |
| `def write(self, event, *details)` | `def write(self, event, details="")` | Varsayılan argüman (Mod 6) |
| `from datetime import datetime` ve `datetime.now().strftime(...)` | `import datetime` ve `str(datetime.datetime.now())[:19]` | Mod 6'daki örnekle aynı yazım, slicing (Mod 3) |
| `happened()` satırın herhangi bir yerinde metni arıyordu | Satırı `split(" - ")` ile parçalara ayırıp olay adını tam karşılaştırıyor | Aşağıda "Düzeltilen hatalar" |

**`.encode()` neden duruyor:** SHA-256 metinle değil baytlarla çalışır. Slayttaki örnekte dosya `"rb"` ile okunduğu için zaten bayt geliyor. Bizim elimizde ise metin var, `.encode()` o metni bayta çeviriyor. Bunun derste gördüğümüz başka bir yolu yok. Hoca sorarsa: "`sha256` bayt istiyor, `.encode()` string'i bayta çeviriyor."

**Güvenlik notu:** Orijinaldeki `hmac` daha güvenli, çünkü anahtar ayrı bir dosyada ve rastgele. Basit sürümde gizli kelime kodun içinde yazılı. Kodu okuyan biri onu görüp hash'i yeniden hesaplayabilir. Ders projesi için yeterli; gerçek bir programda bunun için `hmac` kullanılır.

## state.py

| Orijinal | Basit sürüm |
|---|---|
| `min(TOTAL_MINUTES, self.minutes + minutes)` | Toplama, sonra `if` ile sınır kontrolü |
| `f"{...:02d}"` biçimlendirme | `if minute < 10:` ile başa "0" ekleme |
| `random.Random(f"{seed}-{puzzle}")`: tohumlu rastgele sayı | Bulmaca cevapları ilk seferde seçilip state'e yazılıyor (`self.password`, `self.cipher_word` ...) ve kayıtla birlikte saklanıyor |

## challenges.py

| Orijinal | Basit sürüm |
|---|---|
| `True`, `False` ya da `None` döndürmek | `"solved"`, `"failed"` ya da `"left"` döndürmek: okuması daha kolay |
| `rng.sample(...)`, `rng.shuffle(...)` | Kendi yazdığımız `mix()` fonksiyonu: `random.choice` ile tek tek seçip yeni listeye ekler |
| `chr((ord(ch) - 65 + shift) % 26 + 65)` | `letter_position()` ile harfin alfabedeki sırasını döngüyle bulup kaydırma |
| `answer.upper()` | `answer.lower()` ve cevabı da `.lower()` ile karşılaştırma |
| `sorted({address for address, _ in logins})` | Döngüyle, tekrar etmeyen adresleri listeye ekleme |
| `(adres, sonuç)` tuple'ları | `"10.0.4.12/FAILED"` gibi tek string, `split("/")` ile ayrılıyor (kayıt dosyasına yazmak kolay olsun diye) |
| `answer.startswith("hash ")` | `answer[:5] == "hash "` (slicing) |
| `answer.isdecimal()` ve `-int(answer)` | `answer.isdigit()` (hocanın örnek kodunda var), `int()` için `try/except ValueError`, geri kaydırmak için `26 - shift` |
| `for turns_left in range(6, 0, -1)` | `while turns_left > 0:` ve her turda `- 1` |
| `CHALLENGES = {"phishing": phishing, ...}`: fonksiyonları sözlükte tutmak | `start_challenge(name, game)`: `if/elif` ile doğru fonksiyonu çağırma |

## game_engine.py, npcs.py, main.py

| Orijinal | Basit sürüm |
|---|---|
| `class EndGame(Exception)` ve `raise EndGame(...)` ile oyundan çıkmak | `self.ending` değişkeni. Oyun bitince sonun adı buraya yazılıyor, `while self.ending == "":` döngüsü de duruyor. |
| `q` her yerde kaydedip çıkıyordu | `q` sadece oda menüsünde çalışıyor. Bulmacanın ortasında çıkmak için exception gerekiyordu. |
| `if self.state is None:` | `if not self.playing:` (True/False değişkeni) |
| `except (KeyboardInterrupt, EOFError):` ve `except OSError` | Kaldırıldı. Ctrl+C'ye basınca Python kendi hata mesajını gösterip kapanır. |
| `shortcuts = {"i": self.show_inventory, ...}` | `if letter == "i": ... elif letter == "m": ...` |
| `[c for c in scene["choices"] if ...]` | Normal `for` döngüsü ve `continue` |
| `choice.get(...)` ve `"once" in choice` karışık | Hep `choice.get("once", "")`: anahtar yoksa `""` ya da `0` verir. `.get()` derste var, `in` ile sözlük anahtarına bakmak yok. |
| `for flag in EPILOGUE:` ve `len(ENDINGS)` | `for flag, extra in EPILOGUE.items():` ve döngüde sayarak toplam |
| `def ask(self, prompt, options=())` | `def ask(self, prompt, options)`: liste her seferinde açıkça veriliyor |
| `print()` | `print("")` (Mod 5'teki gibi) |
| `Game(audit, ...).main_menu()` | `game = Game(audit)` ve `game.main_menu()` |
| `divmod(x, 60)` | `x // 60` ve `x % 60` |
| `NPCS[choice["npc"]](self)` | `talk_to(name, game)`: `if/elif` |
| `missing = [proof for proof, found in needed.items() if not found]` | `if/elif` ile eksik olan ilk kanıtı bulma |
| `enumerate(options, start=1)` | `enumerate(options)` ve `number + 1` |

## Uzun metinler

Orijinalde uzun yazılar parantez içinde yan yana yazılmış string'lerle bölünüyordu: `("abc " "def")`. Python bunları kendiliğinden birleştirir ama bu derste gösterilmedi. Artık hepsi `+` ile birleştiriliyor: `("abc " + "def")`.

## ui.py

Renkler (`\033[31m` gibi ANSI kodları), `textwrap`, `sys.stdout.isatty()` ve `time.sleep` kaldırıldı. Artık sadece `print()` var. `say()` her paragrafı harf harf dolaşıp satır sonlarını boşluğa çeviriyor; satırları ekran (terminal ya da tarayıcı) kendisi kaydırıyor.

## Düzeltilen hatalar

İkinci bir kontrolde bulunan hatalar. Hepsi derste olan yapılarla düzeltildi.

| Hata | Düzeltme |
|---|---|
| Kasada `²` yazınca oyun çöküyordu: `isdigit()` "sayı" diyor ama `int()` çeviremiyor | `int()` artık `try/except ValueError` içinde; 1–25 dışındaki sayılar için "Type a number from 1 to 25." |
| Menüye `x - GAME_END - Ending=witness` yazan biri sahte bir sonu "bulunmuş" saydırabiliyordu | `happened()` olay adını satırın ikinci parçasıyla tam karşılaştırıyor. Oyuncunun yazdıkları hep `INPUT_INVALID` olarak kaydedildiği için sayılmıyor. |
| Pike'tan kaçınca oyuncu tünelde kalıyordu | Kaçınca türbin salonuna dönüyor |
| Log bulmacasında saldırgan her zaman son satırdaydı | Son iki başarılı giriş rastgele sırada |
| `hash` tek başına yazılınca yanlış şifre sayılıp ceza veriliyordu | "Type a word after hash" uyarısı |
| Vanalar 06:00'dan sonra çözülse bile kazanılıyordu | Çözdükten sonra süre kontrol ediliyor |
| Rosa levyeyi ikinci kez veriyordu | Zaten varsa vermiyor |
| Okafor'a kullanılan ilk yardım çantası log'a yazılmıyordu | `ITEM_USED` olarak yazılıyor |
| Devam edince odanın açıklaması görünmüyordu | Yüklerken mevcut oda "ziyaret edildi" listesinden çıkarılıyor |

**Bilerek bırakılanlar:** Ctrl+C ya da Ctrl+D hata mesajıyla kapatıyor (yakalamak için derste olmayan hata türleri gerekir). Gizli kelime kodda yazılı. `audit_log.txt` dosyasının son satırları silinirse fark edilmiyor.

## Kendini test et

Bu sorulara kendi cümlelerinle cevap verebiliyorsan projeyi anlamışsın demektir:

1. `save_game` kayıt dosyasına neler yazıyor? Son satırdaki `HASH` neden var?
2. Biri `savegame.txt` içinde sağlık satırındaki `100` değerini `999` yaparsa `load_game` bunu nasıl anlar?
3. `audit_log.txt` dosyasında her satırın sonundaki 16 karakter ne? Neden bir önceki satırın hash'i de hesaba katılıyor?
4. `parse_choice("abc", 5)` ne döndürür, neden çökmez?
5. Bulmaca cevapları neden state'te saklanıyor? Saklanmasaydı kaydedip geri yükleyince ne olurdu?
6. `caesar("ABC", 3)` ne döndürür? `caesar("XYZ", 3)` peki? `% 26` ne işe yarıyor?
7. Oyuncunun sağlığı bulmacanın ortasında 0 olursa oyun nasıl bitiyor? (`check_limits` ve `self.ending`'e bak.)
