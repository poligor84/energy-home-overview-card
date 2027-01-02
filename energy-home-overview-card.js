/* energy-home-overview-card v0.8.3 — загальний дашборд енергосистеми для Home Assistant.
 * Фон — зображення автора репозиторію; обладнання — власний 3D-рендер (Blender). */
(() => {
const TAG = "energy-home-overview-card", VERSION = "0.8.3";
if (customElements.get(TAG)) return;
const BASE = new URL(".", import.meta.url).href; // зображення лежать поруч із цим файлом
const VER = new URL(import.meta.url).search; // ?v=… ресурсу діє і на зображення

/* ---------- Сенсори: ключ → [підпис, назви в HA для автопошуку] ---------- */
const F = {
  meter_power: ["Потужність сумарна", ["Потужність сума лічильник"], ["sensor.potuzhnist_suma_lichilnik"]],
  meter_l1_power: ["L1 · потужність", ["Deye External CT1 Power"]],
  meter_l2_power: ["L2 · потужність", ["Deye External CT2 Power"]],
  meter_l3_power: ["L3 · потужність", ["Deye External CT3 Power"]],
  grid_l1_voltage: ["L1 · напруга", ["Deye Grid L1 Voltage"]],
  grid_l2_voltage: ["L2 · напруга", ["Deye Grid L2 Voltage"]],
  grid_l3_voltage: ["L3 · напруга", ["Deye Grid L3 Voltage"]],
  meter_l1_current: ["L1 · струм", [], ["sensor.strum_faza_a"]],
  meter_l2_current: ["L2 · струм", [], ["sensor.strum_faza_b"]],
  meter_l3_current: ["L3 · струм", [], ["sensor.strum_faza_c"]],
  grid_frequency: ["Частота", ["Deye Grid Frequency"]],
  grid_connected: ["Стан мережі", ["Deye Grid"]],
  import_today: ["Спожито з мережі сьогодні", ["Deye Today Energy Import"], ["sensor.spozhivannia_daily"]],
  export_today: ["Віддано в мережу сьогодні", ["Deye Today Energy Export"], ["sensor.generatsiia_daily"]],
  import_total: ["Спожито з мережі всього (дані Deye)", ["Deye Total Energy Import"]],
  export_total: ["Віддано в мережу всього (дані Deye)", ["Deye Total Energy Export"]],

  solis_power: ["Потужність AC", ["Solis S5-GC Active Power"]],
  solis_dc_power: ["Потужність DC сумарна", ["Solis S5-GC Total DC Output Power"]],
  solis_dc1_power: ["DC 1 · потужність", ["Solis S5-GC DC Power 1"]],
  solis_dc1_voltage: ["DC 1 · напруга", ["Solis S5-GC DC Voltage 1"]],
  solis_dc1_current: ["DC 1 · струм", ["Solis S5-GC DC Current 1"]],
  solis_dc2_power: ["DC 2 · потужність", ["Solis S5-GC DC Power 2"]],
  solis_dc2_voltage: ["DC 2 · напруга", ["Solis S5-GC DC Voltage 2"]],
  solis_dc2_current: ["DC 2 · струм", ["Solis S5-GC DC Current 2"]],
  solis_dc3_power: ["DC 3 · потужність", ["Solis S5-GC DC Power 3"]],
  solis_dc3_voltage: ["DC 3 · напруга", ["Solis S5-GC DC Voltage 3"]],
  solis_dc3_current: ["DC 3 · струм", ["Solis S5-GC DC Current 3"]],
  solis_r_voltage: ["AC R · напруга", ["Solis AC Voltage R"]],
  solis_s_voltage: ["AC S · напруга", ["Solis AC Voltage S"]],
  solis_t_voltage: ["AC T · напруга", ["Solis AC Voltage T"]],
  solis_frequency: ["Частота AC", ["~solis Solis AC Frequency"]],
  solis_meter_power: ["Лічильник Solis", ["Solis S5-GC Meter AC Active Power Total"]],
  solis_meter_a: ["Лічильник Solis · A", ["Meter AC Voltage A"]],
  solis_meter_b: ["Лічильник Solis · B", ["Meter AC Voltage B"]],
  solis_meter_c: ["Лічильник Solis · C", ["Meter AC Voltage C"]],

  micro_power: ["Потужність AC", ["Micro DEYE Power"]],
  micro_pv_power: ["Потужність PV", ["Micro DEYE PV Power"]],
  micro_pv1: ["PV1", ["Micro DEYE PV1 Power"]],
  micro_pv2: ["PV2", ["Micro DEYE PV2 Power"]],
  micro_pv3: ["PV3", ["Micro DEYE PV3 Power"]],
  micro_pv4: ["PV4", ["Micro DEYE PV4 Power"]],
  micro_voltage: ["Напруга мережі", ["Micro DEYE Grid Voltage"]],
  micro_current: ["Струм мережі", ["Micro DEYE Grid Current"]],
  micro_temperature: ["Температура", ["Micro DEYE Temperature"]],
  micro_today: ["Вироблено сьогодні", ["Micro DEYE Today Production"]],
  micro_total: ["Вироблено всього", ["Micro DEYE Total Production"]],

  fox_power: ["Вихідна потужність", ["~fox Output Power"]],
  fox_feedin: ["Feed-in", ["~fox Feed-in Power"]],
  fox_pv_power: ["Потужність PV", ["~fox PV Power"]],
  fox_pv1_power: ["PV1 · потужність", ["~fox PV1 Power"]],
  fox_pv1_voltage: ["PV1 · напруга", ["~fox PV1 Volt"]],
  fox_pv1_current: ["PV1 · струм", ["~fox PV1 Current"]],
  fox_pv2_power: ["PV2 · потужність", ["~fox PV2 Power"]],
  fox_pv2_voltage: ["PV2 · напруга", ["~fox PV2 Volt"]],
  fox_pv2_current: ["PV2 · струм", ["~fox PV2 Current"]],
  fox_voltage: ["Напруга мережі", ["~fox R Volt"]],
  fox_current: ["Струм мережі", ["~fox R Current"]],
  fox_frequency: ["Частота", ["~fox R Frequency"]],
  fox_today: ["Вироблено сьогодні", ["~fox Daily generated energy"]],
  fox_total: ["Вироблено всього", ["~fox Cumulative power generation"]],

  deye_power: ["Потужність інвертора", ["Deye Power"]],
  deye_internal_power: ["На вводі Grid (внутрішні CT)", ["Deye Internal Power"]],
  deye_internal_l1: ["Внутрішній CT1", ["Deye Internal CT1 Power"]],
  deye_internal_l2: ["Внутрішній CT2", ["Deye Internal CT2 Power"]],
  deye_internal_l3: ["Внутрішній CT3", ["Deye Internal CT3 Power"]],
  deye_ups_power: ["Вихід UPS / Backup", ["Deye Load UPS Power"]],
  deye_losses: ["Втрати", ["Deye Power losses"]],
  deye_pv_power: ["Потужність PV", ["Deye PV Power"]],
  deye_pv1_power: ["PV1 · потужність", ["Deye PV1 Power"]],
  deye_pv1_voltage: ["PV1 · напруга", ["Deye PV1 Voltage"]],
  deye_pv1_current: ["PV1 · струм", ["Deye PV1 Current"]],
  deye_pv2_power: ["PV2 · потужність", ["Deye PV2 Power"]],
  deye_pv2_voltage: ["PV2 · напруга", ["Deye PV2 Voltage"]],
  deye_pv2_current: ["PV2 · струм", ["Deye PV2 Current"]],
  deye_temperature: ["Температура радіатора", ["Deye Temperature"]],
  deye_dc_temperature: ["Температура DC", ["Deye DC Temperature"]],
  deye_import_today: ["Імпорт сьогодні", ["Deye Today Energy Import"], ["sensor.deye_today_energy_import"]],
  deye_export_today: ["Експорт сьогодні", ["Deye Today Energy Export"], ["sensor.deye_today_energy_export"]],
  deye_today: ["Вироблено сьогодні", ["Deye Today Production"]],
  deye_total: ["Вироблено всього", ["Deye Total Production"]],

  battery_power: ["Потужність (+ розряд)", ["Deye Battery Power"]],
  battery_soc: ["Заряд · SOC", ["Deye Battery"]],
  battery_voltage: ["Напруга", ["Deye Battery Voltage"], ["sensor.deye_battery_voltage"]],
  battery_current: ["Струм", ["Deye Battery Current"]],
  battery_temperature: ["Температура", ["Deye Battery Temperature"]],
  battery_charge_today: ["Заряджено сьогодні", ["Deye Today Battery Charge"]],
  battery_discharge_today: ["Розряджено сьогодні", ["Deye Today Battery Discharge"]],

  msb_power: ["Потужність", ["Solar charging controller Живлення", "Solar charging controller Power"]],
  msb_mode: ["Режим заряду", ["Solar charging controller Charge mode"]],
  msb_solar_voltage: ["Напруга панелей", ["Solar charging controller Solar voltage"]],
  msb_battery_voltage: ["Напруга акумулятора", ["Solar charging controller Battery voltage"]],
  msb_current: ["Струм", ["Solar charging controller Струм", "Solar charging controller Current"]],
  msb_temperature: ["Температура", ["Solar charging controller Температура", "Solar charging controller Temperature"]],
  msb_total: ["Вироблено всього", ["Solar charging controller Енергія", "Solar charging controller Energy"]],

  home_power: ["Споживання (власний сенсор)", []],
  load_power: ["Споживання за даними Deye", ["Deye Load Power"]],
  load_l1_power: ["L1 · потужність", ["Deye Load L1 Power"]],
  load_l1_voltage: ["L1 · напруга", ["Deye Load L1 Voltage"]],
  load_l2_power: ["L2 · потужність", ["Deye Load L2 Power"]],
  load_l2_voltage: ["L2 · напруга", ["Deye Load L2 Voltage"]],
  load_l3_power: ["L3 · потужність", ["Deye Load L3 Power"]],
  load_l3_voltage: ["L3 · напруга", ["Deye Load L3 Voltage"]],
  load_today: ["Спожито сьогодні", ["Deye Today Load Consumption"]],

  heat_boiler_1: ["Бойлер 1", ["Бойлер 1", "Бойлер1"]],
  heat_boiler_2: ["Бойлер 2", ["Бойлер 2", "Бойлер2"]],
  heat_gas: ["Газовий котел", ["Газовий котел"]],
  heat_t1: ["Т1 · суміш, ТВ котел", ["T1-суміш.ТВ.кот"]],
  heat_t2: ["Т2 · ТВ котел", ["T2-ТВ.кот"]],
  heat_t3: ["Т3 · приміщення", ["T3-приміщ."]],
  heat_t4: ["Т4 · суміш опалення", ["T4-оп.суміш"]],
  heat_battery: ["Батарея контролера Ionsot", ["Ionsot Батарея"]],
};
const keys = (...prefixes) => Object.keys(F).filter(k => prefixes.some(p => k.startsWith(p)));
// Режими MakeSkyBlue, як їх називає Tuya Local: коротко для таблички й повністю для вікна показників.
const MSB_MODE = { standby:["очікує", "очікування"], "constant current":["CC", "сталий струм (CC)"], "constant voltage":["CV", "стала напруга (CV)"], mppt:["MPPT", "MPPT"], "floating charge":["підтримка", "підтримувальний заряд"] };
// Окремі батареї (JK BMS). Залишок = заряд × ємність, якщо немає власного сенсора залишку в кВт·год.
// Ємність: число з налаштувань або А·год із BMS × номінальна напруга.
const PACKS = [1, 2, 3, 4, 5, 6], PACK_V = 48;
const jk = (x, end) => `sensor.jk_bms_bt_${x}_jk_bms_bt_${x}_${end}`, JK = ["li_on", "105", "10", "280"];
for (const i of PACKS) {
  F[`pack${i}_soc`] = [`Батарея ${i}: заряд, %`, [], [`sensor.bms_0${i}_true_soc`]];
  F[`pack${i}_ah`] = [`Батарея ${i}: ємність, А·год`, [], JK[i - 1] ? [jk(JK[i - 1], "total_battery_capacity_setting")] : []];
  F[`pack${i}_energy`] = [`Батарея ${i}: залишок, кВт·год`, []];
}
const DEV = {
  meter: ["Загальний лічильник", keys("meter_", "grid_", "import_", "export_")],
  solis: ["Solis S5-GC", keys("solis_")],
  micro: ["Мікроінвертор Deye", keys("micro_")],
  fox: ["Мікроінвертор Fox", keys("fox_")],
  deye: ["Гібридний Deye", keys("deye_")],
  battery: ["Акумулятор", keys("battery_")],
  msb: ["MakeSkyBlue", keys("msb_")],
  home: ["Будинок", keys("home_", "load_")],
  heat: ["Котельня", keys("heat_")],
};
// Прилади під навісом: центр таблички x, y, її масштаб (далі — дрібніше) і верх зони натискання.
const NP = { solis:[102, 574, 0.92, 317], micro:[240, 562, 0.86, 312], fox:[368, 551, 0.83, 306], deye:[491, 541, 0.8, 302], battery:[610, 530, 0.74, 297], msb:[715, 522, 0.68, 293] };
// Що закрити, коли прилад приховано: панелі на даху (x від, до) і сам прилад на стіні (x від, до).
const AREA = { solis:[26, 189, 40, 162], micro:[189, 308, 162, 308], fox:[316, 424, 314, 430], msb:[674, 756, 654, 768] };
const MX = 1084;
// Червоний: з мережі. Зелений: генерація та віддача. Бурштиновий: розряд акумулятора й тепло.
const AMBER = "#ffbe45", GREEN = "#7dee98", RED = "#ff6f61", INK = "#f3f7fb";

const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;" }[c]));
const nf = (v, d) => v.toLocaleString("uk-UA", { minimumFractionDigits:d, maximumFractionDigits:d });
const pw = v => v == null ? "—" : Math.abs(v) < 999.5 ? `${nf(Math.round(v) || 0, 0)} Вт` : `${nf(v / 1000, 2)} кВт`;
const UNIT = { W:"Вт", kW:"кВт", V:"В", A:"А", Hz:"Гц", kWh:"кВт·год", MWh:"МВт·год", Wh:"Вт·год" };
const DEAD = ["unavailable", "unknown", "none", ""];

const same = s => String(s ?? "").trim().toLowerCase().replace(/[авеікмнорстух]/g, c => "abeikmhopctyx"["авеікмнорстух".indexOf(c)]);
const SEASONS = [["auto", "Авто"], ["winter", "Зима"], ["spring", "Весна"], ["summer", "Літо"], ["autumn", "Осінь"]];
const LIGHTS = [["auto", "За годинником"], ["on", "Горить завжди"], ["off", "Вимкнено"]];
const TIMES = [["auto", "Авто"], ["day", "До обіду"], ["afternoon", "Після обіду"], ["evening", "Вечір"], ["night", "Ніч"]];
const STORE = "energy-home-overview-card.view";
// «23:30», «23:30:00», 23.5 або 1410 (так YAML читає 23:30 без лапок) → години.
// Сонце над Києвом: висота в градусах і години (схід, захід, межі громадянських сутінків) для заданої доби.
const KYIV = { lat:50.4501, lon:30.5234, tz:"Europe/Kiev" }; // стара назва зони, її знають усі браузери
const sunHeight = ms => {
  const rad = Math.PI / 180, d = ms / 864e5 - 10957.5, g = (357.529 + .98560028 * d) * rad, L = (280.459 + .98564736 * d + 1.915 * Math.sin(g) + .02 * Math.sin(2 * g)) * rad, e = 23.439 * rad;
  const ra = Math.atan2(Math.cos(e) * Math.sin(L), Math.cos(L)), dec = Math.asin(Math.sin(e) * Math.sin(L)), H = (280.46062 + 360.98564737 * d + KYIV.lon) * rad - ra;
  return Math.asin(Math.sin(KYIV.lat * rad) * Math.sin(dec) + Math.cos(KYIV.lat * rad) * Math.cos(dec) * Math.cos(H)) / rad;
};
const sunCache = {};
const sunHours = (ms, t) => { // t — поточна година в Києві
  const start = Math.round((ms - t * 36e5) / 6e4) * 6e4, key = Math.round(start / 36e5);
  if (sunCache.key === key) return sunCache.v;
  const v = {}; let prev = sunHeight(start);
  for (let m = 1; m <= 1440; m++) {
    const h = sunHeight(start + m * 6e4);
    for (const [lim, up, down] of [[-.833, "rise", "set"], [-6, "dawn", "dusk"]]) { if (prev < lim && h >= lim) v[up] = m / 60; if (prev >= lim && h < lim) v[down] = m / 60; }
    prev = h;
  }
  sunCache.key = key; return sunCache.v = v;
};
const hhmm = h => { const m = Math.round(h * 60) % 1440; return `${String(Math.floor(m / 60)).padStart(2, "0")}:${String(m % 60).padStart(2, "0")}`; };
const hour = v => {
  if (v == null || v === "") return null;
  if (typeof v === "number") return Number.isFinite(v) && v >= 0 ? (v > 24 ? v / 60 : v) % 24 : null;
  const m = String(v).match(/^(\d{1,2})(?::(\d{2}))?(?::\d{2})?$/); return m && +m[1] < 25 && +(m[2] ?? 0) < 60 ? (+m[1] + (m[2] ?? 0) / 60) % 24 : null;
};
class EnergyOverviewCard extends HTMLElement {
  static getStubConfig() { return { type:`custom:${TAG}` }; }
  static getConfigForm() {
    const ent = name => ({ name, selector:{ entity:{} } });
    const group = (name, title, list, icon) => ({ type:"expandable", name, title, icon, flatten:true, schema:list });
    const icons = { meter:"mdi:meter-electric", solis:"mdi:solar-power", micro:"mdi:solar-panel", fox:"mdi:solar-panel", deye:"mdi:home-battery", battery:"mdi:battery", msb:"mdi:solar-power-variant", home:"mdi:home-lightning-bolt", heat:"mdi:water-boiler" };
    const labels = {
      title:"Заголовок", season:"Пора року", scene:"Час доби", invert_meter:"Лічильник: змінити знак (плюс має означати споживання)",
      invert_battery:"Акумулятор: змінити знак (плюс має означати розряд)", micro_on_gen_port:"Мікроінвертор Deye підключено до порту GEN",
      fox_on_gen_port:"Мікроінвертор Fox підключено до порту GEN", voltage_min:"Нижня межа напруги, В", voltage_max:"Верхня межа напруги, В",
      loads:"Споживачі та інші сутності під сценою", hide:"Приховати обладнання", animation:"Анімація потоків", auto_lamps:"Вимикати світло над приладами, які не працюють", hide_idle:"Прибирати табличку неактивного приладу", solid_temp:"Вогонь у твердопаливному котлі, коли він гарячіший за", lights:"Світло в хаті вночі", lights_off:"Вимкнути світло в хаті о", lights_on:"Увімкнути світло в хаті о",
      day_start:"«До обіду» починається о", afternoon_start:"«Після обіду» починається о", evening_start:"«Вечір» починається о", night_start:"«Ніч» починається о",
      view_menu:"Меню вигляду на картці (натискання на годинник)",
    };
    const pick = options => ({ select:{ mode:"dropdown", options:options.map(([value, label]) => ({ value, label })) } });
    return {
      schema:[
        { name:"title", selector:{ text:{} } },
        group("look", "Вигляд", [
          { name:"season", selector:pick(SEASONS) },
          { name:"scene", selector:pick(TIMES) },
          ...["day_start", "afternoon_start", "evening_start", "night_start"].map(name => ({ name, selector:{ time:{ no_second:true } } })),
          { name:"view_menu", selector:{ boolean:{} } },
          { name:"animation", selector:{ boolean:{} } },
          { name:"lights", selector:pick(LIGHTS) },
          ...["lights_off", "lights_on"].map(name => ({ name, selector:{ time:{ no_second:true } } })),
          { name:"auto_lamps", selector:{ boolean:{} } }, { name:"hide_idle", selector:{ boolean:{} } },
          { name:"solid_temp", selector:{ number:{ min:20, max:90, step:1, mode:"box", unit_of_measurement:"°C" } } },
          { name:"hide", selector:{ select:{ multiple:true, options:["solis", "micro", "fox", "msb", "heat"].map(value => ({ value, label:DEV[value][0] })) } } },
        ], "mdi:palette"),
        group("logic", "Знаки, підключення, межі", [
          { name:"invert_meter", selector:{ boolean:{} } }, { name:"invert_battery", selector:{ boolean:{} } },
          { name:"micro_on_gen_port", selector:{ boolean:{} } }, { name:"fox_on_gen_port", selector:{ boolean:{} } },
          { name:"voltage_min", selector:{ number:{ min:150, max:230, mode:"box" } } }, { name:"voltage_max", selector:{ number:{ min:230, max:290, mode:"box" } } },
        ], "mdi:tune"),
        group("packs", "Окремі батареї", PACKS.flatMap(i => [
          { name:`pack${i}_name`, selector:{ text:{} } }, { name:`pack${i}_soc`, selector:{ entity:{ domain:"sensor" } } },
          { name:`pack${i}_capacity`, selector:{ number:{ min:0, max:200, step:.1, mode:"box", unit_of_measurement:"кВт·год" } } }, { name:`pack${i}_ah`, selector:{ entity:{ domain:"sensor" } } }, { name:`pack${i}_energy`, selector:{ entity:{ domain:"sensor" } } },
        ]), "mdi:battery-high"),
        ...Object.entries(DEV).map(([id, [title, list]]) => group(`dev_${id}`, title, list.map(ent), icons[id])),
        { name:"loads", selector:{ entity:{ multiple:true } } },
      ],
      computeLabel:s => labels[s.name] ?? s.name.replace(/^pack(\d)_(name|capacity)$/, (_, i, k) => k === "name" ? `Батарея ${i}: назва` : `Батарея ${i}: повна ємність`).match(/^Батарея .*/)?.[0] ?? F[s.name]?.[0] ?? s.title ?? s.name,
      computeHelper:s => /^pack/.test(s.name) ? ({ energy:"Необов’язково: без нього рахуємо заряд × ємність", soc:"Порожньо = знайти автоматично", ah:"Порожньо = знайти автоматично", capacity:`Порожньо = А·год із BMS × ${PACK_V} В` }[s.name.split("_")[1]] ?? "") : F[s.name] ? "Порожньо = знайти автоматично за назвою"
        : { day_start:"Порожньо = схід сонця в Києві", afternoon_start:"Порожньо = 12:00", evening_start:"Порожньо = захід сонця в Києві", night_start:"Порожньо = кінець сутінків у Києві", lights_off:"Порожньо = 23:00", lights_on:"Порожньо = 06:00", solid_temp:"Порожньо = 40 °C, датчик Т2 · ТВ котел", hide_idle:"Типово увімкнено; прилад і далі можна натиснути", view_menu:"Вибір у меню зберігається лише в цьому браузері" }[s.name],
    };
  }

  setConfig(config) {
    if (!config) throw new Error("Немає конфігурації");
    if (config.loads && !Array.isArray(config.loads)) throw new Error("loads має бути списком сутностей");
    if (config.hide && !Array.isArray(config.hide)) throw new Error("hide має бути списком");
    this.config = config; this.ids = null; this.sceneKey = "";
    // Вибір з меню діє, доки в налаштуваннях картки не змінили пору року чи час доби.
    this.sig = `${config.season ?? "auto"}|${config.scene ?? "auto"}`; this.view = {};
    if (config.view_menu !== false) try { const v = JSON.parse(localStorage.getItem(STORE)); if (v?.sig === this.sig) this.view = v; } catch {}
    if (this._hass) this.hass = this._hass;
  }
  getCardSize() { return 12; }
  getGridOptions() { return { columns:"full", min_columns:6 }; }
  connectedCallback() {
    this.timer = setInterval(() => this.refresh(), 10000);
    this.ro = new ResizeObserver(([e]) => this.toggleAttribute("narrow", e.contentRect.width < 860));
    this.ro.observe(this); this.refresh();
  }
  disconnectedCallback() { clearInterval(this.timer); this.ro?.disconnect(); }
  set hass(hass) {
    this._hass = hass;
    if (!this.config) return;
    const count = Object.keys(hass.states).length;
    if (!this.ids || count !== this.count) { this.count = count; this.bind(); }
    const watched = [...Object.values(this.ids), ...(this.config.loads ?? []).map(x => x.entity ?? x), "sun.sun"];
    const next = watched.map(id => hass.states[id]);
    if (this.last && this.sceneKey && next.every((s, i) => s === this.last[i]) && next.length === this.last.length) return;
    this.last = next; this.refresh();
  }

  /* ---------- Автопошук: спершу YAML, потім відомий ID, потім точна назва ---------- */
  bind() {
    const states = this._hass.states, byName = new Map();
    for (const s of Object.values(states)) {
      if (!/^(sensor|binary_sensor|switch|input_boolean|climate|water_heater)\./.test(s.entity_id)) continue;
      const n = same(s.attributes?.friendly_name);
      if (n) byName.set(n, [...(byName.get(n) ?? []), s.entity_id]);
    }
    this.ids = {};
    for (const [key, [, names, known = []]] of Object.entries(F)) {
      if (this.config[key]) { this.ids[key] = this.config[key]; continue; }
      let id = known.find(x => states[x]);
      for (const raw of names) {
        if (id) break;
        // «~марка Назва»: якщо точного збігу немає, шукаємо закінчення назви серед сутностей цієї марки.
        const brand = raw.match(/^~(\S+) /)?.[1], name = same(brand ? raw.slice(brand.length + 2) : raw);
        let hits = byName.get(name) ?? [];
        if (brand && hits.length !== 1) hits = [...byName].filter(([n, l]) => n.endsWith(` ${name}`) && (n.includes(same(brand)) || l[0].includes(brand))).flatMap(([, l]) => l);
        if (key === "grid_connected") hits = hits.filter(x => x.startsWith("binary_sensor."));
        else if (!/^heat_(boiler|gas)/.test(key)) hits = hits.filter(x => x.startsWith("sensor."));
        if (hits.length === 1) id = hits[0];
      }
      if (id) this.ids[key] = id;
    }
  }
  st(key) { return this._hass.states[this.ids[key]]; }
  num(key) {
    const s = this.st(key);
    if (!s || DEAD.includes(String(s.state).toLowerCase())) return null;
    const v = Number(s.state);
    if (!Number.isFinite(v)) return null;
    const u = s.attributes?.unit_of_measurement;
    return u === "kW" || u === "кВт" ? v * 1000 : u === "MW" ? v * 1e6 : v;
  }

  isOn(key) {
    const s = this.st(key); if (!s || DEAD.includes(String(s.state).toLowerCase())) return null;
    if (s.attributes?.hvac_action) return s.attributes.hvac_action === "heating";
    const w = this.num(key); if (w != null) return w > 20;
    return !["off", "idle", "standby", "false"].includes(String(s.state).toLowerCase());
  }

  /* ---------- Розрахунок балансу ---------- */
  model() {
    const n = k => this.num(k), c = this.config, hidden = new Set(c.hide ?? []);
    const sum = (...a) => { const b = a.filter(x => x != null); return b.length ? b.reduce((x, y) => x + y, 0) : null; };
    const sun = this._hass.states["sun.sun"], el = Number(sun?.attributes?.elevation ?? NaN);
    const sunUp = Number.isFinite(el) ? el > 6 : sun?.state !== "below_horizon"; // до 6° над обрієм інвертори вже або ще сплять
    const volts = [1, 2, 3].map(i => n(`grid_l${i}_voltage`)), flag = this.st("grid_connected")?.state;
    const known = volts.filter(v => v != null);
    const grid = flag === "off" ? "off" : flag === "on" ? "on" : known.length ? (Math.max(...known) > 80 ? "on" : "off") : "unknown";
    let meter = n("meter_power");
    const phases = [1, 2, 3].map(i => n(`meter_l${i}_power`));
    if (meter != null && c.invert_meter) meter = -meter;
    let meterFrom = "meter";
    if (meter == null && phases.every(p => p != null)) { meter = sum(...phases); meterFrom = "ct"; }
    if (grid === "off") meter = 0;

    const src = {
      solis:n("solis_power"),
      micro:n("micro_power") ?? n("micro_pv_power"),
      fox:n("fox_power") ?? n("fox_pv_power"),
      msb:n("msb_power"),
    };
    const status = {}, lost = [];
    for (const id of Object.keys(src)) {
      if (hidden.has(id)) { src[id] = null; continue; }
      if (src[id] != null) status[id] = src[id] > 5 ? "gen" : "idle";
      else if (!this.ids[`${id}_power`]) status[id] = "unbound";
      else { status[id] = sunUp ? "lost" : "sleep"; if (sunUp && id !== "msb") lost.push(DEV[id][0]); }
    }
    const pv = n("deye_pv_power") ?? sum(n("deye_pv1_power"), n("deye_pv2_power"));
    const ups = n("deye_ups_power"), inv = n("deye_power"), internal = n("deye_internal_power");
    // Те, що Deye віддає (+) у шину або бере (−) з неї, без виходу UPS.
    const deyeBus = internal != null ? -internal : inv != null ? inv - (ups ?? 0) : null;
    let bat = n("battery_power"); if (bat != null && c.invert_battery) bat = -bat;
    const onBus = {
      solis:src.solis ?? 0,
      micro:c.micro_on_gen_port ? 0 : src.micro ?? 0,
      fox:c.fox_on_gen_port ? 0 : src.fox ?? 0,
      deye:deyeBus ?? 0,
    };
    const site = onBus.solis + onBus.micro + onBus.fox + onBus.deye;
    const own = n("home_power");
    const home = own ?? (meter == null || deyeBus == null ? n("load_power") : Math.max(0, meter + site + (ups ?? 0)));
    const gen = sum(pv, src.solis, src.micro, src.fox, src.msb);
    const batNet = bat == null ? null : bat - (src.msb ?? 0);
    const auto = home > 20 && meter != null ? Math.round(100 * Math.min(1, Math.max(0, 1 - Math.max(0, meter) / home))) : null;
    const soc0 = n("battery_soc"), bv = n("battery_voltage"); // рівно 0 % за нормальної напруги означає, що SOC не рахується
    return { grid, volts, phases, meter, meterFrom, src, status, lost, pv, ups, deyeBus, bat, batNet, onBus, site, home, own, gen, auto, sunUp,
      soc:soc0 === 0 && !(bv < 44) ? null : soc0, bv, hz:n("grid_frequency") };
  }

  scene() {
    const ms = +(this.now?.() ?? new Date());
    const p = Object.fromEntries(new Intl.DateTimeFormat("en-GB", { timeZone:KYIV.tz, month:"numeric", hour:"numeric", minute:"numeric", hourCycle:"h23" }).formatToParts(ms).map(x => [x.type, +x.value]));
    const pick = (list, ...v) => { const x = v.find(x => list.some(([k]) => k === x)); return x === "auto" ? null : x; };
    const season = pick(SEASONS, this.view.season, this.config.season) ?? ["winter", "spring", "summer", "autumn"][Math.floor(p.month % 12 / 3)];
    const t = p.hour + p.minute / 60, c = this.config, sun = sunHours(ms, t);
    // Без власних годин у налаштуваннях: світанок, схід, полудень, захід і кінець сутінків за Києвом.
    const ds = hour(c.day_start) ?? sun.rise, as = hour(c.afternoon_start) ?? 12, es = hour(c.evening_start) ?? sun.set, ns = hour(c.night_start) ?? Math.max(sun.dusk, es), dawn = Math.min(sun.dawn, ds);
    const within = (from, to) => from <= to ? t >= from && t < to : t >= from || t < to;
    const auto = () => within(ds, es) ? (within(as, es) ? "afternoon" : "day") : (es !== ns && within(es, ns)) || within(dawn, ds) ? "evening" : "night";
    const time = pick(TIMES, this.view.scene, c.scene) ?? auto();
    const dark = time === "night" || time === "evening", v = this.view, off = v.lights_off || c.lights_off || "23:00", on = v.lights_on || c.lights_on || "06:00", mode = v.lights ?? c.lights ?? "auto";
    return { season, time, dark, sun, off, on, unlit:time === "night" && (mode === "off" || mode === "auto" && hour(off) !== hour(on) && within(hour(off), hour(on))) };
  }

  /* ---------- Малювання ---------- */
  build(sc) {
    const d = sc.dark, hide = new Set(this.config.hide ?? []), key = `${sc.season}-${sc.time}`, eq = `${sc.season === "winter" ? "winter" : "summer"}-${sc.time}`, bg = `${BASE}scene-${key}.${key === "summer-day" ? "jpg" : "webp"}${VER}`;
    const wire = (id, kind, path) => `<g class="wire ${kind}" data-w="${id}"><path class="base" d="${path}"/><path class="flow" d="${path}"/></g>`;
    const plate = (id, x, y, width) => `<rect class="plate" x="${x - width / 2}" y="${y}" width="${width}" height="88" rx="12"/>
      <text class="n" x="${x}" y="${y + 22}">${esc({ micro:"Мікро Deye", fox:"Мікро Fox", deye:"Гібрид Deye" }[id] ?? DEV[id][0])}</text>
      <text class="v" x="${x}" y="${y + 52}" data-v="${id}"></text><text class="s" x="${x}" y="${y + 76}" data-s="${id}"></text>`;
    const dev = (id, body) => `<g class="dev" data-dev="${id}" role="button" tabindex="0" aria-label="${esc(DEV[id][0])}: докладно">${body}</g>`;
    // Приховане обладнання закриваємо тим самим місцем порожнього фону.
    const cover = id => { const [a, b, x, z] = AREA[id]; return `<filter id="f-${id}" x="-20%" width="140%" y="-20%" height="140%"><feGaussianBlur stdDeviation="1.2"/></filter><mask id="k-${id}" maskUnits="userSpaceOnUse" x="0" y="285" width="810" height="375"><g fill="#fff" filter="url(#f-${id})"><rect x="${a}" y="288" width="${b - a}" height="106"/><rect x="${x}" y="390" width="${z - x}" height="${NP[id][1] + NP[id][2] * 44 - 390}"/></g></mask><g mask="url(#k-${id})"><image href="${bg}" x="0" y="0" width="1600" height="900"/><image href="${BASE}wall-${eq}.webp${VER}" x="0" y="270" width="1600" height="630"/></g>`; };
    const col = id => hide.has(id) ? cover(id) : dev(id, `<rect class="hit" x="${NP[id][0]-NP[id][2]*74}" y="${NP[id][3]}" width="${148*NP[id][2]}" height="${NP[id][1]+40-NP[id][3]}"/><g transform="translate(${NP[id][0]} ${NP[id][1]}) scale(${NP[id][2]})" data-plate="${id}">${plate(id, 0, -44, 146)}</g>`);
    const kpi = ["Генерація", "Споживання", "Мережа", "Акумулятор", "Без мережі"].map((t, i) => `<g data-k="${i}"><text class="kn" x="${370 + i * 250}" y="34">${t}</text><text class="kv" x="${370 + i * 250}" y="73" data-kv="${i}"></text></g>`).join("");
    const m0 = MX - 105;
    const meter = dev("meter", `<rect class="hit" x="${m0}" y="232" width="210" height="376"/>
      <text class="mt" x="${MX}" y="264">Загальний лічильник</text>
      <rect x="${m0 + 17}" y="281" width="176" height="230" rx="6" fill="${d ? "#b9e3c2" : "#c5d3bd"}"/><path d="M${m0 + 17} 281h176v60l-176 90z" fill="#fff" opacity=".13"/>
      <text class="lcd big" x="${MX}" y="327" data-m="p"></text><g data-zap class="zap" style="--mx:${MX}px"><path class="spark" d="M9 -37L-23 6H-4L-10 37L23 -8H4L16 -37z" fill="#ffd23c" stroke="#17251b" stroke-width="4" stroke-linejoin="round"/></g><text class="lcd dir" x="${MX}" y="352" data-m="dir"></text>
      ${[0, 1, 2].map(i => { const y = 384 + i * 45; return `<text class="lcd l" x="${m0 + 27}" y="${y}">L${i + 1}</text><text class="lcd u" x="${m0 + 55}" y="${y}" data-m="u${i}"></text><text class="lcd w" x="${m0 + 184}" y="${y}" data-m="w${i}"></text><text class="lcd w a" x="${m0 + 184}" y="${y + 21}" data-m="a${i}"></text>
        <rect data-m="t${i}" x="${m0 + 28}" y="${y + 11}" width="156" height="7" rx="3.5" fill="#17251b" opacity=".16" class="ph"/><rect data-m="b${i}" x="${m0 + 28}" y="${y + 11}" width="0" height="7" rx="3.5" fill="#17251b" class="ph"/>`; }).join("")}
      <text class="lcd big1 arr" x="${MX}" y="345" data-m="arr"></text><text class="lcd big1" x="${MX}" y="422" data-m="n1"></text><text class="lcd big2" x="${MX}" y="478" data-m="n2"></text>
      <circle class="led" cx="${m0 + 30}" cy="545" r="6"/><text class="mt sm" x="${m0 + 43}" y="550" style="text-anchor:start" data-m="led"></text>
      <text class="mt sm" x="${MX}" y="571" data-m="imp"></text><text class="mt sm" x="${MX}" y="591" data-m="exp"></text>`);
    // Сцена з вимкненими лампами проявляється лише над приладами, які нічого не роблять.
    const ids = Object.keys(NP), edge = i => i === 0 ? -20 : i === ids.length ? 830 : (NP[ids[i - 1]][0] + NP[ids[i]][0]) / 2;
    const lamps = ids.map((id, i) => `<rect class="lamp" data-off="${id}" x="${edge(i)}" y="260" width="${edge(i + 1) - edge(i) + .5}" height="420"/>`).join("");
    return `<ha-card><div class="stage ${d ? "dark" : "light"}"><div class="far" style="background-image:url(${bg})"></div>
      <svg viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid meet" role="group" aria-label="Схема енергосистеми"><image href="${bg}" x="0" y="0" width="1600" height="900"/>${sc.time === "night" ? `<image class="dim" href="${BASE}dim-${key}.webp${VER}" x="${640 / .84}" y="${140 / .84}" width="${704 / .84}" height="${380 / .84}" preserveAspectRatio="none"/>` : ""}<image href="${BASE}equip-${eq}.webp${VER}" x="0" y="270" width="1600" height="630"/>
        ${sc.season === "winter" ? `<radialGradient id="sm"><stop offset="0" stop-color="${sc.time === "night" ? "#a3afc6" : sc.time === "evening" ? "#d9c4d2" : "#6f7782"}" stop-opacity=".9"/><stop offset=".55" stop-color="${sc.time === "night" ? "#8b98b3" : sc.time === "evening" ? "#c0a9be" : "#868e99"}" stop-opacity=".5"/><stop offset="1" stop-color="#8794ab" stop-opacity="0"/></radialGradient><g class="smoke" transform="translate(1425 190)">${Array.from({ length:16 }, (_, i) => `<circle class="s${i % 3}" r="8" fill="url(#sm)" style="--i:${i}"/>`).join("")}</g>` : ""}
        <filter id="lf" x="-5%" width="110%" y="-20%" height="140%"><feGaussianBlur stdDeviation="9 0"/></filter>
        <mask id="lm" maskUnits="userSpaceOnUse" x="0" y="285" width="810" height="375"><g filter="url(#lf)">${lamps}</g></mask>
        <image href="${BASE}off-${eq}.webp${VER}" x="0" y="270" width="1600" height="630" preserveAspectRatio="none" mask="url(#lm)"/>
        <clipPath id="mt"><path clip-rule="evenodd" d="M-300 0H1900V900H-300zM1268.8 458V777L1286 784.5H1464V458zM1411.5 784V850H1427V784z"/></clipPath><g clip-path="url(#mt)">${hide.has("solis") ? "" : wire("solis","ac","M141.8 604.5L141.8 626.8")}
          ${hide.has("micro") ? "" : wire("micro","ac","M275.0 591.9L275.0 613.4")}
          ${hide.has("fox") ? "" : wire("fox","ac","M399.5 580.1L399.5 600.9")}
          ${wire("deye","ac","M496.2 570.9L496.2 591.1")}
          ${wire("bus1","bus","M141.8 626.8L275.0 613.4")}
          ${wire("bus2","bus","M275.0 613.4L399.5 600.9")}
          ${wire("bus3","bus","M399.5 600.9L496.2 591.1")}
          ${wire("bus4","bus","M496.2 591.1L801.9 560.3L813.7 559.1L813.7 571.0L1015.3 536.5L1235.7 592.2L1290 605.4")}
          ${wire("home0","core","M1290 593.5L1236.7 583.8L1016.3 529.5L889.9 498.6L889.7 453.3")}
          ${wire("ups1","ups","M540.3 565.3L540.3 571.9L805.6 546.4L825.6 547.5L874.1 498.6L873.8 453.3")}
          ${wire("grid","ac","M1529.4 324.6L1529.4 801.1L1391.4 801.1L1391.4 788")}
          ${wire("bat","dc","M533.4 461.9L568.6 459.8")}
          ${hide.has("msb") ? "" : wire("msb","dc","M690.5 452.2L650.5 454.7")}
          </g><rect data-soc="0" x="581.8" y="416.6" width="4.2" height="6.2"/><rect data-soc="1" x="587.2" y="416.3" width="4.2" height="6.2"/><rect data-soc="2" x="592.6" y="416.0" width="4.2" height="6.2"/><rect data-soc="3" x="598.0" y="415.8" width="4.2" height="6.2"/><rect data-soc="4" x="603.4" y="415.5" width="4.2" height="6.2"/><rect data-soc="5" x="581.8" y="436.7" width="4.2" height="6.2"/><rect data-soc="6" x="587.2" y="436.4" width="4.2" height="6.2"/><rect data-soc="7" x="592.6" y="436.1" width="4.2" height="6.2"/><rect data-soc="8" x="598.0" y="435.8" width="4.2" height="6.2"/><rect data-soc="9" x="603.4" y="435.5" width="4.2" height="6.2"/><rect data-soc="10" x="581.8" y="456.8" width="4.2" height="6.2"/><rect data-soc="11" x="587.2" y="456.4" width="4.2" height="6.2"/><rect data-soc="12" x="592.6" y="456.1" width="4.2" height="6.2"/><rect data-soc="13" x="598.0" y="455.8" width="4.2" height="6.2"/><rect data-soc="14" x="603.4" y="455.5" width="4.2" height="6.2"/><rect data-soc="15" x="581.8" y="476.9" width="4.2" height="6.2"/><rect data-soc="16" x="587.2" y="476.5" width="4.2" height="6.2"/><rect data-soc="17" x="592.6" y="476.2" width="4.2" height="6.2"/><rect data-soc="18" x="598.0" y="475.8" width="4.2" height="6.2"/><rect data-soc="19" x="603.4" y="475.4" width="4.2" height="6.2"/>
        ${Object.keys(NP).sort((a, b) => hide.has(b) - hide.has(a)).map(col).join("")}
        <g transform="translate(444.94 263.07) scale(0.8574)">${meter}</g>
        ${dev("home", `<rect class="hit" x="868.6" y="296.6" width="234.4999999999999" height="95"/><rect class="hit" x="1170" y="200" width="310" height="180"/>${plate("home", 1294, 106, 212)}`)}
        <circle data-avr cx="881" cy="443" r="5.5" stroke="#0c1218" stroke-width="2"/>
        ${hide.has("heat") ? "" : dev("heat", `<rect class="hit" x="912.3" y="386.6" width="184.5" height="111.59999999999997"/><g transform="translate(-408 -620)"><rect class="plate" x="1284" y="726" width="304" height="156" rx="12"/>
          <text class="n" x="1300" y="750" style="text-anchor:start">Котельня</text><text class="s" x="1572" y="750" style="text-anchor:end" data-h="bat"></text>
          ${[["heat_t1", "Суміш ТВ"], ["heat_t2", "ТВ котел"], ["heat_t3", "Кімната"], ["heat_t4", "Опалення"]].map(([k, t], i) => { const x = 1300 + (i % 2) * 140, y = 779 + (i >> 1) * 47; return `<text class="s" x="${x}" y="${y}" style="text-anchor:start">${t}</text><text class="t" x="${x}" y="${y + 23}" data-h="${k}"></text>`; }).join("")}
          ${[["heat_boiler_1", "Бойлер 1", 1306], ["heat_boiler_2", "Бойлер 2", 1404], ["heat_gas", "Газ", 1504]].map(([k, t, x]) => `<circle cx="${x}" cy="867" r="5" data-d="${k}"/><text class="s" x="${x + 10}" y="872" style="text-anchor:start">${t}</text>`).join("")}</g>`)
          + `<circle cx="952.4" cy="441" r="7.2" fill="${d ? "#8c846d" : "#dcdddd"}"/>` + [["heat_boiler_1", 952.4, 441.0], ["heat_boiler_2", 988.8, 441.4], ["heat_gas", 1034.4, 422.4]].map(([k, x, y]) => `<circle class="heat" cx="${x}" cy="${y}" r="5.5" data-lamp="${k}"/>`).join("") + `<g class="fire" data-fire><radialGradient id="fg"><stop offset="0" stop-color="#ff8a1e" stop-opacity=".7"/><stop offset="1" stop-color="#ff6a00" stop-opacity="0"/></radialGradient><path d="M1071.8 464.8H1091.8V477H1073.2z" fill="#3a0d02"/><path class="fl" d="M1074.8 476.5C1074.2 472.9 1077.0 472.1 1077.6 468.5C1078.6 471.7 1080.9999999999998 472.9 1080.3999999999999 476.5z" fill="#ff6a14"/><path class="fl" d="M1079.1999999999998 476.5C1078.6 471.8 1081.9 470.8 1082.6 466.1C1083.8 470.3 1086.6 471.8 1086.0 476.5z" fill="#ff7a18"/><path class="fl" d="M1084.8 476.5C1084.2 472.6 1087.2 471.8 1087.8 467.9C1088.8 471.3 1091.3999999999999 472.6 1090.8 476.5z" fill="#ff6a14"/><path class="fl" d="M1078.1 476.5C1077.5 474.1 1079.6 473.5 1080 471.1C1080.7 473.3 1082.5 474.1 1081.9 476.5z" fill="#ffd04a"/><path class="fl" d="M1083.4 476.5C1082.8000000000002 473.9 1085.0 473.3 1085.4 470.7C1086.1 473.0 1088.0 473.9 1087.4 476.5z" fill="#ffd95e"/><ellipse class="glow" cx="1082" cy="472" rx="21" ry="17" fill="url(#fg)"/></g>`}
        <g data-broken transform="translate(1529.4 345) scale(.46)"><path class="spark" d="M9 -37L-23 6H-4L-10 37L23 -8H4L16 -37z" fill="#ffd23c" stroke="#17251b" stroke-width="5" stroke-linejoin="round"/></g>
        <g class="pill" transform="translate(-53 205)"><rect class="pb" x="1318" y="217" width="204" height="34" rx="17"/><circle data-g="dot" cx="1334" cy="234" r="6"/><text class="s" x="1430" y="240" data-g="txt"></text></g>
        <g class="mob dev" data-dev="meter" aria-hidden="true"><g data-chip><rect class="chip" x="1281" y="716" width="177" height="54" rx="14"/><text class="mb dirm" x="1369.5" y="754" data-m="dirm"></text></g></g>
        <rect class="bar" x="-1200" y="-2" width="4000" height="96" fill="#0b1725" fill-opacity=".9"/>
        ${this.config.view_menu === false ? "<g>" : `<g class="dev" data-dev="view" role="button" tabindex="0" aria-label="Пора року й час доби"><rect class="hit focus" x="30" y="6" width="226" height="82" rx="10"/><path class="gear" d="M176 40h34M176 50h34M176 60h34"/><circle class="knob" cx="186" cy="40" r="4.5"/><circle class="knob" cx="201" cy="50" r="4.5"/><circle class="knob" cx="191" cy="60" r="4.5"/>`}<text class="clock" x="48" y="54" data-c="t"></text><text class="kn" x="48" y="80" style="text-anchor:start" data-c="d"></text></g>${kpi}
      </svg></div>
      <div class="tiles"></div><div class="loads"></div><div class="note"></div>
      <aside class="drawer" hidden></aside></ha-card>`;
  }

  refresh() {
    if (!this._hass || !this.config || !this.isConnected || !this.ids) return;
    if (!this.shadowRoot) {
      this.attachShadow({ mode:"open" }).innerHTML = `<style>${CSS}</style><div id="r"></div>`;
      const root = this.shadowRoot;
      root.addEventListener("click", e => this.onClick(e));
      root.addEventListener("change", e => { const k = e.target.dataset?.time; if (k && e.target.value) this.save(k, e.target.value); });
      root.addEventListener("keydown", e => {
        if (e.key === "Escape" && this.open) { this.open = null; this.drawer(); }
        if ((e.key === "Enter" || e.key === " ") && e.target.matches?.("g[data-dev]")) { e.preventDefault(); this.onClick(e); }
      });
    }
    const sc = this.scene(), key = `${sc.season}-${sc.time}`;
    if (key !== this.sceneKey) { this.sceneKey = key; this.shadowRoot.getElementById("r").innerHTML = this.build(sc); }
    this.shadowRoot.querySelector("svg")?.classList.toggle("unlit", sc.unlit);
    this.toggleAttribute("still", this.config.animation === false);
    this.paint(this.m = this.model());
  }
  save(key, val) {
    this.view = { ...this.view, sig:this.sig, [key]:val };
    try { localStorage.setItem(STORE, JSON.stringify(this.view)); } catch {}
    this.refresh();
  }
  onClick(e) {
    const close = e.target.closest("[data-close]"), more = e.target.closest("[data-e]"), dev = e.target.closest("[data-dev]");
    const set = e.target.closest("button[data-set]");
    if (set) {
      this.save(set.dataset.set, set.dataset.val); this.shadowRoot.querySelector(`[data-set="${set.dataset.set}"][data-val="${set.dataset.val}"]`)?.focus({ preventScroll:true }); return;
    }
    if (close) this.open = null;
    else if (more) { this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles:true, composed:true, detail:{ entityId:more.dataset.e } })); return; }
    else if (dev) this.open = this.open === dev.dataset.dev ? null : dev.dataset.dev;
    else if (this.open && !e.target.closest(".drawer")) this.open = null;
    else return;
    this.drawer();
    if (this.open) this.shadowRoot.querySelector("[data-close]")?.focus({ preventScroll:true });
  }

  paint(m) {
    const hide = new Set(this.config.hide ?? []), root = this.shadowRoot, q = s => root.querySelector(s);
    const text = (sel, value, color) => { const el = q(sel); if (!el) return; if (el.textContent !== value) el.textContent = value; el.style.fill = color ?? ""; };
    // Дод. значення — у напрямку шляху, від'ємне — назустріч.
    const flow = (id, watts, color) => {
      const g = q(`[data-w="${id}"]`); if (!g) return;
      const a = Math.abs(watts ?? 0), on = a >= 5;
      g.classList.toggle("on", on); g.classList.toggle("rev", on && watts < 0);
      g.style.setProperty("--c", color); g.style.setProperty("--t", `${a > 6000 ? .7 : a > 2500 ? 1.1 : a > 800 ? 1.7 : a > 150 ? 2.6 : 4}s`);
    };
    const direct = m.home == null ? 0 : Math.max(0, m.home - (m.ups ?? 0));
    const imp = m.meter > 0, gridColor = m.meter < 0 ? GREEN : RED, o = m.onBus, off = m.grid === "off";
    flow("grid", m.meter, gridColor); 
    flow("solis", o.solis, GREEN); flow("micro", o.micro, GREEN); flow("fox", o.fox, GREEN);
    flow("bus1", o.solis, GREEN); flow("bus2", o.solis + o.micro, GREEN);
    const three = o.solis + o.micro + o.fox; flow("bus3", three, GREEN);
    const mix = imp ? RED : GREEN, deyeColor = o.deye < 0 ? mix : m.pv > 20 || !(m.bat > 0) ? GREEN : AMBER;
    flow("deye", o.deye, deyeColor); const siteColor = m.site < 0 ? mix : three > 0 ? GREEN : deyeColor; flow("bus4", m.site, siteColor);
    flow("home0", direct > 4 ? direct : 0, RED); // лінії до АВР лише споживають: червоні, від акумулятора бурштинові, зеленими не бувають
    const upsColor = off || (m.bat > 0 && o.deye > 0) ? AMBER : RED; flow("ups1", Math.max(0, m.ups ?? 0), upsColor);
    flow("bat", m.bat == null ? 0 : -m.bat, m.bat > 0 ? AMBER : GREEN); flow("msb", m.src.msb, GREEN);
    q("[data-broken]").style.display = off ? "" : "none"; q("[data-avr]").style.fill = off ? "#ff5a4a" : "#46e07a";
    root.querySelectorAll("[data-soc]").forEach(el => { const i = +el.dataset.soc, k = i % 5; el.style.fill = m.soc != null && m.soc > k * 20 ? (m.soc < 25 ? "#ff6a50" : "#46e07a") : "#2a333b"; });

    const words = { gen:"генерує", idle:"очікує", sleep:"спить", lost:"немає зв’язку", unbound:"не прив’язано" };
    const today = k => { const v = this.num(k), u = this.st(k)?.attributes?.unit_of_measurement; return v == null ? null : `${nf(u === "Wh" ? v / 1000 : u === "MWh" ? v * 1000 : v, 1)} кВт·год`; };
    const T = {};
    for (const id of ["solis", "micro", "fox", "msb"]) {
      const s = m.status[id]; if (!s) continue;
      T[id] = [s === "sleep" ? "0 Вт" : pw(m.src[id]), s === "gen" || s === "idle" ? today(`${id}_today`) ? `день ${today(`${id}_today`)}` : words[s] : words[s], s === "gen" ? GREEN : s === "lost" ? RED : null];
      if (id === "msb" && s === "gen") {
        const mode = MSB_MODE[String(this.st("msb_mode")?.state).toLowerCase()]?.[0], uv = this.num("msb_solar_voltage");
        T.msb[1] = [mode, uv != null && `${nf(uv, uv < 100 ? 1 : 0)} В`].filter(Boolean).join(" · ") || T.msb[1];
      }
    }
    T.deye = [pw(m.pv), off && m.ups > 4 ? `резерв ${pw(m.ups)}` : m.deyeBus == null ? "немає даних" : m.deyeBus < -4 ? `бере ${pw(-m.deyeBus)}` : m.deyeBus > 4 ? `у шину ${pw(m.deyeBus)}` : "очікує", m.pv > 5 ? GREEN : null];
    const batWord = m.batNet == null ? "немає даних" : m.batNet > 4 ? "розряд" : m.batNet < -4 ? "заряд" : "спокій", batColor = m.batNet > 4 ? AMBER : m.batNet < -4 ? GREEN : null;
    const batSub = [m.soc != null && `${nf(m.soc, 0)} %`, m.bv != null && `${nf(m.bv, 1)} В`].filter(Boolean).join(" · ");
    T.battery = [pw(m.batNet == null ? null : Math.abs(m.batNet)), batSub ? `${batWord} · ${m.bv != null ? `${nf(m.bv, 1)} В` : batSub}` : batWord, batColor];
    T.home = [(m.lost.length && m.own == null ? "≈ " : "") + pw(m.home), m.ups != null ? `ввід ${pw(direct)} · UPS ${pw(m.ups)}` : today("load_today") ? `за день ${today("load_today")}` : "", null];
    for (const [id, [v, s, c]] of Object.entries(T)) { text(`[data-v="${id}"]`, v, c); text(`[data-s="${id}"]`, s, m.status[id] === "lost" ? RED : null); }

    // Котельня
    const deg = k => { const v = this.num(k); return v == null ? "—" : `${nf(v, 1)} °C`; };
    for (const k of ["heat_t1", "heat_t2", "heat_t3", "heat_t4"]) { const v = this.num(k); text(`[data-h="${k}"]`, deg(k), k === "heat_t3" || v == null ? null : v >= 85 ? RED : v >= 40 ? AMBER : null); }
    const hb = this.num("heat_battery"); text('[data-h="bat"]', hb == null ? "" : `бат. контролера ${nf(hb, 2)} В`, hb < 3.5 ? RED : null);
    const heats = ["heat_boiler_1", "heat_boiler_2", "heat_gas"].map(k => {
      const on = this.isOn(k), dot = q(`[data-d="${k}"]`), lamp = q(`[data-lamp="${k}"]`);
      if (dot) { dot.style.fill = on ? AMBER : on === false ? "#7d8c9b" : "none"; dot.style.stroke = on == null ? "#7d8c9b" : "none"; }
      lamp?.classList.toggle("on", !!on); lamp?.classList.toggle("known", on != null); return on ? F[k][0] : null;
    }).filter(Boolean);
    // твердопаливний котел: вогонь у топці, коли його вода гарячіша за поріг
    const t2 = this.num("heat_t2"), burning = t2 != null && t2 > (Number.parseFloat(this.config.solid_temp) || 40);
    q("[data-fire]")?.classList.toggle("on", burning); if (burning) heats.push("Твердопаливний котел");
    if (!hide.has("heat") && DEV.heat[1].some(k => this.ids[k])) T.heat = [deg("heat_t4"), heats.length ? `працює: ${heats.join(", ").toLowerCase()}` : `кімната ${deg("heat_t3")}`, null];

    // Світло над приладом горить, лише поки через нього йде енергія.
    const busy = { solis:m.status.solis === "gen", micro:m.status.micro === "gen", fox:m.status.fox === "gen", msb:m.status.msb === "gen",
      deye:[m.pv, m.deyeBus, m.ups, m.bat].some(x => Math.abs(x ?? 0) > 5), battery:Math.max(Math.abs(m.bat ?? 0), m.src.msb ?? 0) > 5 };
    for (const [id, on] of Object.entries(busy)) q(`[data-off="${id}"]`)?.classList.toggle("dark", !on && this.config.auto_lamps !== false);
    // Табличка неактивного приладу зникає; лишається, якщо даних немає або сенсор не прив’язано.
    const blind = { deye:m.pv == null && m.deyeBus == null, battery:m.bat == null };
    for (const [id, on] of Object.entries(busy)) q(`[data-plate="${id}"]`)?.classList.toggle("gone", !on && !blind[id] && !["lost", "unbound"].includes(m.status[id]) && this.config.hide_idle !== false);

    const lo = this.config.voltage_min ?? 207, hi = this.config.voltage_max ?? 253, peak = Math.max(500, ...m.phases.map(p => Math.abs(p ?? 0)));
    const dir = off ? "Мережі немає" : m.meter == null ? "немає даних" : m.meter > 4 ? "← З мережі" : m.meter < -4 ? "→ У мережу" : "Баланс";
    q('[data-zap]').style.display = off ? "" : "none"; text('[data-m="p"]', off ? "" : pw(m.meter == null ? null : Math.abs(m.meter))); text('[data-m="dir"]', dir); text('[data-m="dirm"]', dir.replace(/^[←→] /, "")); text('[data-m="arr"]', off ? "" : dir.match(/^[←→]/)?.[0] ?? "");
    q("[data-chip]").style.display = off ? "none" : ""; q(".chip").style.fill = m.meter > 4 ? RED : m.meter < -4 ? GREEN : "#c9d6e3"; // телефон: напрям тим самим кольором, що й потік
    const [n1, n2] = pw(m.meter == null ? null : Math.abs(m.meter)).split(/ (?=\S+$)/); text('[data-m="n1"]', off ? "Мережі" : n1); text('[data-m="n2"]', off ? "немає" : n2 ?? "");
    q('[data-m="n1"]').parentNode.classList.toggle("nogrid", off); q('[data-m="n1"]').classList.toggle("long", !off && n1.length > 4);
    m.phases.forEach((p, i) => {
      const v = m.volts[i], bad = v != null && (v < lo || v > hi);
      text(`[data-m="u${i}"]`, v == null ? "—" : `${nf(v, 0)} В`, bad ? "#b3140a" : null);
      text(`[data-m="w${i}"]`, p == null ? "—" : pw(p)); const key = `meter_l${i + 1}_current`, a = this.num(key), wide = this.ids[key] ? 96 : 156; // є сенсор струму: смужка коротша, струм праворуч від неї
      text(`[data-m="a${i}"]`, this.ids[key] ? (a == null ? "—" : `${nf(a, 1)} А`) : "");
      q(`[data-m="t${i}"]`).setAttribute("width", wide); q(`[data-m="b${i}"]`).setAttribute("width", wide * Math.abs(p ?? 0) / peak);
    });
    text('[data-m="led"]', m.meterFrom === "ct" ? "за даними CT Deye" : "дані з лічильника");
    q(".led").style.animationDuration = `${Math.min(6, Math.max(.35, 3600 / Math.max(1, Math.abs(m.meter ?? 0))))}s`;
    q(".led").classList.toggle("on", Math.abs(m.meter ?? 0) > 4);
    text('[data-m="imp"]', today("import_today") ? `← за день ${today("import_today")}` : ""); text('[data-m="exp"]', today("export_today") ? `→ за день ${today("export_today")}` : "");
    q('[data-g="dot"]').style.fill = { on:"#58e07c", off:"#ff5a4a", unknown:"#9aa7b5" }[m.grid];
    text('[data-g="txt"]', { on:`Мережа є${m.hz != null ? ` · ${nf(m.hz, 2)} Гц` : ""}`, off:"Відключення", unknown:"Стан невідомий" }[m.grid]);
    q('[data-g="dot"]').setAttribute("cx", 1416 - (q('[data-g="txt"]').getComputedTextLength?.() || 0) / 2); // цятка й напис разом стоять по центру таблички

    const K = [[pw(m.gen), m.gen > 5 ? GREEN : null], [T.home[0], null], [off ? "Відключена" : m.meter == null ? "—" : `${m.meter > 4 ? "← " : m.meter < -4 ? "→ " : ""}${pw(Math.abs(m.meter))}`, off ? RED : Math.abs(m.meter ?? 0) > 4 ? gridColor : null],
      [m.soc != null ? `${nf(m.soc, 0)} %` : m.bv != null ? `${nf(m.bv, 1)} В` : T.battery[0], batColor], [m.auto == null ? "—" : `${m.auto} %`, m.auto >= 80 ? GREEN : null]];
    K.forEach(([v, c], i) => text(`[data-kv="${i}"]`, v, c));
    const now = this.now?.() ?? new Date(), timeZone = this._hass.config?.time_zone;
    text('[data-c="t"]', now.toLocaleTimeString("uk-UA", { timeZone, hour:"2-digit", minute:"2-digit" }));
    text('[data-c="d"]', this.config.title || now.toLocaleDateString("uk-UA", { timeZone, weekday:"short", day:"numeric", month:"long" }));

    T.meter = [off ? "Мережі немає" : K[2][0], off ? "відключення" : dir.replace(/^[←→] /, ""), K[2][1]];
    q(".tiles").innerHTML = `<p><span>Генерація</span><b style="color:${K[0][1] ?? INK}">${esc(K[0][0])}</b><small>Без мережі ${esc(K[4][0])}</small></p>` + ["meter", "home", "heat", "battery", "deye", "solis", "micro", "fox", "msb"].filter(id => T[id]).map(id =>
      `<button data-dev="${id}"><span>${esc(DEV[id][0])}</span><b style="color:${T[id][2] ?? INK}">${esc(T[id][0])}</b><small>${esc(T[id][1])}</small></button>`).join("") + (this.config.view_menu === false ? "" : `<button data-dev="view"><span>Вигляд сцени</span><b>${SEASONS.find(([k]) => this.sceneKey.startsWith(k))[1]}</b><small>${TIMES.find(([k]) => this.sceneKey.endsWith(`-${k}`))[1].toLowerCase()}</small></button>`);
    q(".loads").innerHTML = (this.config.loads ?? []).map(x => {
      const id = x.entity ?? x, s = this._hass.states[id], u = s?.attributes?.unit_of_measurement;
      const v = !s ? "не знайдено" : s.state === "on" ? "увімк." : s.state === "off" ? "вимк." : DEAD.includes(s.state) ? "недоступно" : `${String(s.state).replace(".", ",")}${u ? ` ${UNIT[u] ?? u}` : ""}`;
      return `<button data-e="${esc(id)}" class="${s?.state === "on" ? "on" : ""}"><span>${esc(x.name ?? s?.attributes?.friendly_name ?? id)}</span><b>${esc(v)}</b></button>`;
    }).join("");
    q(".note").textContent = m.lost.length && m.own == null ? `Споживання приблизне: немає зв’язку з ${m.lost.join(", ")}.` : "";
    this.drawer();
  }

  // Заряд і залишок кожної батареї та разом; спільний відсоток зважений за ємністю.
  packs() {
    const list = PACKS.filter(i => this.ids[`pack${i}_soc`] || this.ids[`pack${i}_energy`]).map(i => {
      const soc = this.num(`pack${i}_soc`), full = Number(this.config[`pack${i}_capacity`]) || (this.num(`pack${i}_ah`) ?? 0) * PACK_V / 1000 || null, e = this.num(`pack${i}_energy`), u = this.st(`pack${i}_energy`)?.attributes?.unit_of_measurement;
      const left = e != null ? (u === "Wh" ? e / 1000 : e) : soc != null && full ? soc / 100 * full : null;
      return { id:this.ids[`pack${i}_soc`] ?? this.ids[`pack${i}_energy`], name:this.config[`pack${i}_name`] || this.ids[`pack${i}_soc`]?.match(/^sensor\.bms_(\d+)_/)?.[1].replace(/^/, "BMS ") || `Батарея ${i}`, soc:soc ?? (left != null && full ? left / full * 100 : null), left, full };
    });
    const sum = list.filter(x => x.left != null), full = sum.every(x => x.full) ? sum.reduce((a, x) => a + x.full, 0) : null, left = sum.reduce((a, x) => a + x.left, 0);
    return { list, total:sum.length ? { name:sum.length < list.length ? `Разом (${sum.length} з ${list.length})` : "Разом", soc:full ? left / full * 100 : null, left, full } : null };
  }
  drawer() {
    const el = this.shadowRoot.querySelector(".drawer"); if (!el) return;
    el.hidden = !this.open; if (!this.open) { el.innerHTML = ""; el.dataset.id = ""; return; }
    if (this.open === "view") {
      const now = this.scene(), row = (key, title, list, auto) => `<h3>${title}</h3><div class="chips">${list.map(([v, t]) => { const cur = this.view[key] ?? this.config[key] ?? "auto"; return `<button data-set="${key}" data-val="${v}" aria-pressed="${cur === v}">${t}${auto && v === "auto" && cur === "auto" ? ` · ${list.find(([k]) => k === auto)[1].toLowerCase()}` : ""}</button>`; }).join("")}</div>`;
      const html = `<header><h2>Вигляд сцени</h2><button data-close aria-label="Закрити">×</button></header><div class="rows">${row("season", "Пора року", SEASONS, now.season)}${row("scene", "Час доби", TIMES, now.time)}<p>Київ сьогодні: схід ${hhmm(now.sun.rise)}, захід ${hhmm(now.sun.set)}, темно з ${hhmm(now.sun.dusk)}.</p>${row("lights", "Світло в хаті вночі", LIGHTS)}<div class="times"><label>Вимкнути о<input type="time" data-time="lights_off"></label><label>Увімкнути о<input type="time" data-time="lights_on"></label></div><p>Вибір діє лише в цьому браузері. Для всіх пристроїв його задають у редакторі картки.</p></div>`;
      if (el.dataset.id !== "view" || el.dataset.html !== html) { el.innerHTML = html; el.dataset.html = html; }
      for (const i of el.querySelectorAll("[data-time]")) if (i !== this.shadowRoot.activeElement) i.value = hhmm(hour(now[i.dataset.time.slice(7)]));
      el.dataset.id = "view"; return;
    }
    const [title, list] = DEV[this.open], rows = [], miss = [];
    for (const k of list) {
      const s = this.st(k); if (!s) { miss.push(F[k][0]); continue; }
      const u = s.attributes?.unit_of_measurement, dead = DEAD.includes(String(s.state).toLowerCase()), v = Number(s.state);
      const val = dead ? "недоступно" : k === "msb_mode" ? MSB_MODE[String(s.state).toLowerCase()]?.[1] ?? s.state : k === "grid_connected" ? (s.state === "on" ? "є" : "немає") : ["on", "off"].includes(s.state) ? (s.state === "on" ? "увімкнено" : "вимкнено") : Number.isFinite(v) ? `${v.toLocaleString("uk-UA", { maximumFractionDigits:2 })} ${UNIT[u] ?? u ?? ""}` : s.state;
      rows.push(`<button data-e="${esc(this.ids[k])}" class="${dead ? "dead" : ""}"><span>${esc(F[k][0])}</span><b>${esc(val)}</b></button>`);
    }
    if (this.open === "home" && this.m.own == null) rows.unshift(`<p class="calc"><span>Споживання за балансом</span><b>${esc(pw(this.m.home))}</b></p>`);
    if (this.open === "battery") {
      const { list:pl, total } = this.packs(), row = (x, tag, attr) => { const lvl = x.soc == null ? 0 : Math.max(0, Math.min(100, x.soc)); return `<${tag} class="pack${total === x ? " sum" : ""}${x.soc == null && x.left == null ? " dead" : ""}" ${attr}><span>${esc(x.name)}</span><b>${x.soc == null && x.left == null ? "недоступно" : [x.soc != null && `<i>${nf(x.soc, total === x ? 1 : 0)} %</i>`, x.left != null && `${nf(x.left, 1)}${x.full ? ` / ${nf(x.full, 1)}` : ""} кВт·год`].filter(Boolean).join("")}</b><em><u style="width:${lvl}%;background:${lvl < 20 ? RED : lvl < 40 ? AMBER : GREEN}"></u></em></${tag}>`; };
      if (pl.length) rows.push(...pl.map(x => row(x, "button", `data-e="${esc(x.id ?? "")}"`)), ...(total && pl.length > 1 ? [row(total, "p", "")] : []));
    }
    const old = el.dataset.id === this.open ? el.querySelector(".rows")?.scrollTop : 0, focus = this.shadowRoot.activeElement?.closest?.(".drawer") ? this.shadowRoot.activeElement.dataset : null;
    el.dataset.id = this.open;
    el.innerHTML = `<header><h2>${esc(title)}</h2><button data-close aria-label="Закрити">×</button></header><div class="rows">${rows.join("") || "<p>Жодного сенсора не знайдено.</p>"}
      ${miss.length ? `<details><summary>Не прив’язано: ${miss.length}</summary><p>${miss.map(esc).join(", ")}. Додайте сутності в редакторі картки.</p></details>` : ""}</div>`;
    el.querySelector(".rows").scrollTop = old || 0;
    if (focus) (focus.e ? [...el.querySelectorAll("[data-e]")].find(b => b.dataset.e === focus.e) : el.querySelector("[data-close]"))?.focus({ preventScroll:true });
  }
}

const CSS = `
:host{display:block;font-family:var(--ha-font-family-body,var(--paper-font-body1_-_font-family,Roboto,"Segoe UI",sans-serif))}
ha-card{display:block;position:relative;overflow:hidden;background:#0d1826;color:${INK};border-radius:var(--ha-card-border-radius,12px);border:0}
.stage{position:relative;width:100%;aspect-ratio:16/9;max-height:calc(100dvh - var(--header-height,56px) - 8px);overflow:hidden}
svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
text{fill:${INK};text-anchor:middle;font-variant-numeric:tabular-nums}
.plate{fill:#08131f;fill-opacity:.86}.n,.kn{font-size:16px;fill:#c9d6e3}.v{font-size:27px;font-weight:700}.s{font-size:15px;fill:#d5e0ea}
.kn{font-size:17px}.kv{font-size:32px;font-weight:700}.clock{font-size:42px;font-weight:700;text-anchor:start}
.dev{cursor:pointer;outline:none}.hit{fill:transparent}.dev:hover .plate,.dev:focus-visible .plate{fill-opacity:.94;stroke:#fff;stroke-width:2}
.dev:focus-visible>rect:not(.hit):not(.plate):first-of-type{stroke:#fff;stroke-width:4}
.mt{fill:#17222d;font-size:16px;font-weight:600}.mt.sm{font-size:15px;font-weight:500}
.lcd{fill:#13211a;font-weight:600}.big{font-size:34px;font-weight:800}.dir{font-size:18px}.l,.u,.w{font-size:17px}.l,.u{text-anchor:start}.w{text-anchor:end}.a{font-size:16px}
.led{fill:#7a2a22}.led.on{animation:led 2s steps(1) infinite}@keyframes led{0%{fill:#ff4030}18%{fill:#7a2a22}}
.far{position:absolute;inset:-30px;background-size:cover;background-position:50% 50%;filter:blur(14px)}
.wire path{fill:none;stroke-linejoin:round}.wire:not(.on){display:none}
.base{stroke:#070d13;stroke-width:9;stroke-opacity:.72;stroke-linecap:round}.ups .base{stroke-opacity:.55}
.flow{stroke:var(--c);stroke-width:5;stroke-dasharray:14 12;animation:run var(--t) linear infinite}
.wire .base{stroke-width:7}.wire .flow{stroke-width:4.4}.ups .flow{stroke-width:6.5;stroke-linecap:round;stroke-dasharray:.1 26}
.wire.rev .flow{animation-direction:reverse}@keyframes run{from{stroke-dashoffset:104.4}to{stroke-dashoffset:0}}
.t{font-size:22px;font-weight:700;text-anchor:start}.heat{fill:#5f6b77;stroke:#0c1218;stroke-width:2;opacity:0}.heat.known{opacity:1}.heat.on{fill:#ffb02e;animation:led3 1.6s ease-in-out infinite}@keyframes led3{50%{fill:#6b4a12}}
.fire{opacity:0;transition:opacity 1.6s;pointer-events:none}.fire.on{opacity:1}.fl{transform-box:fill-box;transform-origin:50% 100%;animation:fl .9s ease-in-out infinite alternate}.fl:nth-of-type(odd){animation-duration:.67s;animation-delay:-.4s}.glow{animation:gl 1.3s ease-in-out infinite alternate}@keyframes fl{from{transform:scale(1,.72) skewX(-5deg)}to{transform:scale(.92,1.06) skewX(6deg)}}@keyframes gl{from{opacity:.55}to{opacity:1}}
.dim{opacity:0;transition:opacity 1.6s}.unlit .dim{opacity:1}[data-plate]{transition:opacity .6s}[data-plate].gone{opacity:0}
.times{display:flex;gap:12px;padding:12px 10px 0}.times label{flex:1;font-size:14px;color:#c9d6e3}.times input{display:block;box-sizing:border-box;width:100%;min-height:44px;margin-top:4px;padding:6px 10px;border:0;border-radius:10px;background:#1d3046;color:#fff;font:inherit;font-size:18px;color-scheme:dark}
.lamp{fill:#fff;opacity:0;transition:opacity 1.2s}.lamp.dark{opacity:1}
.spark{animation:led2 .7s steps(1) infinite}@keyframes led2{50%{opacity:.2}}.zap{transform:translate(var(--mx),310px) scale(.66)}:host([narrow]) .zap{transform:translate(var(--mx),340px) scale(1.45)}
.smoke circle{opacity:.3;transform:translate(calc(var(--i)*3px),calc(var(--i)*-5.4px)) scale(calc(.7 + var(--i)*.14));animation:s0 12s linear calc(var(--i)*-.75s) infinite}.smoke .s1{animation-name:s1}.smoke .s2{animation-name:s2}
@keyframes s0{0%{transform:translate(0,2px) scale(.5);opacity:0}5%{opacity:.8}40%{transform:translate(11px,-38px) scale(1.7);opacity:.62}75%{opacity:.3}100%{transform:translate(58px,-92px) scale(4);opacity:0}}
@keyframes s1{0%{transform:translate(0,2px) scale(.5);opacity:0}5%{opacity:.8}40%{transform:translate(17px,-34px) scale(1.9);opacity:.62}75%{opacity:.3}100%{transform:translate(76px,-82px) scale(3.7);opacity:0}}
@keyframes s2{0%{transform:translate(0,2px) scale(.5);opacity:0}5%{opacity:.8}40%{transform:translate(6px,-42px) scale(1.6);opacity:.62}75%{opacity:.3}100%{transform:translate(42px,-98px) scale(4.2);opacity:0}}
.dark .mt{fill:#eef4fa}.dark .avr{fill:#eef4fa}
.avr{font-size:15px;font-weight:700;fill:#1c2731}
.tiles{display:none}.loads{display:flex;flex-wrap:wrap;gap:8px;padding:10px 12px}.loads:empty,.note:empty{display:none}
.note{padding:8px 14px 12px;font-size:14px;color:${RED}}
button{font:inherit;color:inherit;background:none;border:0;cursor:pointer;text-align:start}button:focus-visible{outline:2px solid #fff;outline-offset:-2px}
.loads button{background:#1a2a3c;border-radius:10px;padding:10px 14px;min-height:44px;display:flex;gap:10px;align-items:center;font-size:15px}.loads .on b{color:${AMBER}}
.drawer{position:absolute;inset:12px 12px auto auto;width:min(360px,calc(100% - 24px));max-height:calc(100% - 24px);background:#0b1725;border-radius:14px;display:flex;flex-direction:column;box-shadow:0 12px 40px #0009}
.drawer[hidden]{display:none}.drawer header{display:flex;align-items:center;justify-content:space-between;padding:6px 6px 6px 18px}.drawer h2{font-size:20px;margin:0}
.drawer header button{font-size:28px;width:44px;height:44px;text-align:center;line-height:1}.rows{overflow:auto;padding:0 8px 12px;overscroll-behavior:contain}
.rows>button,.calc{width:100%;box-sizing:border-box;margin:0;display:flex;justify-content:space-between;gap:14px;padding:10px;font-size:15px;border-top:1px solid #ffffff1c}.rows>button:hover{background:#ffffff12}
.rows>.pack{width:100%;box-sizing:border-box;margin:0;display:grid;grid-template-columns:1fr auto;gap:6px 14px;padding:10px;font-size:15px;border-top:1px solid #ffffff1c;color:#fff}.pack i{font-style:normal;display:inline-block;min-width:52px;margin-right:14px;text-align:right}.pack em{grid-column:1/-1;height:5px;border-radius:3px;background:#ffffff1f;overflow:hidden}.pack u{display:block;height:100%;border-radius:3px}.rows>.sum{background:#ffffff0d;font-weight:700;border-bottom:1px solid #ffffff40}
.rows b{white-space:nowrap;font-variant-numeric:tabular-nums}.dead b{color:#94a3b3;font-weight:400}.rows details,.rows>p:not(.calc,.pack){padding:12px 10px;font-size:14px;color:#c9d6e3;margin:0}summary{cursor:pointer}
.gear{stroke:#9fb2c4;stroke-width:2.5;fill:none;stroke-linecap:round}.knob{fill:#e8eff6}.dev:hover>.focus,.dev:focus-visible>.focus{fill:#ffffff14}.dev:focus-visible>.focus{stroke:#fff;stroke-width:2}
.drawer h3{font-size:15px;font-weight:500;color:#c9d6e3;margin:12px 10px 8px}.chips{display:flex;flex-wrap:wrap;gap:8px;padding:0 10px}.chips button{min-height:44px;padding:8px 14px;border-radius:10px;background:#1d3046;font-size:16px}.chips [aria-pressed=true]{background:#ffbe45;color:#14202c;font-weight:600}
:host([narrow]) .drawer{position:fixed;inset:auto 8px 8px 8px;width:auto;max-height:70dvh;z-index:9}
:host([narrow]) .tiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;padding:8px}
:host([narrow]) .tiles p{grid-column:1/-1;margin:0}:host([narrow]) .tiles :is(button,p){background:#16263a;border-radius:12px;padding:12px;display:grid;gap:2px}.tiles span,.tiles small{font-size:14px;color:#c9d6e3}.tiles b{font-size:22px;font-variant-numeric:tabular-nums}
:host([narrow]) .stage{max-height:none;aspect-ratio:1600/810}:host([narrow]) svg{height:auto;aspect-ratio:16/9;inset:auto 0 0}:host([narrow]) .tiles{line-height:1.25}
:host([narrow]) svg :is(text:not(.big1,.big2,.mb),.pill,.plate,.gear,.knob,.bar,.ph,[data-d]){display:none}
:host(:not([narrow])) :is(.big1,.big2,.mob){display:none}.dirm{font-size:34px;font-weight:700;fill:#0c1620}.arr{font-size:62px}.pb{fill:#141f2a}.big1{font-size:74px;font-weight:800}.big2{font-size:50px;font-weight:700}.big1.long{font-size:60px}.nogrid :is(.big1,.big2){font-size:42px;font-weight:800}.nogrid .big1:not(.arr){transform:translateY(20px)}.nogrid .big2{transform:translateY(8px)}
:host([still]) *{animation:none!important}@media(prefers-reduced-motion:reduce){*{animation:none!important}}
`;
customElements.define(TAG, EnergyOverviewCard);
// Попередня назва картки: старі дашборди працюють без змін у YAML.
if (!customElements.get("energy-overview-card")) customElements.define("energy-overview-card", class extends EnergyOverviewCard {});
window.customCards = window.customCards || [];
window.customCards.push({ type:TAG, name:"Energy Home Overview", description:"Загальний дашборд: лічильник, інвертори, акумулятор, будинок", preview:true });
console.info(`%c ${TAG} v${VERSION} `, "background:#0d1826;color:#ffbe45");
})();
