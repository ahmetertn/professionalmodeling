# BTT 37 için tasarım ve kontrol notları

Bu profili BTT 37 revizyonlarında veya kullanıcı açıkça aynı desen dilini istediğinde aç. Yeni işte başka tabana ait numara, logo, ölçü ve oyuk sayısı aktarma. Kullanıcının son değişikliğine öncelik ver. Başka bir numarada taban boyunu değiştirirken pıtıkareyi, radyüsleri ve oluk derinliklerini kendiliğinden aynı oranda büyütme.

## Referans sürüm

- Tam CAD, BTT37_V5.3dm. Şablon gövdesi, BTT37_V5_Sablon.3dm. Baskı ağı, BTT37_V5.stl. Görsel karşılaştırma, BTT37_V5_Kontrol.jpg. Önce yeni sürüm olup olmadığına bak.
- V5 STL dış ölçüsü yaklaşık 264,05 × 97,01 × 35,62 mm. Bunlar genel sınır kutusu ölçüleridir. 35,62 mm değerini topuk kalınlığı sayma.
- V5'te 959 ana NURBS yüzeyi ile 29.442 tek yüzeyli dişi pıtıkare bir kapalı katı oluşturur. Pıtıkaresiz kopya düzenleme içindir. Yüzey ve üçgen sayılarını yalnızca sürüm karşılaştırmasında kullan.
- Rhino'da 02–08 katmanlarında sınır eğrilerini incele. Adlandırılmış görünümlerde 12 burun, 13 topuk, 14 dalgalar, 15 teğet üçgenler ve 16 doku birleşimidir. Yerleşim değiştiyse kameraları güncelle.

## Formu kur

1. Üst yüzeyi yan eğimi takip eden tek kapakla kapat. Dış modelde iç ızgara, boşaltma veya kalıp çekme payı ekleme.
2. Burun ucunda ara çentik bırakma. Üst şeridin ince çizgisini ve burun kalkıklığını koru. Dış kıvrımı yandan, önden ve taban altından incele.
3. Yalnız topuğun arka bölgesini yerel orta düzleme göre simetrik yap. V5'in kendi koordinatlarında referans düzlemi Y = −3,50 mm'dir. Dosyanın yönü değiştiyse yeniden bul. Geri kalan iç ve dış kavislerin farkını koru. Topuğun üst bandında bombe ile altındaki ince girinti çizgisini fotoğraftaki gibi yanlara yedir.
4. İki yanın bağlantısında hatalı görünen arka üçgeni karşı taraftaki eşinin doğru yönde aynalanmış şablonuyla karşılaştır. Topukta tekrarlanan olukları arka merkezde kısalt, yanlarda uzat. V5'te yaklaşık 1,74 mm ile 3,44 mm arasında değişirler. Bunlar oluk boyudur.

## Deseni işle

- V5 düzenini 24 üçgen cep, 255 yan dikdörtgen oluk ve 64 dalga kanalı üzerinden karşılaştır. Üçgenleri eş boy, eş aralıklı tek bir diziyle değiştirme. Değişken genişlik, yükseklik, dönüş, yön ve aralıkları yan yüzeydeki yay uzunluğu üzerinden koru.
- Ön alt sırada iki yanda da beşer üçgenin tabanını pıtıkare bandının üst kılavuzuna teğet getir. Sadece üçgen merkezini hizalama. Taban boyunca kısa aralıklarla konum ve teğet farkını ölç. Üçgeni ilk karelerin içine taşırma. Diğer üçgenlerdeki tasarım boşluklarını koru.
- Dişi pıtıkareyi malzemenin içine işle. V5 nominal derinliği 0,12 mm'dir. Yandaki dikey yükseklik ön ve arka kısımda 3,50 mm kalsın. Yalnızca burun ucunda kademeli olarak 6,45 mm'ye yükselsin. Kareleri uzatmadan sıra sayısını değiştir. Bunlar fotoğraf üzerinden yorumlanmış V5 tasarım değerleridir.
- Pıtıkare sıralarını alttan yan kıvrıma aynı fazda devam ettir. Boş şerit, üst üste binen kare veya kanal kenarında yarım oyuk bırakma. Sadece dokulu bölgeleri işle. Dalga aralarındaki düz sırtlara pıtıkare yayma.
- Kademeli ana kanalları, keskin blok sınırlarını, 37 ve Btt işaretlerini koru. Kanal köşelerini, T birleşimlerini, dalgaların dönüşlerini, uçlarını ve aradaki geçişleri yerel olarak yumuşat. Keskin bloklara toplu radyüs verme. Ön tabandaki üç derin enine kanalın iki yandaki genişleyen çıkışlarını ve kalan sığ kanal uçlarını ayrı denetle.

## Son kontrol

- Burun, topuk, her iki yandaki ön beşli, bel, yan oyuk kenarları, pıtıkare birleşimi, merkez kanalı ve dalga uçlarını aynı açı ve ışıkta karşılaştır. Topukta ayna farkı, ön üçgenlerde kılavuza mesafe ve art arda en az beş pıtıkarede derinlik ölç. Kılavuz ile gerçek oyuk kenarı ölçümünü ayır.
- Gerekirse V5 baskısını 0,1 mm aralıklı yatay kesitlerle yeniden denetle. Önceki 356 kesit ve 1.447.388 STL üçgeni yalnızca V5 kaydıdır. Her yeni çıktıyı baştan ölç. Sonuca göre sorunlu yeri yerel olarak düzelt, yeniden dışa aktar ve kontrolü tekrarla.
