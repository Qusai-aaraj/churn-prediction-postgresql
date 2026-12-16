# PostgreSQL ve Random Forest ile müşteri kaybını tahmin etmek

Veritabanı dersi projem için şu soruyu seçtim: Bir telekom müşterisinin aboneliğini bırakacağını
önceden tahmin edebilir miyiz? Modeli not defterinde eğitip bırakmak yerine, verinin
veritabanından çıkıp tahmin olarak yine veritabanına döndüğü küçük bir sistem kurdum.

## Veri

Kaggle'daki Telco Customer Churn veri setinde 7043 müşteri var ve yaklaşık %26,5'i ayrılmış.
Veriyi PostgreSQL'de üç tabloya böldüm: customers, services ve contracts.

## Akış

1. Veri SQL JOIN ile çekiliyor.
2. Eksik değerler dolduruluyor, sayılar ölçekleniyor, kategoriler one-hot kodlanıyor.
3. Üç model karşılaştırılıyor.
4. Tahminler predictions tablosuna yazılıyor ve Streamlit panelinde gösteriliyor.

(Buraya docs/architecture.png görselini ekle)

## Sonuçlar

| Model | Accuracy | Recall | F1 |
|---|---|---|---|
| Logistic Regression | 0,740 | 0,786 | 0,616 |
| Random Forest | 0,769 | 0,773 | 0,639 |
| kNN | 0,786 | 0,567 | 0,585 |

(Medium tablo desteklemiyorsa bu tablonun ekran görüntüsünü ekle)

İlk bakışta kNN en iyisi gibi duruyor, ama ayrılan müşterilerin neredeyse yarısını kaçırıyor.
Bu projeden en çok bunu öğrendim: dengesiz veride accuracy yanıltabiliyor.

(Buraya docs/dashboard.png görselini ekle)

## İlişkisel tablo mu, JSONB mi?

Aynı veriyi JSONB olarak da sakladım. JOIN ile okuma medyan 39,9 ms, JSONB 95,9 ms sürdü.
Sabit yapılı bu veri için ilişkisel tasarım daha uygundu.

## Eksikler

Precision hâlâ düşük ve model elle yeniden eğitiliyor. Sıradaki adım hiperparametre araması olurdu.

Kod: https://github.com/Qusai-aaraj/churn-prediction-postgresql

*Bu çalışmayı hazırlarken yapay zekâ desteği (Claude) aldım.*
