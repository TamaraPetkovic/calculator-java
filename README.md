# Metrika, pregled i statička analiza — calculator-java

Izveštaj je pripremljen za assignment „Metrika, pregled i statička analiza“.
Pregled obuhvata `Calculator.java` i `Start.java` iz izvornog repozitorijuma
[vladimir-dresevic/calculator-java](https://github.com/vladimir-dresevic/calculator-java).
Polazni commit: `d4ddd1c7fc04997a9f58386538bfe761603552f6`.

Izvorni Java fajlovi nisu menjani. Program nije pokretan niti kompajliran.
Obavljeni su čitanje izvornog koda, brojanje linija i analiza izvornog teksta alatom
Checkstyle 10.21.4. Zaključci o ponašanju predstavljaju statičke zaključke, a ne
rezultate izvršavanja ili dinamičkih testova.

## 1. LOC metrika

LOC je ovde definisan kao broj fizičkih linija, uključujući prazne linije i komentare.
Završna linija računa se i kada nema završni znak novog reda. CRLF i LF završeci
daju isti broj linija. Ne broje se interni Git podaci, već fajlovi projekta.

### Polazni projekat pre dodavanja ovog izveštaja

| Fajl | Fizički LOC | Prazne linije | Linije komentara u Java kodu | Java LOC bez praznih linija i komentara |
|---|---:|---:|---:|---:|
| Calculator.java | 188 | 54 | 5 | 129 |
| Start.java | 26 | 7 | 0 | 19 |
| LICENSE | 21 | 4 | — | — |
| **Ukupno svi polazni fajlovi** | **235** | **65** | **5** | **148** |

**Rezultat za sav Java kod zbirno: 214 fizičkih LOC; 148 nepraznih linija koje nisu komentari.**
Preostalih 61 Java linija je prazno, a 5 linija sadrži komentare.
Sve linije komentara u ovom Java kodu započinju sa `//`; nema blok komentara.
`LICENSE` je dokumentacija, pa njegovih 21 linija ulazi u fizički obim projekta,
ali se ne predstavlja kao Java izvorni kod.

### Projekat nakon dodavanja README fajla

| Fajl | Fizički LOC |
|---|---:|
| Calculator.java | 188 |
| Start.java | 26 |
| LICENSE | 21 |
| README.md | 157 |
| **Ukupno svi fajlovi u predaji** | **392** |

Ovo razlikovanje sprečava da se linije naknadno dodatog izveštaja pogrešno
pripišu obimu analiziranog Java koda. Brojevi važe za ovu verziju izveštaja;
naknadne izmene README fajla menjaju samo dokumentacioni i ukupni fizički LOC.

Brojanje je obavljeno Python skriptom nad svim fajlovima navedenim u tabeli.
Postupak za ponavljanje fizičkog brojanja iz korena repozitorijuma:

```python
from pathlib import Path

total = 0
for name in ("Calculator.java", "Start.java", "LICENSE", "README.md"):
    lines = Path(name).read_text(encoding="utf-8").splitlines()
    print(name, len(lines))
    total += len(lines)
print("UKUPNO:", total)
```

## 2. Neformalan pregled koda

Format zapažanja: **fajl – broj linije koda – zapažanje**.
Primeri u nastavku služe za objašnjenje puta kroz kod; nisu izvršavani.

- **Calculator.java – 32 – Nedostaje provera praznog i null unosa.** Poziva se `expression.charAt(0)` pre validacije. Prazan tekst dovodi do `StringIndexOutOfBoundsException`, a null do `NullPointerException`. Ovaj deo je izvan postojećeg `try/catch` bloka. Predlog: proveriti unos pre pristupa prvom znaku i vratiti doslednu poruku o grešci.
- **Calculator.java – 37 – Završni operator se može neprimetno odbaciti.** `String.split(regex)` odbacuje završne prazne elemente. Za izraz `1+` ostaje samo broj `1`, a petlja na liniji 41 ne obrađuje poslednji znak. Metoda na liniji 76 prihvata jedan broj bez provere celog izraza. Predlog: validirati gramatiku izraza i prisustvo oba operanda, umesto oslanjanja samo na deljenje stringa.
- **Calculator.java – 6 – Rezultat je deljeno promenljivo statičko stanje.** `finalResult` nije lokalna povratna vrednost, pa pozivi zavise od zajedničkog polja. To otežava nezavisno testiranje i bezbedan paralelni rad. Predlog: vratiti izračunatu vrednost direktno iz metode za računanje.
- **Calculator.java – 74 – Nedostaje obrada prazne liste operanada.** Za unos `*`, deljenje teksta na liniji 37 daje praznu listu brojeva. Nijedna grana metode `Calculate` tada ne postavlja rezultat. Linija 70 može vratiti prethodni rezultat iz statičkog polja, odnosno podrazumevanu nulu ako ranijeg rezultata nema. Predlog: odbiti izraz bez operanada i proveriti odnos broja operanada i operatora.
- **Calculator.java – 55 – Grana za string `-Infinity` nije dostižna kroz postojeći parser.** Minus je separator pri deljenju izraza na liniji 37, a početni minus prethodno dobija nulu na liniji 34. Zato token sa tim početnim minusom ne dolazi do ove grane. `Float.parseFloat` već podržava `Infinity`; preporuka je jedno dosledno pravilo za dozvoljene numeričke vrednosti i uklanjanje suvišnih posebnih grana.
- **Calculator.java – 63 – Hvata se preširok tip izuzetka.** `catch (Exception exc)` prikriva svaku grešku u bloku, iako se očekuje prvenstveno `NumberFormatException`. Predlog: hvatati konkretan izuzetak i jasno razdvojiti neispravan unos od neočekivane programske greške.
- **Calculator.java – 123 – Nema eksplicitne politike za deljenje nulom.** Po pravilima Java `float` aritmetike, deljenje nenultog konačnog broja nulom daje beskonačnost, a `0/0` daje `NaN`; ne baca se `ArithmeticException`. Isto važi za deljenje na liniji 98. Potrebno je definisati da li kalkulator dozvoljava te rezultate; ako ne, proveriti delilac i konačnost rezultata.
- **Calculator.java – 62 – Tip float ograničava numeričku preciznost.** Obrada koristi `Float` i `float` u celom toku. Vrednosti nisu proizvoljno precizne; npr. `16777216 + 1` ne može se tačno predstaviti ovim tipom. To je ograničenje koje treba dokumentovati, a za tačnu decimalnu aritmetiku razmotriti `BigDecimal` i pravila za zaokruživanje pri deljenju.
- **Calculator.java – 88 – Ponavlja se gotovo isti blok za obradu operatora.** Računanje, upis rezultata, uklanjanje operanda i operatora i rekurzivni poziv ponavljaju se u više grana, npr. od linija 98, 111, 123, 139, 149, 163 i 175. Predlog: izdvojiti zajednički korak radi smanjenja dupliranja i rizika da se izmeni samo jedna grana.
- **Calculator.java – 95 – Rekurzija raste sa brojem operatora.** Svaki obrađeni operator vodi u novi poziv metode. Vrlo dugačak izraz zato predstavlja rizik od `StackOverflowError`. Pored toga, ponovljeni `indexOf` i uklanjanje iz `ArrayList` mogu dati kvadratni rast potrebnog rada. Predlog: iterativna obrada ili odgovarajući parser; ovo je rizik izveden iz koda, bez merenja performansi.
- **Start.java – 12 – Scanner se nepotrebno kreira pri svakom prolasku kroz petlju.** Više objekata čita isti `System.in`, a zatvara se samo poslednji pri komandi `exit`. Predlog: jedan Scanner napraviti pre petlje i njegov životni vek vezati za ceo unos, bez zatvaranja `System.in` posle svake iteracije.
- **Start.java – 13 – Nije obrađen kraj ulaza.** `nextLine()` se poziva bez `hasNextLine()` provere. Zatvoren ili iscrpljen ulaz može izazvati `NoSuchElementException`. Predlog: proveravati dostupnost sledeće linije i uredno završiti petlju kada ulaza više nema.

## 3. Statička analiza alatom Checkstyle

Korišćen je **Checkstyle 10.21.4**, direktno nad izvornim Java fajlovima.
Nije korišćeno izvršavanje niti kompajliranje kalkulatora.
Pragovi su izabrana pravila ovog pregleda, a ne zahtevi Java jezika:
`CyclomaticComplexity.max = 10`, `MethodLength.max = 80`, `countEmpty = true`.
Ostale uključene provere su `MethodName`, `LocalVariableName`, `VisibilityModifier`,
`AvoidInlineConditionals`, `AvoidNestedBlocks`, `EmptyStatement` i `UnusedImports`.

Alat je prijavio **8 nalaza**: 7 u `Calculator.java` i 1 u `Start.java`.
Oznaka `error` u izlazu Checkstyle-a označava prekršaj izabrane konfiguracije;
ne znači da je u svakom slučaju dokazana funkcionalna greška.

- **Calculator.java – 6 – [VisibilityModifier]** Polje `finalResult` nije privatno. Potrebno je ograničiti pristup ili, bolje, ukloniti deljeni rezultat iz stanja klase.
- **Calculator.java – 18 – [MethodName]** Naziv `ToString` ne prati lowerCamelCase pravilo. Predlog: opisniji naziv `getOperationSymbols`; ovo nije nadjačavanje metode `Object.toString()`.
- **Calculator.java – 24 – [MethodName]** Naziv `Run` treba pisati `run` ili zameniti opisnijim nazivom za računanje izraza.
- **Calculator.java – 28 – [CyclomaticComplexity]** Ciklomatska složenost metode `evaluateExpression` iznosi **12**, iznad izabranog praga **10**. Razdvojiti validaciju, izdvajanje tokena i konverziju brojeva.
- **Calculator.java – 74 – [CyclomaticComplexity]** Ciklomatska složenost metode `Calculate` iznosi **12**, iznad praga **10**. Smanjiti broj ponovljenih uslovnih grana i izdvojiti obradu jednog operatora.
- **Calculator.java – 74 – [MethodLength]** Metoda `Calculate` ima **113 fizičkih linija**, uključujući prazne redove, naspram izabranog maksimuma **80**. Izdvojiti manje celine sa jasnim odgovornostima.
- **Calculator.java – 74 – [MethodName]** Naziv `Calculate` treba da bude `calculate`.
- **Start.java – 6 – [LocalVariableName]** Promenljiva `Expression` treba da bude `expression`.

### Konfiguracija za ponavljanje analize

Sledeći sadržaj sačuvati kao `calculator-checkstyle.xml` izvan repozitorijuma,
u istom roditeljskom folderu gde je preuzet `checkstyle-10.21.4-all.jar`:

```xml
<?xml version="1.0"?>
<!DOCTYPE module PUBLIC "-//Checkstyle//DTD Checkstyle Configuration 1.3//EN"
        "https://checkstyle.org/dtds/configuration_1_3.dtd">
<module name="Checker">
    <property name="charset" value="UTF-8"/>
    <module name="TreeWalker">
        <module name="MethodName"/>
        <module name="LocalVariableName"/>
        <module name="VisibilityModifier"/>
        <module name="CyclomaticComplexity">
            <property name="max" value="10"/>
        </module>
        <module name="MethodLength">
            <property name="max" value="80"/>
            <property name="countEmpty" value="true"/>
        </module>
        <module name="AvoidInlineConditionals"/>
        <module name="AvoidNestedBlocks"/>
        <module name="EmptyStatement"/>
        <module name="UnusedImports"/>
    </module>
</module>
```

Komanda iz korena repozitorijuma:

```text
java -Duser.language=en -Duser.country=US -jar ../checkstyle-10.21.4-all.jar -c ../calculator-checkstyle.xml -f xml -o ../checkstyle-results.xml Calculator.java Start.java
```

XML izlaz sadrži navedene nalaze, njihove linije i nazive pravila. Checkstyle
završava nenultim izlaznim kodom jer postoje nalazi; to nije pokretanje programa.

## 4. Prioriteti za naredni rad

Prvo bi trebalo rešiti validaciju praznog i neispravnog izraza, odbacivanje
završnog operatora i zavisnost od prethodnog rezultata. Zatim definisati pravila
za deljenje nulom i numeričku preciznost. Posle toga pojednostaviti parser,
ukloniti dupliranje i urediti Scanner i nazive. U ovom assignmentu je izveštaj
dodat bez izmena analiziranih Java fajlova, kako bi brojevi linija ostali važeći.

## Reference

- [Checkstyle: zvanična izdanja](https://github.com/checkstyle/checkstyle/releases/tag/checkstyle-10.21.4)
- [Checkstyle: pravila za nazive metoda](https://checkstyle.org/checks/naming/methodname.html)
- [Checkstyle: ciklomatska složenost](https://checkstyle.org/checks/metrics/cyclomaticcomplexity.html)
- [Checkstyle: dužina metoda](https://checkstyle.org/checks/sizes/methodlength.html)
- [Java String.split](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/String.html#split(java.lang.String))
- [Java pravila za deljenje](https://docs.oracle.com/javase/specs/jls/se21/html/jls-15.html#jls-15.17.2)
- [Java Scanner.nextLine](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Scanner.html#nextLine())
