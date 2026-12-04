# Mini projekat 4: Optimizacija i skaliranje

Pipeline obrađuje senzorska mjerenja akcelerometra `(x, y, z)`. Za svako mjerenje računa intenzitet
`sqrt(x² + y² + z²)`, a zatim prosječan intenzitet i broj „udara“ (intenzitet > 2.5).

| Fajl | Sadržaj |
|---|---|
| [`pipeline.py`](pipeline.py) | `slow_pipeline` (čisti Python), `fast_pipeline` (NumPy), `chunked_pipeline` / `dask_pipeline` (veliki skup po blokovima) |
| [`benchmark.py`](benchmark.py) | cProfile, mjerenje sa `timeit`, Dask skaliranje, tabele i grafik |
| [`tests/test_pipeline.py`](tests/test_pipeline.py) | provjera da sve verzije daju isti rezultat |
| [`results/`](results) | `profile_slow.txt`, `results.md`, `speedup.png` |

## Pokretanje

```bash
cd hw_4_optimizacija
pip install -r requirements.txt
pytest -v
python benchmark.py
```

Mjerenja su rađena na macOS (x86_64), 16 logičkih jezgara, Python 3.14, NumPy 2.5, Dask 2026.11.
Svako vrijeme je najbolje od 2–5 ponavljanja (`timeit.repeat`).

## 1. Spora funkcija

`slow_pipeline` prolazi kroz podatke red po red u Python petlji i za svaki red poziva `magnitude()`:

```python
for row in data.tolist():
    m = magnitude(row[0], row[1], row[2])
    total += m
    if m > threshold:
        hits += 1
```

## 2. Profilisanje (cProfile, 1M redova)

```
         2000004 function calls in 0.944 seconds
   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.391    0.391    0.944    0.944 pipeline.py:29(slow_pipeline)
  1000000    0.283    0.000    0.396    0.000 pipeline.py:25(magnitude)
        1    0.157    0.157    0.157    0.157 {method 'tolist' of 'numpy.ndarray' objects}
  1000000    0.114    0.000    0.114    0.000 {built-in method math.sqrt}
```

**Usko grlo:** 2 miliona Python poziva funkcija (`magnitude` + `math.sqrt`) i sama petlja interpretera
čine ~83% vremena; još ~17% troši `tolist()` koji pretvara niz u milion Python listi.
Sama matematika je trivijalna — vrijeme odlazi na overhead interpretera po elementu.

## 3. Ubrzanje: NumPy vektorizacija

```python
m = np.sqrt(np.einsum("ij,ij->i", data, data))
return float(m.mean()), int(np.count_nonzero(m > threshold))
```

Petlja se izvršava u C kodu NumPy-ja nad cijelim nizom; `einsum` računa `x²+y²+z²` bez pravljenja
privremenog niza `data*data`. Rezultat je isti (prosjek do `rel_tol=1e-9`, broj udara tačno) —
to provjeravaju testovi i `assert` u `benchmark.py`.

| Broj redova | Čisti Python (s) | NumPy (s) | Ubrzanje |
|---:|---:|---:|---:|
| 100,000 | 0.034 | 0.0006 | **60.4x** |
| 1,000,000 | 0.396 | 0.0081 | **48.9x** |
| 3,000,000 | 1.206 | 0.0282 | **42.8x** |

Zahtjev od najmanje 5x je ispunjen sa rezervom (43–60x).

## 4. Skaliranje na veći skup pomoću Dask-a

Veći skup je 10M – 200M mjerenja (200M redova = 4.8 GB float64). Podaci se učitavaju u particijama
od po 1M redova (`load_chunk(i)` simulira čitanje i-tog fajla), tako da cio skup nikad nije u memoriji.

- **Osnova:** `chunked_pipeline` — učitaj blok → NumPy statistika → sljedeći blok (jedno jezgro).
- **Dask:** `dask_pipeline` — isti blokovi kao `dask.delayed` zadaci, paralelno na thread scheduleru;
  svaki blok vraća samo `(suma, broj udara, broj redova)`, a rezultati se spajaju na kraju.

| Broj redova | NumPy po blokovima (s) | Dask (s) | Ubrzanje |
|---:|---:|---:|---:|
| 10,000,000 | 0.473 | 0.113 | **4.20x** |
| 50,000,000 | 2.324 | 0.416 | **5.59x** |
| 200,000,000 | 9.242 | 1.489 | **6.21x** |

Ukupno, u odnosu na čisti Python (~0.4 s po 1M redova), 200M redova bi trajalo ~80 s; Dask + NumPy to
završava za ~1.5 s (**~50x × 6x ≈ 300x**).

![Grafik ubrzanja](results/speedup.png)

**Neuspjeli pokušaj (vrijedan zaključak):** prva verzija je Dask-u davala niz koji je već u memoriji
(`da.from_array(data)` + `da.sqrt((x*x).sum(axis=1))`). Bila je **sporija** od NumPy-ja (0.2–0.3x,
npr. 50M redova: NumPy 0.87 s, Dask 2.77 s). Računanje je ograničeno propusnošću memorije, a ne
procesorom, pa paralelizacija ne pomaže, dok Dask dodaje overhead grafa zadataka i privremene nizove.
Dask se isplati tek kada svaki blok ima posla za CPU (učitavanje/generisanje + obrada) i kada podaci
ne staju u RAM.

## Zaključak

1. Profilisanje je pokazalo da usko grlo nije matematika, već overhead Python interpretera
   (milioni poziva funkcija u petlji).
2. NumPy vektorizacija uklanja taj overhead: **43–60x** brže, isti rezultat.
3. Za skup veći od memorije Dask paralelno obrađuje particije: **4.2–6.2x** brže od sekvencijalne
   obrade, a ubrzanje raste sa veličinom skupa jer se fiksni overhead raspoređivanja amortizuje.
4. Dask nije „besplatno ubrzanje“ — nad malim podacima koji su već u memoriji je sporiji od NumPy-ja.

## Rad sa AI i upotrijebljeni upiti

U radu sam koristio AI asistenta (Claude Code) kao pomoć pri pisanju koda i izvještaja.

**Tok rada:**
1. Postavio sam zadatak: AI-ju sam dao specifikaciju zadatka i tražio da prati strukturu mojih prethodnih projekata.
2. AI je predložio pipeline i napisao spore i optimizovane verzije, testove i `benchmark.py`.
3. Prvi pristup sa Dask-om (niz u memoriji) bio je sporiji od NumPy-ja, pa je pristup promijenjen na
   obradu particija — oba rezultata su dokumentovana u sekciji 4.
4. Provjerio sam rezultat: pokrenuo testove (`pytest`) i benchmark, provjerio da sve verzije daju isti
   rezultat i da su ispunjeni svi zahtjevi zadatka.

**Upotrijebljeni upiti:**
- „Na osnovu specifikacije zadatka (odabir spore funkcije, profilisanje, ubrzanje od najmanje 5x uz isti
  rezultat, skaliranje pomoću Dask-a, README sa tabelom i grafikom) implementiraj mini projekat u
  posebnom folderu, prateći strukturu prethodnih projekata u repozitorijumu.“
- „Provjeri da li su ispunjeni svi zahtjevi zadatka.“
