# Як зроблено сцену

Фон `scene-summer.jpg` це готове зображення автора репозиторію (створене в Gemini), картка показує його без змін. Навіс, прилади, лічильник і кабелі рендеряться в Blender окремим прозорим шаром. Потрібні Python і `pip install bpy pillow opencv-python`.

```bash
cd tools
python3 tex.py                                                        # текстури панелей
EQ=1 VAR=e python3 scene.py summer day 0 "$PWD/eq.png" 1.75 14        # eq.png, eq-off.png, eq-wall.png
python3 layer.py eq.png ../equip-summer.webp                          # тінь, трава біля основи
python3 layer.py eq-off.png ../off-summer.webp
```

`equip-*` це обладнання з увімкненим світлом, `off-*` з вимкненим (обидва x 0–1600, y 270–900 на схемі 1600×900). `wall-*` це порожній навіс разом із фоном (x 0–810, y 285–660), ним картка закриває приховане обладнання. Координати приладів і кабелів `scene.py` пише в `eq.json`. Розстановка описана в `garden.py`.
