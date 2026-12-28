# Як зроблено сцени

`scene-summer-day.jpg` це готове зображення автора репозиторію (створене в Gemini), картка показує його без змін. Інші 15 фонів робить `grade.py`: маски неба, води, газону, дерев і будівель, перефарбування та світло. Навіс, прилади, лічильник і кабелі рендеряться в Blender окремим прозорим шаром. Потрібні Python і `pip install bpy pillow opencv-python`.

```bash
cd tools
python3 grade.py winter-day summer-night                              # фони; без аргументів усі 16
python3 tex.py                                                        # текстури панелей
EQ=1 VAR=e python3 scene.py winter night 0 "$PWD/eq.png" 1.5 12       # eq.png, eq-off.png, eq-wall.png
python3 layer.py eq.png ../equip-winter-night.webp winter             # тінь, трава чи сніг біля основи
```

`equip-*` це обладнання з увімкненим світлом, `off-*` з вимкненим, `wall-*` порожній навіс, ним картка закриває приховане обладнання (усі x 0–1600, y 270–900 на схемі 1600×900). Обладнання має два набори: `winter` зі снігом і `summer` для решти пір року. Координати приладів і кабелів `scene.py` пише в `eq.json`, розстановка описана в `garden.py`.
