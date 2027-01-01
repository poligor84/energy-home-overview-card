# Як зроблено сцени

`source-summer-day.jpg` це готове зображення автора репозиторію (створене в Gemini, 1344×756). `upscale.py` відновлює в ньому деталі нейромережею Real-ESRGAN, результат і є `scene-summer-day.jpg`. Інші 15 фонів робить `grade.py`: маски неба, води, газону, дерев і будівель, перефарбування та світло. Контури рослин описано в `plants.py`. Узимку літню землю, воду й кущі замінює 3D: `snowfield.py` рендерить замети, берег і лід під кутом знімка, `bush.py` вирощує кущі зі снігом на гілках, розстановка й контури ставка лежать у `winter.py`. Навіс, прилади, лічильник і кабелі рендеряться в Blender окремим прозорим шаром. Потрібні Python і `pip install bpy pillow opencv-python scipy scikit-image torch spandrel`.

```bash
cd tools
python3 nosun.py source-summer-day.jpg scene-night-base.png            # основа без сонця для вечора й ночі
python3 upscale.py RealESRGAN_x4plus.pth                              # hi-sun.png, hi-night.png
# зима: кущі й снігове поле рендеряться в Blender, результат лежить поруч із grade.py
for a in "bare 21 14 800" "bare 22 19 1000" "bare 23 14 760" "bare 24 14 760" "twig 1 14 800" "twig 4 14 720" "leaf 2 14 800" "leaf 6 14 720" "leaf 12 19 1000" "fir 3 14 720" "reed 31 14 420" "reed 32 14 420" "grass 9 15 460"; do set -- $a; python3 bush.py $1 $2 $3 $1$2.npz $4 24; done
python3 snowfield.py field.npy 2688 10 && SUN=0 python3 snowfield.py field-sky.npy 2688 6 && LAMPS=1 python3 snowfield.py field-lamp.npy 2688 12
python3 grade.py winter-day autumn-day                                # денні фони; без аргументів усі
python3 grade.py winter-evening winter-night                          # вечірні й нічні окремо
python3 tex.py                                                        # текстури панелей
EQ=1 VAR=e python3 scene.py winter night 0 "$PWD/eq.png" 2.4 16       # eq.png, eq-off.png, eq-wall.png
python3 layer.py eq.png ../equip-winter-night.webp winter             # тінь, трава чи замет біля основи; так само off і wall
python3 afternoon.py equip-winter-day.png ../equip-winter-afternoon.webp winter   # шар після обіду з денного (layer.py вміє писати й png)
python3 dusk.py ../equip-winter-evening.webp                          # лише вечірні шари, один раз: тон під сутінки
```

`equip-*` це обладнання з увімкненим світлом, `off-*` з вимкненим, `wall-*` порожній навіс, ним картка закриває приховане обладнання (усі x 0–1600, y 270–900 на схемі 1600×900). `lamps.py` домальовує три світильники на березі й чотири ліхтарики вздовж доріжки, у `source-summer-day.jpg` вони вже є. `dim-*` це ділянка фону з погашеними вікнами будинку для ночі, її разом зі сценами робить `grade.py`. Обладнання має два набори: `winter` зі снігом і `summer` для решти пір року. Координати приладів і кабелів `scene.py` пише в `eq.json`, розстановка описана в `garden.py`.
