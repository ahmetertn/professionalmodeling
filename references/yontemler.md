# Uygulama kılavuzu

Komutları bu klasörün bir üstünde, SKILL.md ile aynı dizinde çalıştır. Parametrelerde dosyaların gerçek yolunu kullan. Kaynak dosyayı değiştirme. Örneklerdeki değerler gösterim amaçlıdır.

## Çalışma ortamı

Denendiği ortam Python 3.10, NumPy 2.2.6, SciPy 1.15.3, Trimesh 5.1.0, rhino3dm 8.35.0 ve PyMeshLab 2025.7.post1. Uyumlu, ayrı bir Python ortamında gereken paketleri kur. Rhino'nun açık olması gerekmez. Başka bir ortamda önce küçük bir örnekle doğrula.

```sh
python -m pip install numpy scipy trimesh rhino3dm pymeshlab
```

## 1. Taramadan en kesitler

```sh
python scripts/kesit.py tarama.stl kesitler.3dm --eksen X --topuk max --adet 21
```

Z yukarı bakmalı. Boy ekseni X veya Y olabilir. Topuk o eksenin küçük değerindeyse min, büyük değerindeyse max seç. Tasarım noktasına göre istasyon sayısını değiştir. Araç topuktan buruna boyun %2–98 aralığını örnekler. Uçları ayrıca incele. Açık taramanın kopuk kesitlerini tahminle kapatmaz. Kesit çizimi sırasında çakışan koordinatları sekiz ondalık basamakta eşler.

- 3DM katmanları gerçek kesit çizgilerini, iki plan ve iki profil kılavuzunu içerir. Kılavuzlar örneklenen uç değerlerden geçer. Her ölçüm düzlemi arasında taşma olup olmadığını denetle.
- CSV her istasyonda konum, en sınırları, genişlik, en düşük ve yüksek Z, dış yükseklik ile kontur durumunu verir. Dış yükseklik duvar kalınlığını ölçmez. İzole gürültü ve derin desenler uç ölçüyü etkileyebilir.
- Bel ve tarak çevresinde, topuk oturuşunda ve burun kalkıklığında ayrıca kesit al. Tek çizginin üstünden ölçmekle yetinme.

## 2. Temiz şablonlardan tek yan yüzey

```sh
python scripts/yan.py cevreler.3dm yan_yuzey.3dm --adet 160 --sapma 0.03
```

Rhino'da 2–40 kapalı ve düzgün **eğri nesnesini** aşağıdan yukarıya YAN_01, YAN_02, YAN_03 biçiminde adlandır. Aynı anatomik noktadan başlayacak şekilde dikişleri hizala. Bu çevreler üst ve alt kuşakları izler. Bir önceki adımda üretilen en kesitleri doğrudan çevre olarak kullanma.

Araç ters yönü sınar ve yaklaşık eşit yay uzunluklarında örnekleyerek çevrede periyodik kübik, yükseklikte en çok kübik bir NURBS yüzeyi kurar. Giriş çevrelerini dört kat sıklıkta yeniden örnekler. Verilen mm sınırı aşılırsa çıktı yazmaz. Bu kontrol istasyonlardaki eşlenmiş noktaları ölçer. Tüm yüzeyin sapması, kesişmesi ve burulması ayrıca sınanmalıdır. Kıvrımları tek bir çevreyle karşılamak biçimi bozuyorsa yeni kılavuzlar veya yerel yüzeyler kur. Sonuç açık bir yan yüzeydir. Kapaklar ve desenler tamamlanınca katıyı denetle.

## 3. Dosya denetimi

```sh
python scripts/kontrol.py model.3dm baski.stl --aralik 0.1
```

Her dosya için bir JSON satırı üretir. Çıkış kodu 0 istenen dijital kontrollerin geçtiğini, 1 geometrik uygunsuzluğu, 2 denetimin tamamlanamadığını belirtir. Hata durumunda bağımlılığı, sürümü ve hatalı dosyayı kaydet. Belirsiz sonucu onay sayma.

- 3DM için mm, görünür tek geçerli kapalı manifold Brep ve yüzey sayısı aranır. Kılavuz eğrileri sayılır. Gizli öğeleri atlar. Görünür başka nesne türlerinde ilgili katıyı ayrı bir çalışma kopyasına çıkar. Bir Brep içindeki kopuk kabukları dışa aktarılan ağda da incele.
- STL birimsizdir. Giriş değerleri mm olarak yorumlanır. Sadece tam çakışan koordinatlar eşlenir. Açık veya çoklu kenar, sıfır alan, kopya üçgen, yön, hacim, bileşen, manifold dışı köşe ve kendiyle kesişen yüzler kontrol edilir. Yatay düzlemlerde kesilen her ağ kenarının iki komşu yüzle eşleşmesi beklenir. Geçersiz üçgende kesişim denetimi atlanır ve sonuç geçmez.
- Ekran eğrilerinin kalitesini, duvar kalınlığını, CAD ile ağ arasındaki sapmayı ve dilimleyici takım yollarını ayrıca denetle. Son dosyanın ölçeğini bağımsız ölçüyle karşılaştır. Birden fazla parçalı işlerde her parçayı ayrı değerlendir, sonra montaj boşluğunu ölç.

## 4. Yalnızca dişi kare doku kullanılıyorsa

```sh
python scripts/numune.py doku.stl --adim 0.65 --agiz 0.54 --derinlik 0.08 0.12 0.16
python scripts/kontrol.py doku.stl
```

Bu komut 26 × 14,3 × 2 mm örnek oluşturur. X yönünde artan konumda, verilen sırayla üç ayrı oyuk derinliği vardır. Adım, ağız, kalınlık, sıra ve sütun sayılarını tasarımdan al. Düz levhada merkez aralığı ile kare ağzı kenarı arasındaki fark üstteki malzeme genişliğidir. Numunedeki düz dip genişliği ağız kenarının %48'idir. Eğimli yan yüzdeki baskı davranışı değişebilir. Son denemede gerçek geçişin küçük bir kesitini aynı yönde bas. Başka desenlerde gerçek motiften, en ince köprü ve en dar kanalı içeren bir numune çıkar.

## İncelenen GitHub kaynakları

| Kaynak | Buradaki kullanım |
| --- | --- |
| [FreeCAD Shoe Last Workbench](https://github.com/peterzask/freecad-shoe-last-wb) | Ölçüler ve kesitlerle kalıp oluşturma yaklaşımını tabanın istasyonlarına uyarlama |
| [3dp-shoes](https://github.com/dnewcome/3dp-shoes) | Taban sınırını, yan formu ve desen parametrelerini bağımsız yönetme |
| [rhino3dm](https://github.com/mcneel/rhino3dm) | 3DM dosyalarını okuma, kılavuz ve periyodik yüzey yazma |
| [Trimesh](https://github.com/mikedh/trimesh) | Kesit, üçgen ağ, yön tutarlılığı ve hacim denetimi |
| [PyMeshLab](https://github.com/cnr-isti-vclab/PyMeshLab) | Kesişen yüz ve manifold dışı köşe seçimi |

İlk iki proje yöntem referansıdır. Bu araçlar ilgili projelerin tasarım dosyalarını dağıtmaz. Python bağımlılıkları kendi lisansları kapsamında ayrı kurulur.
