# mehmet-sprite-agent

Fly.io Sprite üzerinde çalışan küçük bir kişisel ajan. Mehmet'in Hacksgiving katılım hazırlığı için yapıldı.

**Canlı demo:** https://mehmet-agent-b6222.sprites.app

## Ne yapar?

- Web sayfasından görev, soru, not veya hatırlatma kabul eder.
- Kayıtları Sprite'ın kendi diskinde `notes.json` dosyasında saklar; Sprite uyuyup uyansa da kayıtlar kalır.
- Basit kurallarla yanıt verir (ör. "kaç not var?" sorusuna kayıt sayısını söyler).
- Sprites konektör ağ geçidini (`/v1/gateway/list`) çağırıp bağlı konektörleri sayfada gösterir; GitHub konektörü bağlıysa kullanıcı bilgisini de gösterir.

## Çalıştırma

Tek dosya, yalnızca Python standart kütüphanesi:

```bash
python3 agent.py   # PORT ortam değişkeniyle port değiştirilebilir (varsayılan 8080)
```

Sprite üzerinde `agent` servisi olarak çalışır ve Sprite URL'si üzerinden herkese açık sunulur.
