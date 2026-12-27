# Як зроблено сцени

Сцени повністю процедурні: жодних сторонніх моделей чи фото. Потрібні Python, `pip install bpy pillow` і близько 3 хвилин на кадр.

```bash
cd tools
python3 tex.py                                                  # текстури панелей
python3 scene.py winter night 0 "$PWD/full.png" 1 22            # сцена з обладнанням
python3 scene.py winter night 1 "$PWD/bare.png" 0.8 16          # лише фон
```

Аргументи: сезон (`winter`, `spring`, `summer`, `autumn`), час (`day`, `afternoon`, `evening`, `night`), 1 = без обладнання, шлях до файлу, масштаб, кількість семплів.

`scene-*.webp` це кадр 2000×900 з обладнанням. `wall-*.webp` це фрагмент порожнього фону (x 200–1256, y 270–560), яким картка закриває приховане обладнання.
