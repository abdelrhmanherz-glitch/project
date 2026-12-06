# Giyilebilir Sağlık Takip Sistemi

**Takım: A2Z**

| Üye | Öğrenci no | Sorumlu olduğu modül |
| --- | --- | --- |
| ABDELRHMAN ASHRAF FAWZY HERZ | 214210115 | `measurement` (Ölçüm) |
| RAMİ EL ABBUD |  |  |

## Proje ne yapar?

Python ile yazılmış, giyilebilir sağlık cihazlarını (akıllı saat, bileklik, göğüs bandı) ve günlük ölçümleri yöneten yerel bir web uygulamasıdır. Arayüz Türkçedir ve tarayıcıda çalışır.

- Cihaz kaydeder, etkinleştirir veya duraklatır. Her cihaz tipi desteklediği ölçümleri bilir.
- Günlük ölçümleri (adım, nabız, uyku) form üzerinden kaydeder; değerleri ve tarihi doğrular.
- Günlük hedefler tanımlar; hedefe ulaşınca bildirim üretir. Nabız çok yükselirse veya çok düşerse ayrıca uyarır.
- Son 7 günün grafiğini ve tablosunu gösterir, günlük ölçümleri CSV olarak dışa aktarır.
- **Raporlar** bölümünde aylık özet, haftalık karşılaştırma, nabız bölgeleri, uyku değerlendirmesi, adım serisi ve kişisel rekorlar yer alır; CSV dosyası geri içe aktarılabilir.

Fiziksel cihaz entegrasyonu ve tıbbi değerlendirme bu uygulamanın kapsamı dışındadır.

## Kullanılan kütüphaneler

Harici Python paketi kullanılmamıştır; kurulum gerekmez. Proje yalnızca Python standart kütüphanesini kullanır:

- `sqlite3` — veritabanı
- `dataclasses` — rapor ve özet veri sınıfları
- `statistics` — ortalama hesapları
- `csv` — CSV içe/dışa aktarma
- `datetime`, `calendar` — tarih hesapları
- `wsgiref`, `html`, `urllib` — yerel web sunucusu ve arayüz
- `unittest` — testler

## Windows üzerinde çalıştırma

1. ZIP dosyasını çıkartın. VS Code'da **File > Open Folder** ile içinde `main.py` bulunan klasörü açın.
2. **Terminal > New Terminal** seçin. Bilgisayarda Python 3.10 veya daha yeni bir sürüm bulunmalıdır.
3. Terminalde aşağıdaki komutu çalıştırın.

   ```powershell
   py main.py
   ```

4. Tarayıcıda [127.0.0.1:8000](http://127.0.0.1:8000) adresini açın. **Örnek veri yükle** düğmesi örnek bir senaryo çalıştırır.
5. Sunucuyu kapatmak için terminalde **Ctrl+C** tuşlarına basın.

`py` bulunamazsa `python main.py` komutunu deneyin. Port kullanımdaysa `py main.py --port 8001` çalıştırıp [127.0.0.1:8001](http://127.0.0.1:8001) adresini açın. SQLite veritabanı ilk çalıştırmada `health.sqlite3` adıyla oluşturulur.

## Demo ve testler

```powershell
py main.py --demo
py -m unittest discover -v
```

Terminal demosu geçici bir veritabanında çalışır. Panel demosu seçili tarihi kullanır ve aynı tarih için tekrar çalıştırıldığında ölçümleri çoğaltmaz. Örnek cihaz duraklatıldıysa örnek veri yüklemeden önce etkinleştirin.

## Son 7 gün, Raporlar ve CSV

**Son 7 gün** bölümü, seçili gün dahil olmak üzere günlük adım toplamını grafikte gösterir. Tabloda ayrıca nabız ortalaması ve en uzun uyku kaydı bulunur. Çizgi (—) o gün veri girilmediğini gösterir.

**Raporlar** bölümü ölçüm geçmişini özetler:

- Aylık rapor: toplam adım, en iyi gün, ortalama nabız ve uyku
- Haftalık karşılaştırma: bu hafta ile geçen hafta arasındaki yüzde değişim
- Nabız bölgeleri: dinlenme, yağ yakımı, kardiyo ve zirve dağılımı
- Uyku koçu: kısa / ideal / uzun geceler ve kısa bir öneri
- Adım serisi: etkin adım hedefine art arda ulaşılan gün sayısı
- Kişisel rekorlar: en iyi adım günü, en yüksek nabız, en uzun uyku, en aktif gün

**Günlük ölçümleri CSV indir** bağlantısı seçili günün ham ölçümlerini dışa aktarır. Aynı bölümdeki **CSV içe aktar** formu, daha önce indirilen dosyanın içeriğini seçilen cihaza geri yükler; bozuk satırlar atlanır ve raporlanır.

## Modüller

| Modül | Modeller | Akış |
| --- | --- | --- |
| `device` | `Device`, `SmartWatch`, `FitnessBand`, `ChestStrap` | Cihazı kaydeder, desteklediği ölçümleri belirler, cihazı etkinleştirir veya duraklatır. |
| `measurement` | `Measurement`, `StepMeasurement`, `PulseMeasurement`, `SleepMeasurement` | Bir cihazdan gelen değeri ve zamanı doğrular, geçmişi saklar, istatistik ve raporlar üretir. |
| `goal` | `Goal`, `StepGoal`, `SleepGoal`, `PulseTrackingGoal` | Seçili gün için adım toplamını, en uzun uyku kaydını veya nabız ölçümü sayısını değerlendirir. |
| `alert` | `Alert`, `GoalReachedAlert`, `DeviceRegisteredAlert`, `DevicePausedAlert` | Olayların mesajını oluşturur ve okundu durumunu saklar. |

Her modülde `models.py`, `repository.py`, `service.py` ve `demo.py` bulunur. `main.py` giriş noktasıdır, `app.py` modüller arası senaryoyu yürütür. `web.py` arayüzü ve form işlemlerini yönetir. `common.py` SQLite bağlantılarını ve işlem sınırlarını yönetir.

Adım kayıtları aralıklara ait **artımlardır** ve günlük olarak toplanır. Uyku kayıtları ayrı sürelerdir ve günlük hedef için en uzun süre kullanılır. Nabız hedefi gün içindeki kayıt sayısını takip eder. Bir hedefe ulaşıldığında aynı hedef ve tarih için en fazla bir bildirim üretilir.

## measurement modülünün dosyaları

Modülden ABDELRHMAN ASHRAF FAWZY HERZ sorumludur. Dosyalar ve görevleri:

| Dosya | Görev |
| --- | --- |
| `models.py` | Ölçüm sınıfları ve değer doğrulaması (`Measurement.value`) |
| `repository.py` | `measurements` tablosu, sorgular ve indeks |
| `service.py` | Kayıt akışı: tür, değer, cihaz ve tarih kontrolleri |
| `validation.py` | Ölçüm türüne göre makul değer aralığı kontrolü |
| `history.py` | Günlük özetler (`DailySummary`) ve tarih aralığı okuma |
| `stats.py` | Bir ölçüm için sayı, en küçük, en büyük ve ortalama |
| `report.py` | Haftalık rapor (`WeeklyReportBuilder`) |
| `monthly.py` | Aylık rapor (`MonthlyReportBuilder`) |
| `trends.py` | Bu hafta / geçen hafta karşılaştırması (`WeeklyTrend`) |
| `streaks.py` | Hedefe art arda ulaşılan gün serileri (`StreakFinder`) |
| `zones.py` | Nabız bölgeleri dağılımı (`PulseZoneAnalyzer`) |
| `records.py` | Kişisel rekorlar (`RecordsBook`) |
| `sleep.py` | Uyku sınıflandırması ve öneri (`SleepCoach`) |
| `export.py` | Günlük ölçümleri CSV metnine çevirme |
| `importer.py` | CSV metnini okuma ve kayıtları geri yükleme |
| `demo.py` | Örnek ölçüm verisi |

Modülün testleri `tests/` klasöründedir: `test_history.py`, `test_stats.py`, `test_report.py`, `test_validation.py`, `test_pulse.py`, `test_monthly.py`, `test_trends.py`, `test_streaks.py`, `test_zones.py`, `test_records.py`, `test_sleep.py`, `test_importer.py`.
