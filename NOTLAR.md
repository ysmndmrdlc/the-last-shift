# Çalışma notları: orijinal proje ile basit sürüm arasındaki farklar

Oyun aynı: hikâye, karakterler, bulmacalar ve sonlar değişmedi. Sadece **yazılış şekli** değişti. Derste görmediğimiz her şey, derste gördüğümüz bir karşılıkla değiştirildi.

## Klasör yapısı

| Orijinal | Basit sürüm | Neden |
|---|---|---|
| `engine/`, `content/`, `systems/`, `security/` klasörleri ve `__init__.py` | Hepsi tek klasörde | Paket (package) yapısı derste yok. Mod 7'de `import dosya_adi` gördük. |
| `from engine.state import GameState` | `from state import GameState` | Aynı şey, klasörsüz. |
| `tests/`, `.github/`, `web/` | Kaldırıldı | unittest, GitHub Actions ve JavaScript ders konusu değil. |

## security.py

| Orijinal | Basit sürüm | Derste nerede |
|---|---|---|
| `import hmac` + `hmac.new(key, text, sha256)` | `hashlib.sha256((SECRET + text).encode())` | Cybersecurity slaytı: `hashlib.sha256(...).hexdigest()` |
| `secrets.token_hex(32)` ile rastgele anahtar ve `.game_key` dosyası | Kodun içinde sabit bir kelime: `SECRET = "hollow-creek-1961"` | Değişken ve string birleştirme (Mod 2–3) |
| `"".join(ch for ch in text if ch.isprintable())` | `for` döngüsüyle harf harf kontrol | Döngüler (Mod 5) |
| `1 <= number <= highest` | `if number < 1 or number > highest` | Koşullar (Mod 4) |
| `row.rpartition(" \| ")[::2]` | `row.strip().split(" \| ")` | String metodları, hocanın örnek kodu |
| `def write(self, event, *details)` | `def write(self, event, details="")` | Varsayılan argüman (Mod 6) |
| `datetime.now().strftime(...)` | `str(datetime.now())[:19]` | datetime (Mod 7), slicing (Mod 3) |
| `path.read_text()` / `path.exists()` | `with open(...)` / `os.path.exists()` | Dosyalar (Mod 8) |

**Not:** Orijinaldeki `hmac` daha güvenli, çünkü anahtar ayrı bir dosyada ve rastgele. Basit sürümde gizli kelime kodun içinde yazılı. Kodu okuyan biri onu görüp hash'i yeniden hesaplayabilir. Ders projesi için yeterli; gerçek bir programda bunun için `hmac` kullanılır.

## save_load.py

| Orijinal | Basit sürüm | Derste nerede |
|---|---|---|
| `vars(state)` | `state.to_dict()`: değerleri tek tek dictionary'e yazan bir metod | Class ve metodlar (Mod 9), dictionary (Mod 3) |
| `vars(state).update(...)` | `state_from_dict(data)`: değerleri tek tek geri koyan fonksiyon | Fonksiyonlar (Mod 6) |
| `path.write_text(json.dumps(...))` | `with open(filename, "w") as file: json.dump(save, file)` | Dosyalar (Mod 8), json (Mod 7) |
| `except (ValueError, KeyError, TypeError, AttributeError):` | Her hata için ayrı `except ValueError:`, `except KeyError:` ... | Exceptions (Mod 10) |

## state.py

| Orijinal | Basit sürüm |
|---|---|
| `min(TOTAL_MINUTES, self.minutes + minutes)` | Toplama, sonra `if` ile sınır kontrolü |
| `f"{...:02d}"` biçimlendirme | `if minute < 10:` ile başa "0" ekleme |
| `random.Random(f"{seed}-{puzzle}")`: tohumlu rastgele sayı | `self.puzzles` sözlüğü: bulmacanın cevabı ilk seferde seçilir ve kayıtla birlikte saklanır |

## challenges.py

| Orijinal | Basit sürüm |
|---|---|
| `rng.sample(...)`, `rng.shuffle(...)` | Kendi yazdığımız `mix()` fonksiyonu: `random.choice` ile tek tek seçip yeni listeye ekler |
| `chr((ord(ch) - 65 + shift) % 26 + 65)` | `ALPHABET.index(letter)` ile harfin sırasını bulup kaydırma |
| `sorted({address for address, _ in logins})` | Döngüyle, tekrar etmeyen adresleri listeye ekleme |
| `answer.startswith("hash ")` | `answer[:5] == "hash "` (slicing) |
| `answer.isdecimal()` | `answer.isdigit()` (hocanın örnek kodunda var) |
| `for turns_left in range(6, 0, -1)` | `while turns_left > 0:` ve her turda `- 1` |
| `CHALLENGES = {"phishing": phishing, ...}`: fonksiyonları sözlükte tutmak | `start_challenge(name, game)`: `if/elif` ile doğru fonksiyonu çağırma |

## game_engine.py ve npcs.py

| Orijinal | Basit sürüm |
|---|---|
| `shortcuts = {"i": self.show_inventory, ...}` | `if letter == "i": ... elif letter == "m": ...` |
| `[c for c in scene["choices"] if ...]` | Normal `for` döngüsü ve `continue` |
| `choice.get("minutes", 0)` | `if "minutes" in choice:` |
| `divmod(x, 60)` | `x // 60` ve `x % 60` |
| `NPCS[choice["npc"]](self)` | `talk_to(name, game)`: `if/elif` |
| `missing = [proof for proof, found in needed.items() if not found]` | `if/elif` ile eksik olan ilk kanıtı bulma |
| `enumerate(options, start=1)` | `enumerate(options)` ve `number + 1` |

## ui.py

Renkler (`\033[31m` gibi ANSI kodları), `textwrap`, `sys.stdout.isatty()` ve `time.sleep` kaldırıldı. Artık sadece `print()` var.

## Kendini test et

Bu sorulara kendi cümlelerinle cevap verebiliyorsan projeyi anlamışsın demektir:

1. `save_game` kayıt dosyasına hangi iki şeyi yazıyor? Neden ikisini birden?
2. Biri `savegame.json` içinde `"health": 100` değerini `999` yaparsa `load_game` bunu nasıl anlar?
3. `audit_log.txt` dosyasında her satırın sonundaki 16 karakter ne? Neden bir önceki satırın hash'i de hesaba katılıyor?
4. `parse_choice("abc", 5)` ne döndürür, neden çökmez?
5. Bulmaca cevapları neden `state.puzzles` içinde saklanıyor? Saklanmasaydı kaydedip geri yükleyince ne olurdu?
6. `caesar("ABC", 3)` ne döndürür? `caesar("XYZ", 3)` peki? `% 26` ne işe yarıyor?
