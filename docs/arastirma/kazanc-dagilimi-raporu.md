# Yükselen partinin kazancı bölgelere nasıl dağılır? Geri test ve Zafer kararı

Tarih: 6 Aralık 2026. Sonuç: Zafer'e akış modelinde θ = 1 (model v2.1). Betikler ve çıktılar: `docs/arastirma/scripts-kazanc/`.

## Sorun

Akış modeli (Electoral Calculus Transition Model, YONTEM §5.3) kaybeden partinin kaybını her bölgede o bölgedeki payıyla orantılı alır ve kazananlara ulusal kazançları oranında dağıtır. Kazanan için bu toplamsal bir dağılımdır: kazanç, partinin kendi coğrafyasına bakmaz.

6 Aralık 2026 senaryosunda (A) Zafer 2023 tabanı %2,25 → hedef %4,0. Kazananların toplam kazancının %19'u Zafer'in; bu yüzden her bölgede AK Parti'nin (−4,8 puan), MHP'nin (−2,2) ve İYİ'nin (−1,9) kaybettiği oyun %19'u Zafer'e gidiyordu. AK Parti'nin %50–60 aldığı illerde Zafer tabanının 3–4 katına çıkıyordu:

| Bölge | 2023 tabanı | 2024 yerel meclis | 2026, θ = 0 | 2026, θ = 1 |
|---|---:|---:|---:|---:|
| Muş | 0,52 | 0,26 | 1,89 | 1,34 |
| Bingöl | 0,61 | 0,43 | 2,27 | 1,63 |
| Adıyaman | 0,61 | 0,14 | 2,41 | 1,71 |
| Elazığ | 0,54 | 1,03 | 2,19 | 1,52 |
| Diyarbakır | 0,58 | 0,26 | 1,27 | 1,00 |
| Şanlıurfa | 0,97 | – | 2,61 | 2,11 |
| 15 HDP/DEM-yoğun il | 0,74 | | 1,82 | 1,44 |
| Ankara I | 2,91 | | 4,50 | 4,73 |

## Geri test (`geri_test_kazanc.py`)

Taban seçimin payları hedef seçimin ulusal sonucuna taşındı; yöntem yalnız odak partiye uygulandı, öbür kazananlar saf geçiş modeli. 13 yükselen parti örneği (il ya da bölge düzeyi): DSP 1995→99, MHP 2002→07, AKP 2002→07, CHP 2007→11, MHP 2011→15 Haziran, HDP 2011→15 Haziran, AKP 2015 Haziran→Kasım, MHP→MHP+İYİ 2015 Kasım→18, Saadet 2018→19 meclis, Saadet→Saadet+YRP 2019→24, YRP, CHP ve BBP 2023→24 meclis. 1995–2007 il tabloları turkeyelections paketinden (`scripts-model/veri/turkeyelections/`).

Odak partinin oy ağırlıklı ortalama mutlak hatası, geçiş modelinin hatasına oranla (geometrik ortalama):

| Yöntem | Hata / TM | TM'den iyi | Zayıf birimlerde tahmin / gerçek | Öbür partiler / TM |
|---|---:|---:|---:|---:|
| Geçiş modeli (θ = 0) | 1 | – | 1,87 | 1 |
| Tekdüze salınım | 1,03 | 8/13 | – | – |
| θ = 0,5, κ = 0,02 | 0,87 | 12/13 | 1,50 | 0,97 |
| θ = 1, κ = 0,02 | 0,88 | 11/13 | 1,21 | 0,99 |
| θ = 1, κ ≈ taban (Zafer'in bugünkü durumu) | 0,86 | 12/13 | 1,45 | 0,97 |
| Yarı oranlı, yarı geçiş | 0,89 | 10/13 | 1,39 | 0,98 |
| Tam oranlı (uniform ratio swing) | 0,98 | 9/13 | 0,89 | 1,01 |

"Zayıf birim": taban payı ulusal payın yarısından az. Kaybeden tarafta geçiş modeli doğru: oranlı kayıp 17 örneğin 14'ünde tekdüze salınımdan iyi (`cikti/dusen_parti.txt`).

- Saf geçiş modeli zayıf olunan yerlerde sistematik olarak fazla tahmin ediyor; tam oranlı büyüme ise eksik tahmin ediyor (partiler büyürken kısmen ulusallaşıyor). En iyisi arada.
- Zafer %2,25 iken κ = 0,02 ≈ 0,9 × taban olduğu için θ = 1 kazancın yaklaşık yarısını tabanla orantılı dağıtır. Kod değişikliği gerekmez.
- Milliyetçi partinin Kürt illerindeki gidişi iki yönlü (`aile_ve_kurt_illeri.py`): MHP 2002→07 ve 2011→15'te geçiş modeli 3,7 ve 1,6 kat fazla tahmin etti; MHP+İYİ 2018 ve YRP 2024 ise bu illerde ulusal orandan hızlı büyüdü. Bu yüzden daha sert bir ayar (κ = 0 ya da tam oranlı) desteklenmiyor.
- Büyük partilerde θ = 1 iki örnekte zarar verdi (AKP 2002→07: 3,53 → 4,81; MHP+İYİ: 1,83 → 2,37). YENİ ve CHP'ye uygulanmadı.
- Sınırlar: 13 örnek bağımsız değil, çoğu il düzeyinde ve 4–5 blokla; küçük parti örneklerinin çoğu genel → yerel. Parametre örneklem içinde seçildi. Yön güvenilir, ikinci hane değil.

## Literatür

- Electoral Calculus geçiş modelinde kazananlar toplamsaldır ("all the models behave additively for gaining parties", [STM](https://www.electoralcalculus.co.uk/blogs/strongmodel.html)). 2015'te aynı sorunu UKIP'te yaşadılar (UKIP'e ülkenin her yerinde benzer güç) ve kazancı partinin coğrafyasına göre şekillendiren modele geçtiler ([Shaped STM](https://www.electoralcalculus.co.uk/blogs/Analysis_shapedstm.html)).
- Saf oranlı salınım da genel olarak üstün değil: UK-Elect ([ayrıntı](https://ukelect.co.uk/HTML/UKElectDetails.html)), Mark Pack ([yazı](https://markpack.org.uk/7556/uniform-versus-proportional-swing-which-is-best)).
- Yükselişler arada bir yerde: Reform 2024'te Muhafazakârların güçlü olduğu yerlerde daha çok kazandı ([Curtice](https://liberalhistory.org.uk/wp-content/uploads/2024/09/124-Curtice-The-2024-election-1.pdf)), yani kaybedenin gücünü izleyen bir bileşen de var. 338Canada bölgesel düzeltmeli oranlı salınım kullanıyor ([yöntem](https://338canada.com/about.htm)).

## Etki (6 Aralık 2026, `prototip_motor.mjs` ve `npm run olcum`)

- Merkez hesap: A'da Zafer 6 → 8 (İYİ −1, DEM −1), B'de 5 → 8.
- Uzlaşı meclisi: A'da Zafer 9 → 10, İYİ 34 → 33; B'de değişmez. İttifak toplamları iki senaryoda da aynı.

## Ek: Zafer'in aday göstermediği illerdeki taban (`zafer_taban_cv.py`)

2023'te Zafer'in liste vermediği 12 doğu ilinde gizli oy, bölge profili modeli ile 2024 yerel meclis oyu × ρ24 (≈ 0,93) ortalamasıdır (`yerelAgirligi` 0,5). Bu illerde taban 2024 yerel payının yaklaşık iki katı (Muş 0,52 / 0,26). Yerel ağırlığı Zafer'in girdiği 72 bölgede birini dışarıda bırakarak sınandı:

| Yerel ağırlık | Oy ağırlıklı MAE (72 bölge) | YSP-yoğun 3 bölgede tahmin / gerçek |
|---:|---:|---:|
| 0 | 0,542 | 1,39 |
| 0,25 | 0,481 | 1,28 |
| 0,5 (bugün) | 0,439 | 1,16 |
| 0,75 | 0,436 | 1,05 |
| 1 | 0,486 | 0,93 |

0,5 ile 0,75 arasındaki fark gürültü düzeyinde; YSP-yoğun alt küme yalnız 3 bölge (Mardin, Şırnak, Van). Kürt illerinde 2023 Zafer oyu 2024 yerel oyunun iki katı da olabiliyor (Mardin 0,48 / 0,23), yarısı da (Şırnak 1,14 / 1,84). Değişiklik yapılmadı.
