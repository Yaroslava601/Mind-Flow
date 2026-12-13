from dotenv import load_dotenv
load_dotenv()

import streamlit as st
import datetime
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
import os
from gigachat import GigaChat
import gspread

# 1. Настройка страницы
st.set_page_config(page_title="MindFlow", page_icon="🌸", layout="centered")

# 2. Настройка дизайна
st.markdown(
    """
    <style>
    /* Устанавливаем нежный розово-персиковый фон с полупрозрачными цветами */
    .stApp {
        background-color: #ffe8e5 !important;
        background-image:
            url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='120' viewBox='0 0 120 120'%3E%3Cg fill='%23ffffff' fill-opacity='0.2'%3E%3Ccircle cx='60' cy='38' r='14'/%3E%3Ccircle cx='82' cy='52' r='14'/%3E%3Ccircle cx='74' cy='78' r='14'/%3E%3Ccircle cx='46' cy='78' r='14'/%3E%3Ccircle cx='38' cy='52' r='14'/%3E%3Ccircle cx='60' cy='60' r='10' fill='%23ffb6c1' fill-opacity='0.25'/%3E%3C/g%3E%3C/svg%3E"),
            linear-gradient(135deg, #ffe5ec 0%, #ffdfba 100%) !important;
        background-repeat: repeat, no-repeat !important;
        background-attachment: fixed !important;
    }

    /* Делаем верхнюю полоску браузера прозрачной, чтобы не мешала фону */
    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Устанавливаем шрифт Arial, делаем текст крупнее и жирнее везде */
    html, body, p, div, label {
        font-family: 'Arial', sans-serif !important;
        font-size: 20px !important;
        font-weight: 600 !important;
        color: #4a353b !important;
    }

    /* Крупные заголовки */
    h1, h1 span {
        font-family: 'Arial', sans-serif !important;
        font-size: 52px !important;
        font-weight: 900 !important;
        color: #d81b60 !important;
        text-align: center !important;
        margin-bottom: 10px !important;
    }
    h2, h2 span, h3, h3 span {
        font-family: 'Arial', sans-serif !important;
        font-size: 24px !important;
        font-weight: 700 !important;
        color: #5c3c44 !important;
    }

    /* Кнопки-вкладки (Дневник, Прогноз, Графики) */
    div[data-testid="stTabs"] [role="tablist"] {
        gap: 8px !important;
        flex-wrap: nowrap !important;
    }
    button[data-baseweb="tab"] {
        font-size: 20px !important;
        font-weight: bold !important;
        padding: 15px 25px !important;
        margin-right: 0px !important;
        border-radius: 15px !important;
        background-color: rgba(255, 255, 255, 0.75) !important;
        border: 2px solid #ffc1d3 !important;
        white-space: nowrap !important;
    }
    button[data-baseweb="tab"] p {
        font-size: 20px !important;
        font-weight: bold !important;
        margin: 0 !important;
    }

    /* Обычные кнопки (для цифр энергии 1, 2, 3, 4, 5 — как в исходнике) */
    div.stButton > button[kind="secondary"] {
        background-color: rgba(255, 255, 255, 0.85) !important;
        color: #5c3c44 !important;
        font-size: 22px !important;
        font-weight: bold !important;
        height: 60px !important;
        width: 100% !important;
        border-radius: 15px !important;
        border: 2px solid #ffb6c1 !important;
    }

    /* Выбранная кнопка энергии (ЗАГОРАЕТСЯ РОЗОВЫМ) и главная кнопка "ОТМЕТИТЬ ДЕНЬ" */
    div.stButton > button[kind="primary"] {
        background-color: #ff69b4 !important;
        color: white !important;
        font-size: 22px !important;
        font-weight: bold !important;
        height: 60px !important;
        width: 100% !important;
        border-radius: 15px !important;
        border: 2px solid #ff1493 !important;
        box-shadow: 0px 4px 12px rgba(255, 105, 180, 0.5) !important;
    }
    div.stButton > button[kind="primary"] * {
        color: white !important;
    }

    /* Поле ввода текста (Заметки о дне) делаем белым и полупрозрачным */
    textarea {
        background-color: rgba(255, 255, 255, 0.85) !important;
        border-radius: 15px !important;
        border: 2px solid #ffb6c1 !important;
    }

    /* Делаем самую нижнюю кнопку "ОТМЕТИТЬ ДЕНЬ" еще крупнее и овальной */
    div.main-submit > div.stButton > button {
        height: 65px !important;
        font-size: 24px !important;
        border-radius: 30px !important;
        margin-top: 20px !important;
    }

    /* Делаем белую карточку под центральным блоком с текстом */
    .block-container {
        background-color: rgba(255, 255, 255, 0.92) !important;
        border-radius: 30px !important;
        padding: 40px !important;
        margin-top: 30px !important;
        margin-bottom: 30px !important;
        box-shadow: 0px 10px 30px rgba(0, 0, 0, 0.08) !important;
        max-width: 720px !important;
    }

    /* Адаптация карточки и вкладок под узкий экран телефона */
    @media (max-width: 600px) {
        .block-container {
            padding: 18px 14px !important;
            margin-top: 10px !important;
            margin-bottom: 16px !important;
            border-radius: 20px !important;
        }
        h1, h1 span {
            font-size: 36px !important;
            margin-bottom: 6px !important;
        }
        div[data-testid="stTabs"] [role="tablist"] {
            gap: 4px !important;
        }
        button[data-baseweb="tab"] {
            padding: 8px 8px !important;
            border-radius: 12px !important;
            flex: 1 1 0 !important;
            min-width: 0 !important;
        }
        button[data-baseweb="tab"] p {
            font-size: 13px !important;
        }
    }
    </style>
""",
    unsafe_allow_html=True,
)

# --- Работа с Google Таблицами ---
COLUMNS = ["id", "participant_id", "date", "sleep", "mood", "energy", "note", "forecast_next"]


@st.cache_resource
def get_worksheet():
    creds_dict = dict(st.secrets["gcp_service_account"])
    gc = gspread.service_account_from_dict(creds_dict)

    spreadsheet_id = str(st.secrets.get("SPREADSHEET_ID", "")).strip()
    if spreadsheet_id:
        sh = gc.open_by_key(spreadsheet_id)
    else:
        sheet_name = st.secrets.get("SPREADSHEET_NAME", "MindFlow_Data")
        sh = gc.open(sheet_name)

    try:
        return sh.worksheet("checkins")
    except gspread.exceptions.WorksheetNotFound:
        ws = sh.add_worksheet(title="checkins", rows=500, cols=10)
        ws.append_row(COLUMNS, value_input_option="USER_ENTERED")
        return ws


def load_all_checkins() -> pd.DataFrame:
    ws = get_worksheet()
    records = ws.get_all_records(expected_headers=COLUMNS)
    if not records:
        return pd.DataFrame(columns=COLUMNS)

    df = pd.DataFrame(records)
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = None
    df = df[COLUMNS]

    df["id"] = pd.to_numeric(df["id"], errors="coerce")
    df["sleep"] = pd.to_numeric(df["sleep"], errors="coerce")
    df["mood"] = pd.to_numeric(df["mood"], errors="coerce")
    df["energy"] = pd.to_numeric(df["energy"], errors="coerce")
    df["participant_id"] = df["participant_id"].astype(str)
    df["date"] = df["date"].astype(str)
    df["note"] = df["note"].astype(str)
    df["forecast_next"] = pd.to_numeric(df["forecast_next"], errors="coerce")
    return df


def add_checkin(
    participant_id: str,
    date_str: str,
    sleep: float,
    mood: int,
    energy: int,
    note: str,
    forecast_next = None,
):
    ws = get_worksheet()
    df = load_all_checkins()
    valid_ids = df["id"].dropna()
    next_id = int(valid_ids.max()) + 1 if not valid_ids.empty else 1

    new_row = [
        next_id,
        str(participant_id).strip(),
        str(date_str),
        float(sleep),
        int(mood),
        int(energy),
        str(note or "").strip(),
        round(float(forecast_next), 1) if forecast_next is not None else ""
    ]
    ws.append_row(new_row, value_input_option="USER_ENTERED")


def delete_checkin_by_id(record_id: int) -> bool:
    ws = get_worksheet()
    values = ws.get_all_values()
    if len(values) <= 1:
        return False

    for idx, row in enumerate(values[1:], start=2):
        if row and str(row[0]).strip() == str(int(record_id)):
            ws.delete_rows(idx)
            return True
    return False


# ID участника в боковой панели
if "participant_id" not in st.session_state:
    st.session_state["participant_id"] = ""

raw_pid = st.sidebar.text_input(
    "Ваш код / ID участника",
    value=st.session_state["participant_id"],
    max_chars=30,
    placeholder="Например, уч_1",
    help=(
        "Придумайте короткий код (например, уч_Я). Не вводите ФИО, пароли и "
        "личные контакты."
    ),
)
participant_id = raw_pid.strip()
st.session_state["participant_id"] = participant_id

st.sidebar.caption(
    "Не указывайте фамилии, пароли и личные данные — заметки могут"
    " анализироваться ИИ."
)

# Режим администратора в боковой панели
with st.sidebar.expander("Режим администратора"):
    admin_pass = st.text_input("Пароль администратора", type="password")
    expected_pass = st.secrets.get("ADMIN_PASSWORD", "")

    if expected_pass and admin_pass == expected_pass:
        df_admin = load_all_checkins()
        st.dataframe(df_admin, use_container_width=True)

        st.download_button(
            label="Скачать все данные (CSV)",
            data=df_admin.to_csv(index=False).encode("utf-8-sig"),
            file_name="mindflow_all_participants.csv",
            mime="text/csv",
        )

        if not df_admin.empty and df_admin["id"].notna().any():
            ids_to_delete = df_admin["id"].dropna().astype(int).tolist()
            selected_id = st.selectbox(
                "Выберите ID записи для удаления", options=ids_to_delete
            )
            if st.button("Удалить выбранную запись"):
                if delete_checkin_by_id(selected_id):
                    st.success(f"Запись #{selected_id} удалена.")
                    st.rerun()
                else:
                    st.warning("Не удалось найти запись с таким ID.")
    elif admin_pass:
        st.error("Неверный пароль.")

# 3. Шапка сайта
st.title("🌸 MindFlow")
if participant_id:
    st.markdown(f"### 👤 Привет, {participant_id}!")
else:
    st.info("Сначала введите свой ID участника в боковой панели слева.")

# 4. Три крупные кнопки-вкладки
tab_journal, tab_forecast, tab_charts = st.tabs(
    ["📖 Дневник", "🔮 Прогноз", "📊 Графики"]
)


# Функция предсказания энергии
def predict_next_energy(df, next_sleep: float, next_mood: int):
    if df is None or len(df) < 5:
        return None

    clean_df = df.dropna(subset=["sleep", "mood", "energy"])
    if len(clean_df) < 5:
        return None

    X = clean_df[["sleep", "mood"]]
    y = clean_df["energy"]

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X, y)

    pred = model.predict([[next_sleep, next_mood]])[0]
    return round(float(max(1.0, min(5.0, pred))), 1)


# прогноз и факт
def evaluate_forecast_history(df_user):
    if df_user is None or len(df_user) < 5:
        return None, None

    df_sorted = df_user.copy()
    if "date" in df_sorted.columns:
        df_sorted["_dt"] = pd.to_datetime(df_sorted["date"], errors="coerce")
        df_sorted = df_sorted.sort_values("_dt", kind="mergesort").reset_index(drop=True)
    else:
        df_sorted = df_sorted.reset_index(drop=True)

    df_sorted["sleep"] = pd.to_numeric(df_sorted["sleep"], errors="coerce")
    df_sorted["mood"] = pd.to_numeric(df_sorted["mood"], errors="coerce")
    df_sorted["energy"] = pd.to_numeric(df_sorted["energy"], errors="coerce")
    df_sorted = df_sorted.dropna(subset=["sleep", "mood", "energy"]).reset_index(drop=True)

    if len(df_sorted) < 5:
        return None, None

    records = []
    for i in range(4, len(df_sorted)):
        train_df = df_sorted.iloc[:i]
        model = RandomForestRegressor(n_estimators=100, random_state=42)
        model.fit(train_df[["sleep", "mood"]], train_df["energy"])

        ref_sleep = float(train_df["sleep"].tail(7).mean())
        ref_mood = float(train_df["mood"].tail(7).mean())
        pred_val = float(model.predict(pd.DataFrame([[ref_sleep, ref_mood]], columns=["sleep", "mood"]))[0])
        pred_val = max(1.0, min(5.0, round(pred_val, 1)))

        actual_val = float(df_sorted.loc[i, "energy"])
        abs_error = round(abs(pred_val - actual_val), 2)

        date_str = str(df_sorted.loc[i, "date"]) if "date" in df_sorted.columns else f"День {i + 1}"
        records.append({
            "Дата / запись": date_str,
            "Прогноз": pred_val,
            "Факт": round(actual_val, 1),
            "Отклонение": abs_error,
        })

    if not records:
        return None, None

    res_df = pd.DataFrame(records)
    mae = round(float(res_df["Отклонение"].mean()), 2)
    return res_df, mae


# Совет от ИИ (резервный локальный режим)
def _local_fallback_advise(note_text: str, pred_energy=None):
    text = (note_text or "").lower().strip()

    stress_markers = [
        "устал", "устала", "стресс", "не успел", "не успела",
        "контрольн", "сложн", "сон", "клонит в сон", "выгоран",
        "тревог", "перегруз", "тяжел", "мало спал", "мало спала",
    ]
    positive_markers = [
        "хорош", "отличн", "продуктив", "выспал", "отдохн",
        "спокойн", "успел", "успела", "легк", "рад", "рада", "бодр",
    ]

    stress_hits = sum(1 for word in stress_markers if word in text)
    pos_hits = sum(1 for word in positive_markers if word in text)

    if not text:
        tone_label = "Заметка не заполнена"
        stress_level = "Не оценён"
    elif stress_hits > pos_hits:
        tone_label = "Есть признаки усталости или напряжения"
        stress_level = "Повышенный"
    elif pos_hits > stress_hits:
        tone_label = "Преобладает позитивный настрой"
        stress_level = "Низкий"
    else:
        tone_label = "Нейтральный или смешанный фон"
        stress_level = "Умеренный"

    if pred_energy is not None and pred_energy < 2.8:
        advice = (
            "Завтра ожидается пониженный уровень энергии. Оставь на вечер только "
            "самое важное, убери лишние задачи и постарайся лечь пораньше."
        )
    elif stress_level == "Повышенный":
        advice = (
            "В заметке чувствуется напряжение. Сделай короткую паузу, переключи "
            "внимание и не накручивай себя — завтра начнёшь со свежей головой."
        )
    elif pred_energy is not None and pred_energy >= 3.8 and stress_level != "Повышенный":
        advice = (
            "Ресурсов хватает: хороший момент, чтобы закрыть сложную задачу или "
            "спокойно продвинуться по плану, но без перебора по времени."
        )
    else:
        advice = (
            "Ровный режим: держи баланс между делами и отдыхом и не забывай про "
            "полноценный сон."
        )

    return tone_label, stress_level, advice, "Локальный режим"


def analyze_note_and_advise(
    note_text: str,
    pred_energy=None,
    last_sleep=None,
    last_mood=None,
    last_energy=None,
):
    cleaned_note = (note_text or "").strip()
    secret_key = st.secrets.get("GIGACHAT_AUTH_KEY") if hasattr(st, "secrets") else ""
    auth_key = str(secret_key or os.getenv("GIGACHAT_AUTH_KEY", "")).strip()

    if not cleaned_note or not auth_key:
        return _local_fallback_advise(cleaned_note, pred_energy)

    metrics_parts = []
    if last_sleep is not None:
        metrics_parts.append(f"сон сегодня: {last_sleep} ч")
    if last_mood is not None:
        metrics_parts.append(f"настроение: {last_mood}/5")
    if last_energy is not None:
        metrics_parts.append(f"энергия: {last_energy}/5")
    if pred_energy is not None:
        metrics_parts.append(f"прогноз энергии на завтра: {pred_energy}/5")

    metrics_info = ", ".join(metrics_parts) if metrics_parts else "показатели не переданы"

    prompt = (
        "Ты бережный и практичный помощник-наставник для старшеклассника, который помогает предотвратить учебное выгорание.\n"
        "Проанализируй дневниковую заметку пользователя за день и его показатели.\n"
        f"Показатели: {metrics_info}.\n"
        f"Заметка пользователя: \"{cleaned_note}\"\n\n"
        "Дай конкретный, живой и полезный отклик. Избегай банальных фраз вроде «просто отдохни» или «не переживай». "
        "Обязательно зацепись за конкретные дела, дедлайны или эмоции из текста заметки и предложи понятный микро-план.\n"
        "Ответь строго в таком формате (без лишних вступлений):\n"
        "ТОНАЛЬНОСТЬ: <эмоциональный фон самой заметки пользователя, кратко, 2-4 слова>\n"
        "НАПРЯЖЕНИЕ: <Низкий / Умеренный / Повышенный>\n"
        "СОВЕТ: <развёрнутая, поддерживающая и конкретная рекомендация на 3-4 предложения: "
        "1) короткая поддержка по ситуации из заметки; "
        "2) 1-2 конкретных шага, как распределить силы и задачи на вечер/завтра с учётом прогноза энергии; "
        "3) рекомендация по восстановлению/сну. Пиши в одном абзаце без переносов строк, будь внимательным к деталям>"
    )

    try:
        with GigaChat(
            credentials=auth_key,
            scope="GIGACHAT_API_PERS",
            verify_ssl_certs=False,
        ) as giga:
            models_resp = giga.get_models()
            model_ids = [
                m.id_ for m in models_resp.data if getattr(m, "id_", None)
            ]
            chosen_model = next(
                (m for m in model_ids if "GigaChat" in m),
                model_ids[0] if model_ids else "GigaChat-2",
            )

            response = giga.chat(
                {
                    "model": chosen_model,
                    "messages": [{"role": "user", "content": prompt}],
                }
            )
            raw_answer = response.choices[0].message.content.strip()

        tone_label = ""
        stress_level = ""
        advice = ""
        other_lines = []

        for line in raw_answer.splitlines():
            line_clean = line.strip().strip("*")
            if not line_clean:
                continue
            upper = line_clean.upper()
            if upper.startswith("ТОНАЛЬНОСТЬ:"):
                tone_label = line_clean.split(":", 1)[1].strip()
            elif upper.startswith("НАПРЯЖЕНИЕ:"):
                stress_level = line_clean.split(":", 1)[1].strip()
            elif upper.startswith("СОВЕТ:"):
                advice = line_clean.split(":", 1)[1].strip()
            else:
                other_lines.append(line_clean)

        # Если GigaChat написал тональность первой строкой без префикса "ТОНАЛЬНОСТЬ:"
        if not tone_label and other_lines:
            tone_label = other_lines[0].capitalize()

        if tone_label and stress_level and advice:
            return tone_label, stress_level, advice, "GigaChat API"

        return _local_fallback_advise(cleaned_note, pred_energy)

    except Exception as e:
        st.caption(f"Fallback причина: {e}")
        return _local_fallback_advise(cleaned_note, pred_energy)
# Вкладка 1: ДНЕВНИК (анкета)
with tab_journal:
    st.subheader("Заполнить данные за сегодня")

    sleep_hours = st.slider("Сколько часов ты спала?", 0, 12, 7, 1)
    st.write("")
    mood = st.slider("А как оценишь настроение?", 1, 5, 3, 1)
    st.write("")

    st.write("Уровень энергии:")
    if "energy" not in st.session_state:
        st.session_state.energy = 3

    cols = st.columns(5)
    for i in range(1, 6):
        with cols[i - 1]:
            btn_type = "primary" if st.session_state.energy == i else "secondary"
            if st.button(str(i), key=f"energy_btn_{i}", type=btn_type):
                st.session_state.energy = i
                st.rerun()

    st.write("")

    note = st.text_area(
        "Как прошел твой день?\n"
        "Чем подробнее напишешь, тем точнее будет прогноз :) \n"
        "ВНИМАНИЕ! Не указывай в заметке пароли, фамилии и личные данные других людей."
    )

    st.markdown('<div class="main-submit">', unsafe_allow_html=True)
    if st.button("ОТМЕТИТЬ ДЕНЬ", type="primary", key="submit_day"):
        pid = st.session_state.get("participant_id", "").strip()
        if not pid:
            st.warning(
                "Сначала введите свой ID участника в боковой панели слева, чтобы"
                " сохранить запись."
            )
            st.stop()

        today_str = datetime.date.today().isoformat()
        df_all = load_all_checkins()
        df_user = df_all[df_all["participant_id"] == pid].copy()

        new_entry_df = pd.DataFrame([{
            "participant_id": pid,
            "date": today_str,
            "sleep": float(sleep_hours),
            "mood": int(mood),
            "energy": int(st.session_state.energy),
            "note": str(note or "").strip(),
        }])
        df_with_today = pd.concat([df_user, new_entry_df], ignore_index=True)

        pred_next = predict_next_energy(
            df_with_today, next_sleep=float(sleep_hours), next_mood=int(mood),
        )
        add_checkin(
            participant_id=pid,
            date_str=today_str,
            sleep=sleep_hours,
            mood=mood,
            energy=st.session_state.energy,
            note=note,
            forecast_next=pred_next,
        )
        st.success(
            f"✨ День отмечен! Сон: {sleep_hours} ч, Энергия:"
            f" {st.session_state.energy}/5, Настроение: {mood}/5"
        )
    st.markdown("</div>", unsafe_allow_html=True)


# Загружаем записи из Google Таблицы один раз за перерисовку страницы
df_all = load_all_checkins()
pid = st.session_state["participant_id"]
df_user = (
    df_all[df_all["participant_id"] == pid].sort_values("id", ascending=True).copy()
    if not df_all.empty
    else pd.DataFrame(columns=COLUMNS)
)


# Вкладка 2: ПРОГНОЗ
# Вкладка 2: ПРОГНОЗ
with tab_forecast:
    st.subheader("Интеллектуальный прогноз от ИИ")

    # Оставляем только полностью заполненные записи для модели
    clean_user_df = df_user.dropna(subset=["sleep", "mood", "energy"])

    pred_energy = None
    if len(clean_user_df) < 5:
        st.info(
            "Нужно хотя бы 5 полностью заполненных записей в базе, чтобы обучить модель Случайного леса "
            "и рассчитать прогноз энергии на завтра."
        )
    else:
        avg_sleep = round(float(clean_user_df["sleep"].tail(7).mean()), 1)
        avg_mood = int(round(float(clean_user_df["mood"].tail(7).mean())))

        pred_energy = predict_next_energy(clean_user_df, avg_sleep, avg_mood)
        st.metric(
            label="Прогноз уровня энергии на завтра",
            value=f"{pred_energy} / 5",
        )
        st.caption(
            f"Ориентир: ~{avg_sleep} ч сна и настроение {avg_mood}/5"
        )

        if pred_energy is not None and pred_energy < 2.8:
            st.warning(
                "Внимание: модель прогнозирует сниженный уровень энергии. Лучше не"
                " планировать перегрузку и пораньше лечь спать."
            )
        else:
            st.success(
                "Прогноз благоприятный: уровень энергии должен быть стабильным."
            )

    # Анализ заметки и персональный совет — показываем всегда, если есть хотя бы 1 запись
    st.divider()
    st.subheader("Анализ заметки и персональный совет")

    if df_user.empty:
        st.info(
            "Пока записей нет — заполни форму во вкладке «Дневник»."
        )
    else:
        last_row = df_user.iloc[-1]
        raw_note = str(last_row.get("note", "") or "").strip()
        last_note = "" if raw_note.lower() in ("nan", "none") else raw_note
        last_sleep = last_row.get("sleep")
        last_mood = last_row.get("mood")
        last_energy = last_row.get("energy")

        tone_label, stress_level, advice_text, mode_used = analyze_note_and_advise(
            last_note,
            pred_energy=pred_energy,
            last_sleep=last_sleep,
            last_mood=last_mood,
            last_energy=last_energy,
        )

        if last_note:
            st.markdown(f"**Последняя заметка:** «{last_note}»")
        else:
            st.markdown("**Последняя заметка:** *не заполнена.*")

        st.markdown(f"**Тональность:** {tone_label}")
        st.markdown(f"**Уровень напряжения по тексту:** {stress_level}")
        st.info(f"**Совет на завтра:** {advice_text}")
        st.caption(f"Источник ответа: {mode_used}")

    # Проверка точности прогноза на прошлых записях (MAE) — от 5 записей
    st.divider()
    st.subheader("Проверка точности прогноза на прошлых записях")
    history_df, mae_val = evaluate_forecast_history(df_user)

    if history_df is None:
        st.info(
            "Для автоматического сравнения «Прогноз vs Факт» нужно минимум 5 записей пользователя. "
        )
    else:
        st.caption(
            "На каждом шаге модель обучалась на предыдущих записях и оценивалась по фактическому уровню энергии:"
        )
        st.metric("Средняя абсолютная ошибка (MAE)", f"{mae_val} / 5")
        st.dataframe(history_df, use_container_width=True, hide_index=True)

# Вкладка 3: ГРАФИКИ
with tab_charts:
    st.subheader("Графики и динамика показателей")

    if df_user.empty:
        st.info("Пока записей нет — заполни форму во вкладке «Дневник»")
    else:
        df_sorted = df_user.sort_values("id", ascending=True).copy()
        df_charts = df_user.sort_values("id", ascending=False).copy()

        metric_map = {
            "Энергия": "energy",
            "Сон (ч)": "sleep",
            "Настроение": "mood",
        }
        available_metrics = [
            label for label, col in metric_map.items() if col in df_sorted.columns
        ]

        c_metric, c_window = st.columns(2)
        selected_label = c_metric.selectbox(
            "Показатель на графике", available_metrics
        )
        window_options = ["Все записи", "Последние 7 записей", "Последние 14 записей"]
        selected_window = c_window.selectbox("Период", window_options)

        plot_df = df_sorted.copy()
        if selected_window == "Последние 7 записей":
            plot_df = plot_df.tail(7)
        elif selected_window == "Последние 14 записей":
            plot_df = plot_df.tail(14)

        col_name = metric_map[selected_label]
        x_col = "date" if "date" in plot_df.columns else "id"
        chart_df = plot_df.set_index(x_col)[[col_name]].rename(
            columns={col_name: selected_label}
        )
        st.line_chart(chart_df, width="stretch")

        st.divider()
        st.subheader("Таблица записей")

        display_cols = [
            c
            for c in ["date", "sleep", "mood", "energy", "note"]
            if c in df_charts.columns
        ]
        table_df = df_charts[display_cols].rename(
            columns={
                "date": "Дата",
                "sleep": "Сон (ч)",
                "mood": "Настроение",
                "energy": "Энергия",
                "note": "Заметка",
            }
        )

        col_cfg = {}
        if "Сон (ч)" in table_df.columns:
            col_cfg["Сон (ч)"] = st.column_config.NumberColumn(format="%.1f ч")
        if "Настроение" in table_df.columns:
            col_cfg["Настроение"] = st.column_config.NumberColumn(format="%d / 5")
        if "Энергия" in table_df.columns:
            col_cfg["Энергия"] = st.column_config.NumberColumn(format="%d / 5")
        if "Заметка" in table_df.columns:
            col_cfg["Заметка"] = st.column_config.TextColumn(width="large")

        st.dataframe(
            table_df,
            hide_index=True,
            width="stretch",
            column_config=col_cfg,
        )

        if len(df_charts) >= 3:
            st.divider()
            st.subheader("Математический анализ связей (коэффициент Пирсона)")

            corr_sleep_energy = df_charts["sleep"].corr(
                df_charts["energy"], method="pearson"
            )
            corr_sleep_mood = df_charts["sleep"].corr(
                df_charts["mood"], method="pearson"
            )
            corr_mood_energy = df_charts["mood"].corr(
                df_charts["energy"], method="pearson"
            )

            st.metric("Сон ↔ Энергия", f"{corr_sleep_energy:.2f}")
            st.metric("Сон ↔ Настроение", f"{corr_sleep_mood:.2f}")
            st.metric("Настроение ↔ Энергия", f"{corr_mood_energy:.2f}")

            abs_r = abs(corr_sleep_energy)
            if abs_r >= 0.7:
                strength = "сильная"
            elif abs_r >= 0.4:
                strength = "умеренная"
            else:
                strength = "слабая"

            direction = "прямая" if corr_sleep_energy >= 0 else "обратная"
            st.info(
                "Связь между продолжительностью сна и уровнем энергии:"
                f" **{strength} {direction}** ($r = {corr_sleep_energy:.2f}$)."
            )
        else:
            st.caption(
                "Добавь хотя бы 3 записи, чтобы рассчитать коэффициент Пирсона."
            )