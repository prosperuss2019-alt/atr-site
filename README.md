# atr-ca.com — сайт бренда ATR

Статический сайт-витрина: товары ATR с кнопками «Buy on Amazon». Без своей корзины и оплаты.

## Как обновить

1. Товары, тексты, ASIN — в `_build/products.py`. Страницы — в `_build/build.py`.
2. Собрать и проверить: `ATR_CUSTOM_DOMAIN=1 python3 _build/build.py && python3 _build/check.py` (без `ATR_CUSTOM_DOMAIN=1` удалится файл `CNAME` и домен отключится). Проверка должна показать `0 problems`.
3. Посмотреть: `python3 -m http.server 8765` в этой папке → http://localhost:8765

## Метки Amazon Attribution

Чтобы Amazon считал переходы с сайта и платил Brand Referral Bonus, впишите метки в `AMAZON_TAGS` в `_build/products.py` (ASIN → строка параметров из Amazon Attribution) и пересоберите.

## Фото

`img/p/<товар>-N.jpg` (1200 px) и `-s.jpg` (480 px) — из копии старого сайта Wix (`Amazon/.business/assets/wix-site-backup-2026-12-14`).

После новых фото: `python3 _build/make_images.py` — делает лёгкие копии `.webp`, их сайт и показывает (нужен Pillow).

## Хостинг

GitHub Pages (бесплатно). Домен atr-ca.com — в Squarespace; файл `CNAME` уже лежит в корне.
Записи DNS для сайта и почты — в `Amazon/.business/assets/wix-site-backup-2026-12-14/dns-restore.md`.
