# Як зроблено сцени

`source-summer-day.jpg` це готове зображення автора репозиторію (створене в Gemini, 1344×756). `upscale.py` відновлює в ньому деталі нейромережею Real-ESRGAN, результат і є `scene-summer-day.jpg`. Інші 15 фонів робить `grade.py`: маски неба, води, газону, дерев і будівель, перефарбування та світло. Контури рослин описано в `plants.py`. Навіс, прилади, лічильник і кабелі рендеряться в Blender окремим прозорим шаром. Потрібні Python і `pip install bpy pillow opencv-python torch spandrel`.

```bash
cd tools
python3 nosun.py source-summer-day.jpg scene-night-base.png            # основа без сонця для вечора й ночі
python3 upscale.py RealESRGAN_x4plus.pth                              # hi-sun.png, hi-night.png
python3 grade.py winter-day autumn-day                                # денні фони; без аргументів усі
python3 grade.py winter-evening winter-night                          # вечірні й нічні окремо
python3 tex.py                                                        # текстури панелей
EQ=1 VAR=e python3 scene.py winter night 0 "$PWD/eq.png" 1.5 12       # eq.png, eq-off.png, eq-wall.png
python3 layer.py eq.png ../equip-winter-night.webp winter             # тінь, трава чи сніг біля основи
python3 dusk.py ../equip-winter-evening.webp                          # лише вечірні шари, один раз: тон під сутінки
```

`equip-*` це обладнання з увімкненим світлом, `off-*` з вимкненим, `wall-*` порожній навіс, ним картка закриває приховане обладнання (усі x 0–1600, y 270–900 на схемі 1600×900). `lamps.py` домальовує три світильники на березі й чотири ліхтарики вздовж доріжки, у `source-summer-day.jpg` вони вже є. `dim-*` це ділянка фону з погашеними вікнами будинку для ночі, її разом зі сценами робить `grade.py`. Обладнання має два набори: `winter` зі снігом і `summer` для решти пір року. Координати приладів і кабелів `scene.py` пише в `eq.json`, розстановка описана в `garden.py`.
