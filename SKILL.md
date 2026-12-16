---
name: modellingskillv1
description: Ayakkabı tabanını tarama, ölçü, kalıp ve fotoğraflardan Rhino için düzenlenebilir NURBS yüzeylerle modelle, tasarıma göre desen kur, yüzey hatalarını teşhis et, baskı ağını denetle ve kullanıcı düzeltmelerini kapsamına göre sonraki işlere aktar. Taban modelleme, tersine mühendislik, şablon, 3DM ve STL revizyonu ile 3B baskı ön kontrolü taleplerinde kullan.
---

# modellingskillv1

Yeni işe o modelin kendi silueti, malzemesi, işlevi ve desen diliyle başla. Sade, düz, organik, geometrik, asimetrik ve karma tasarımları destekle. Eski tabanlardan motif, ölçü, doku, yükseklik, simetri, yazı veya adet devralma. Geçerli talebi ve son onaylı referansı öncele.

## 1. İşin sınırını belirle

- Teslimi ayır. Dış form prototipi, gerçek giyilebilir taban, kalıp ana modeli ve yalnızca görsel çalışma farklı kontroller gerektirir. Mevcut işi düzeltirken son sürümün kopyasıyla çalış. Orijinal taramayı ve onaylı bölgeleri koru.
- Eldeki dosyaları incele. Birim, ölçek, sağ veya sol ayak, topuk yönü, zemin, burun kalkıklığı, bel, tarak ve topuk merkezini saptayıp kaydet. STL ölçeğini bilinen bir ölçüyle doğrula. Perspektif fotoğraftan kesin derinlik üretme. Eksik bölgeleri varsayım olarak işaretle.
- Girişleri ölçülenler, fotoğraftan yorumlananlar ve müşterinin istediği değişiklikler olarak ayır. Çelişki sonucu etkiliyorsa o ölçüyü sor. Bağımsız çalışmaya devam et. Sadece fotoğraf varsa ölçek doğrulanana kadar oranlı bir çalışma yap.
- Tasarım bölgelerini çıkar. Her bölge için form, başlangıç ve bitiş, tekrar varsa ritim, yön, kabartma veya oyuk, değişken ölçüler, kenar karakteri ve komşu bölgeyle ilişkiyi tanımla. Desensiz alanı boş bırak. BTT 37 adı veya açıkça o modele ait bir revizyon varsa [BTT 37 profiline](references/btt37.md) başvur. Diğer işlerde bu profili yükleme.

## 2. Şablonlardan ana yüzeyleri kur

1. Tarama gürültüsünü gerçek kırımlardan ayır. Zeminle temas alanlarını, üst ve alt sınırları, boy profilini ve en kesitleri ayrı düzenlenebilir katmanlara al. Büyük eğrilik değişimlerinde ara kesit ekle. [Araçlar ve yöntemler](references/yontemler.md) içindeki kesit aracını kullanabilirsin.
2. Önce temiz ana gövdeyi kur. Eğri yönlerini, başlangıç dikişlerini ve karşılıklı anatomik noktaları hizala. Tek düzlemi tek kırpılmış yüzeyle, sürekli yan kuşağı uygun olduğunda tek periyodik yüzeyle oluştur. Formun gerektirdiği yerlerde kontrollü ek yüzey kullan. Üst kapak istenmişse yan eğime uyumlu kapat. Giyilebilir tasarımda gerekli iç hacmi ve montaj yüzeylerini koru.
3. Gereksiz düğüm ve parçaları azalt. Tarama üçgenlerini tek tek NURBS'e çevirme. Yüzeyleri birleştirmeden önce ve sonra silueti, arasından geçilen kesitleri, dikişi ve en büyük ölçülen sapmayı karşılaştır. Gerçek keskin köşeyi ve farklı işlevli yüzeyleri koru. Toplam CAD yüzü, ana yüzey, detay yüzü ve STL üçgeni sayılarını ayrı ver.
4. Konum birleşiminde G0, pürüzsüz geçişte G1, yansımanın sürekli akması istenen bombede gerekirse G2 hedefle. Bunları örnek kesitler, teğet ve eğrilik ölçümleriyle sınayıp gerçekleşen sürekliliği bildir. Topuğun simetrisini ancak tasarım gerektiriyorsa yerel eksende uygula.

## 3. Deseni tasarıma göre uygula

- Önce desensiz ana gövdeyi sakla. Şablon ve kesicileri ayrı tut. Serbest hatları kılavuz eğrilerle, tekrarlanan öğeleri gerçek yay uzunluğu, yerel normal ve yüzeyde ölçülen aralıkla taşı. Motifin enini, boyunu, yönünü, açısını ve derinliğini bağımsız ayarla. Boy serilerinde doku boyunu otomatik ölçekleme.
- Geçişte tasarımın istediği temas, boşluk veya teğetliği bütün kenar boyunca incele. Devam eden dokuda alt ve yan boyunca sıra kayması, üst üste binen hücre, boş şerit ve yarım kesim ara. Ayrı tasarlanmış bölgeleri zorla birleştirme.
- Keskin blok sınırını, yumuşak kanal dönüşünü ve yüzey parlaklığını ayrı yönet. Kavislerde kanal genişliğini, dip radyüsünü ve kalan et kalınlığını ölç. Kabartma ile oyuğun işaretini kesitte doğrula. Modelin tamamına yumuşatma uygulama.
- Yüzey bozuk görünüyorsa aynı açıdan tel kafes, gölgeli görünüm, zebra ve kesitleri karşılaştır. Normaller, üst üste binen yüzeyler, ince kırpıntılar ve görüntüleme ağını denetle. Görüntü ağı değişince kaybolan gölgeyi CAD kesitiyle doğrula. Gerçek çukuru yerel şablon veya geçiş yüzeyinde düzelt.

## 4. Kontrol et, düzelt, tekrar ölç

- Dışa aktarılan 3DM ve STL'yi yeniden aç. [Araç kılavuzundaki](references/yontemler.md) kontrolleri çalıştır. Baskı gövdesini şablonlardan ve gizli kopyalardan ayır. Sorunlu bölgeyi konumuyla bildir, kaynağı düzelt ve son dosyayı yeniden denetle.
- Alet toleransını, beklenen ölçü sapmasını, duvarları, dar boşlukları ve en küçük detayı hedef yazıcı, yön, malzeme ve gerçek kalibrasyonla karşılaştır. Bilinmiyorsa makine uygunluğunu doğrulanmadı olarak bırak. Dilimleyicide katmanları, desteği, kapanan olukları ve kaybolan detayları incele. Gerekirse modelden kritik bir bölgeyi örnek bas.
- Teslimde istenen düzenlenebilir dosyayı, şablonları, baskı ağını ve aynı ölçekli yakın görünümleri sun. Her düzeltme için önceki durum, işlem, ölçüm, sonuç ve kalan belirsizliği kısaca yaz. Geometri, dilimleme, fiziksel baskı ve kullanım deneylerini ayrı değerlendir. Çalıştırmadığın testi geçmiş gösterme.
- Kullanıcı düzeltme yaptığında [gelişim kaydını](references/gelisim.md) uygula. Bir tasarıma özgü tercihi bütün tabanlara taşıma. Dosya veya kural değişmediyse kalıcı öğrenme iddiasında bulunma.
