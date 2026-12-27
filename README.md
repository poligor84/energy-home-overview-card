# Energy Home Overview Card

Уся домашня енергосистема на одному екрані Home Assistant: загальний лічильник, інвертори, акумулятор, резервна лінія, будинок і котельня. Картка для окремої вкладки **Panel**.

![Сонячний день: надлишок іде в акумулятор і мережу](docs/images/day.webp)

| Зима, немає зв’язку із Solis | Відключення, будинок живиться від акумулятора |
| --- | --- |
| ![Зимова сцена](docs/images/winter.webp) | ![Відключення мережі](docs/images/outage.webp) |

*Показники на зображеннях вигадані.*

## Що вміє

- **16 сцен:** зима, весна, літо й осінь, кожна вдень, після обіду, у сутінках і вночі. Змінюються самі за датою, часом і сутністю `sun.sun`.
- **Обладнання:** Solis S5-GC, гібрид Deye, мікроінвертори Deye і Fox, контролер MakeSkyBlue, акумулятор, АВР, два бойлери, газовий і твердопаливний котли.
- **Живі потоки:** штрихи рухаються в напрямку енергії й тим швидше, чим більша потужність. Блакитний колір позначає споживання з мережі, бурштиновий генерацію та віддачу, зелений акумулятор і резервну лінію.
- **Трифазний лічильник:** напруга й потужність кожної фази. Напруга поза заданими межами стає червоною.
- **Докладно:** натисніть на пристрій, щоб побачити всі його сенсори.
- **Телефон:** на вузькому екрані показники переходять у плитки під сценою.

## Встановлення через HACS

[![Відкрити репозиторій у HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=poligor84&repository=energy-home-overview-card&category=plugin)

Або вручну: **HACS → ⋮ → Користувацькі репозиторії**, адреса `https://github.com/poligor84/energy-home-overview-card`, тип **Dashboard**. Потім завантажте картку й оновіть сторінку через Ctrl+F5.

**Без HACS:** скопіюйте `energy-home-overview-card.js` і всі файли `scene-*.webp` та `wall-*.webp` в одну папку `/config/www/energy-home-overview-card/` і додайте ресурс `/local/energy-home-overview-card/energy-home-overview-card.js` як JavaScript Module.

## Налаштування

```yaml
title: Енергія
path: energy-overview
icon: mdi:transmission-tower
type: panel
cards:
  - type: custom:energy-home-overview-card
    meter_power: sensor.my_meter_power   # плюс = з мережі, мінус = у мережу
```

Решту сенсорів картка шукає сама за назвами, які дають інтеграції Solarman (`Deye …`, `Micro DEYE …`) і Solis Modbus (`Solis S5-GC …`). Те, чого не знайшла, видно у вікні пристрою під написом «Не прив’язано». Будь-який сенсор можна вибрати в редакторі картки або вказати в YAML.

| Параметр | Значення |
| --- | --- |
| `season` | `auto`, `winter`, `spring`, `summer`, `autumn` |
| `scene` | `auto`, `day`, `afternoon`, `evening`, `night` |
| `hide` | список обладнання, якого у вас немає: `solis`, `micro`, `fox`, `msb`, `heat` |
| `invert_meter` | `true`, якщо плюс на лічильнику означає віддачу |
| `invert_battery` | `true`, якщо плюс на акумуляторі означає заряд |
| `micro_on_gen_port`, `fox_on_gen_port` | `true`, якщо мікроінвертор підключено до порту GEN гібрида |
| `voltage_min`, `voltage_max` | межі напруги, типово 207 і 253 В (230 В ±10 %) |
| `heat_boiler_1`, `heat_boiler_2`, `heat_gas` | вимикач, сенсор потужності, `climate` або `water_heater` |
| `heat_t1` … `heat_t4` | температури котельні |
| `home_power` | власний сенсор споживання замість розрахунку |
| `loads` | список сутностей, які показати рядком під сценою |
| `animation` | `false` вимикає рух потоків |

## Як рахується споживання

Лічильник + Solis + мікроінвертори − потужність на вводі Grid гібрида + вихід UPS. Якщо вдень зникає зв’язок з інвертором, картка ставить знак «≈» і пише, кого бракує.

## Ліцензія

[CC BY-NC-SA 4.0](LICENSE). Сцени створено процедурно в Blender спеціально для цієї картки, їхній код лежить у [`tools`](tools). Назви Deye, Solis, Fox і MakeSkyBlue належать їхнім власникам, проєкт із ними не пов’язаний.
