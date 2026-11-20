# Giyilebilir Sağlık Takip Sistemi

Python ile yazılmış, cihazları ve günlük ölçümleri yöneten yerel bir uygulama. Arayüz Türkçedir. Ölçümler form üzerinden girilir veya örnek veri olarak yüklenir. Fiziksel cihaz entegrasyonu ve tıbbi değerlendirme bu uygulamanın kapsamı dışındadır.

## Windows üzerinde çalıştırma

1. ZIP dosyasını çıkartın. VS Code'da **File > Open Folder** ile içinde `main.py` bulunan klasörü açın.
2. **Terminal > New Terminal** seçin. Bilgisayarda Python 3.10 veya daha yeni bir sürüm bulunmalıdır.
3. Terminalde aşağıdaki komutu çalıştırın.

   ```powershell
   py main.py
   ```

4. Tarayıcıda [127.0.0.1:8000](http://127.0.0.1:8000) adresini açın. **Örnek veri yükle** düğmesi beş ölçüm ve üç günlük hedef içeren bir senaryo çalıştırır.
5. Sunucuyu kapatmak için terminalde **Ctrl+C** tuşlarına basın.

`py` bulunamazsa `python main.py` komutunu deneyin. Port kullanımdaysa `py main.py --port 8001` çalıştırıp [127.0.0.1:8001](http://127.0.0.1:8001) adresini açın. Harici Python paketi kurulumu gerekmez. SQLite veritabanı ilk çalıştırmada `health.sqlite3` adıyla oluşturulur.

## Demo ve testler

```powershell
py main.py --demo
py -m unittest discover -v
```

Terminal demosu geçici bir veritabanında çalışır. Panel demosu seçili tarihi kullanır ve aynı tarih için tekrar çalıştırıldığında ölçümleri çoğaltmaz. Örnek cihaz duraklatıldıysa örnek veri yüklemeden önce etkinleştirin.

## Haftalık görünüm ve CSV

**Son 7 gün** bölümü, seçili gün dahil olmak üzere günlük adım toplamını grafikte gösterir. Tabloda ayrıca nabız ortalaması ve en uzun uyku kaydı bulunur. Çizgi (—) o gün veri girilmediğini gösterir. **Günlük ölçümleri CSV indir** bağlantısı seçili günün ham ölçümlerini dışa aktarır. Örnekleri farklı tarihlerde yükleyerek grafikte birden fazla gün gösterebilirsiniz.

## Modüller

| Modül | Modeller | Akış |
| --- | --- | --- |
| `device` | `Device`, `SmartWatch`, `FitnessBand`, `ChestStrap` | Cihazı kaydeder, desteklediği ölçümleri belirler, cihazı etkinleştirir veya duraklatır. |
| `measurement` | `Measurement`, `StepMeasurement`, `PulseMeasurement`, `SleepMeasurement` | Bir cihazdan gelen değeri ve zamanı doğrular, geçmişi saklar. |
| `goal` | `Goal`, `StepGoal`, `SleepGoal`, `PulseTrackingGoal` | Seçili gün için adım toplamını, en uzun uyku kaydını veya nabız ölçümü sayısını değerlendirir. |
| `alert` | `Alert`, `GoalReachedAlert`, `DeviceRegisteredAlert`, `DevicePausedAlert` | Olayların mesajını oluşturur ve okundu durumunu saklar. |

Her modülde `models.py`, `repository.py`, `service.py` ve `demo.py` bulunur. `main.py` giriş noktasıdır, `app.py` modüller arası senaryoyu yürütür. `web.py` arayüzü ve form işlemlerini yönetir. `common.py` SQLite bağlantılarını ve işlem sınırlarını yönetir.

Adım kayıtları aralıklara ait **artımlardır** ve günlük olarak toplanır. Uyku kayıtları ayrı sürelerdir ve günlük hedef için en uzun süre kullanılır. Nabız hedefi gün içindeki kayıt sayısını takip eder. Bir hedefe ulaşıldığında aynı hedef ve tarih için en fazla bir bildirim üretilir.

## Sunum provası

- Panelde örnek veriyi yükleyin. Günlük yürüyüş hedefine 8.200 adımla ulaşıldığını ve bildirimin oluştuğunu gösterin.
- `DeviceService.verify_metric` içinde farklı cihazların aynı `supported_metrics()` çağrısına farklı yanıt verdiğini gösterin.
- `GoalService.statuses` içinde aynı `progress()` çağrısının farklı hedeflerde toplam, maksimum veya kayıt sayısı hesapladığını açıklayın.
- `Measurement.value` doğrulamasını ve başarısız bir işlemin geri alınmasını testler üzerinden gösterin.

## Ders teslimi

Bu uygulama verilen dört modüle ve genel kurallara göre hazırlanmıştır. Cihaz tipleri, ölçüm kuralları ve haftalık rapor, yayımlanan modül adlarına göre tasarlanmıştır. Kod, dersin öğrenci başına 1000 satır koşulunu karşılamaz. Teslimden önce şartnameyle karşılaştırın, gerçek dosya/sınıf katkılarını README'de belirtin ve kendi çalışma günlerinizi GitHub commit'leriyle belgeleyin. El yazısı rapor ve bireysel canlı kod sunumu dersin ayrı teslimleridir.
