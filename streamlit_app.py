import math
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components


st.set_page_config(
    page_title="미지의 바다 생물 발견! — 원으로 만드는 나만의 생물",
    page_icon="🐠",
    layout="wide",
)

creature_canvas_component = components.declare_component(
    "gdp_dashboard_creature_canvas",
    path=str(Path(__file__).parent / "creature_canvas"),
)

PI = 3
RADII = list(range(2, 21, 2))
SHAPES = {"원": "circle", "반원": "semicircle", "1/4원": "quarter"}
SHAPE_LABELS = {value: key for key, value in SHAPES.items()}
COLORS = {
    "빨강": "#ef476f",
    "주황": "#ff8c42",
    "노랑": "#ffd166",
    "초록": "#63b995",
    "파랑": "#4d96ff",
    "남색": "#3155a6",
    "보라": "#9b72cf",
    "분홍": "#f284b6",
    "갈색": "#a47148",
    "검정": "#34343a",
}
HABITATS = {
    "심해": {
        "icon": "🌌",
        "tagline": "어둠 속에서 먹이를 찾는 생물",
        "mission": "큰 눈과 빛나는 촉수처럼, 어둠 속에서 먹이를 찾는 데 도움이 되는 특징을 상상해 보세요.",
        "background": "#142b4b",
    },
    "해협": {
        "icon": "🌊",
        "tagline": "센 물살을 견디는 생물",
        "mission": "바위를 붙잡고 물살을 버티는 지느러미처럼, 센 물살에 맞설 몸의 특징을 생각해 보세요.",
        "background": "#bce8e7",
    },
    "산호초": {
        "icon": "🪸",
        "tagline": "포식자의 눈을 피하는 생물",
        "mission": "산호와 비슷한 색과 모양의 비늘처럼, 주변에 숨는 데 도움이 될 특징을 떠올려 보세요.",
        "background": "#c8f0dc",
    },
}
HABITAT_CREATURES = {
    "심해": [
        ("🐟", "초롱아귀", "빛나는 미끼로 어두운 바다에서 먹이를 유인해요."),
        ("🦑", "대왕오징어", "큰 눈으로 희미한 빛을 살펴요."),
        ("🐙", "덤보문어", "부드러운 지느러미로 깊은 바닷속을 움직여요."),
    ],
    "해협": [
        ("🐠", "빨판고기", "배의 빨판으로 바위에 단단히 붙어요."),
        ("🐟", "연어", "힘찬 꼬리로 센 물살을 헤엄쳐요."),
        ("🦀", "바위게", "바위틈을 붙잡고 물살을 견뎌요."),
    ],
    "산호초": [
        ("🐠", "흰동가리", "산호 사이에 숨어 포식자를 피해요."),
        ("🐡", "나비고기", "화려한 무늬로 산호 사이에 섞여요."),
        ("🐙", "문어", "주변에 맞춰 몸의 색과 무늬를 바꿔요."),
    ],
}


def initialize_state() -> None:
    defaults = {
        "habitat": None,
        "page": "habitat",
        "parts": [],
        "active_question": None,
        "question_count": 0,
        "earned_question_ids": set(),
        "hint": "",
        "feedback": "",
        "animal_name": "",
        "animal_feature": "",
        "published": False,
        "reveal_habitat": False,
        "reflection": "",
        "edit_part_ids": None,
        "last_canvas_event_id": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def clear_active_question() -> None:
    st.session_state.active_question = None
    st.session_state.hint = ""
    st.session_state.feedback = ""


def shape_measure(radius: int, shape: str, measure: str) -> float:
    """Return area or the full boundary length using pi = 3."""
    if measure == "넓이":
        fraction = {"circle": 1, "semicircle": 0.5, "quarter": 0.25}[shape]
        return PI * radius**2 * fraction

    curved_edge = {"circle": 6, "semicircle": 3, "quarter": 6 / 4}[shape] * radius
    straight_edges = {"circle": 0, "semicircle": 2, "quarter": 2}[shape] * radius
    return curved_edge + straight_edges


def shape_formula(radius: int, shape: str, measure: str) -> str:
    if measure == "넓이":
        fraction = {"circle": "3", "semicircle": "3 ÷ 2", "quarter": "3 ÷ 4"}[shape]
        return f"{fraction} × {radius} × {radius}"
    formulas = {
        "circle": f"6 × {radius}",
        "semicircle": f"3 × {radius} + 2 × {radius}",
        "quarter": f"6 × {radius} ÷ 4 + 2 × {radius}",
    }
    return formulas[shape]


def format_number(value: float) -> str:
    number = float(value)
    return str(int(number)) if number.is_integer() else f"{number:g}"


def make_shape_svg(item: dict) -> str:
    cx = item["x"] / 100 * 600
    cy = 360 - item["y"] / 100 * 360
    radius = item["radius"] * 5
    color = COLORS[item["color"]]
    shape = item["shape"]
    rotation = item.get("rotation", 0)
    common = 'stroke="#ffffff" stroke-width="3" stroke-linejoin="round"'

    if shape == "circle":
        body = (
            f'<circle cx="{cx:g}" cy="{cy:g}" r="{radius:g}" fill="{color}" '
            f'fill-opacity=".92" {common}/>'
        )
    elif shape == "semicircle":
        body = (
            f'<path d="M {cx-radius:g} {cy:g} A {radius:g} {radius:g} 0 0 0 '
            f'{cx+radius:g} {cy:g} Z" fill="{color}" fill-opacity=".92" {common}/>'
        )
    else:
        body = (
            f'<path d="M {cx:g} {cy:g} L {cx:g} {cy-radius:g} '
            f'A {radius:g} {radius:g} 0 0 1 {cx+radius:g} {cy:g} Z" '
            f'fill="{color}" fill-opacity=".92" {common}/>'
        )
    return f'<g transform="rotate({rotation} {cx:g} {cy:g})">{body}</g>'


def make_boundary_highlight_svg(item: dict) -> str:
    cx = item["x"] / 100 * 600
    cy = 360 - item["y"] / 100 * 360
    radius = item["radius"] * 5
    shape = item["shape"]
    if shape == "semicircle":
        paths = (
            f'<path d="M {cx-radius:g} {cy:g} A {radius:g} {radius:g} 0 0 0 '
            f'{cx+radius:g} {cy:g}" stroke="#f97316"/>'
            f'<path d="M {cx-radius:g} {cy:g} H {cx+radius:g}" stroke="#2563eb"/>'
        )
    elif shape == "quarter":
        paths = (
            f'<path d="M {cx:g} {cy-radius:g} A {radius:g} {radius:g} 0 0 1 '
            f'{cx+radius:g} {cy:g}" stroke="#f97316"/>'
            f'<path d="M {cx:g} {cy:g} V {cy-radius:g} M {cx:g} {cy:g} '
            f'H {cx+radius:g}" stroke="#2563eb"/>'
        )
    else:
        return ""
    return (
        f'<g transform="rotate({item.get("rotation", 0)} {cx:g} {cy:g})" '
        'fill="none" stroke-width="2.67" stroke-linecap="round">'
        f'{paths}</g>'
    )


def drawing_svg(items: list[dict], habitat: str | None = None) -> str:
    if habitat is None:
        backdrop = (
            '<rect width="600" height="360" rx="22" fill="#effbf5"/>'
            '<path d="M30 30H570M30 90H570M30 150H570M30 210H570M30 270H570M30 330H570 '
            'M30 30V330M90 30V330M150 30V330M210 30V330M270 30V330M330 30V330'
            'M390 30V330M450 30V330M510 30V330M570 30V330" '
            'stroke="#b8ded0" stroke-width="1" stroke-dasharray="2 7"/>'
        )
    elif habitat == "심해":
        backdrop = (
            '<rect width="600" height="360" rx="22" fill="#142b4b"/>'
            '<circle cx="92" cy="68" r="3" fill="#d7f3ff"/><circle cx="500" cy="90" r="2" fill="#d7f3ff"/>'
            '<circle cx="440" cy="285" r="3" fill="#a5dfff"/><circle cx="155" cy="280" r="2" fill="#a5dfff"/>'
            '<circle cx="330" cy="50" r="2" fill="#d7f3ff"/><circle cx="545" cy="210" r="2" fill="#d7f3ff"/>'
        )
    elif habitat == "해협":
        backdrop = (
            '<rect width="600" height="360" rx="22" fill="#bce8e7"/>'
            '<path d="M0 95 Q100 70 200 95 T400 95 T600 95 M0 130 Q100 105 200 130 T400 130 T600 130" '
            'fill="none" stroke="#76c8d0" stroke-width="5" opacity=".65"/>'
            '<path d="M0 300 Q100 275 200 300 T400 300 T600 300V360H0Z" fill="#92c8a9"/>'
            '<path d="M395 300 Q415 245 455 267 Q490 225 520 280 Q555 255 600 295V330H390Z" fill="#718985"/>'
        )
    else:
        backdrop = (
            '<rect width="600" height="360" rx="22" fill="#c8f0dc"/>'
            '<path d="M0 300 Q100 278 200 300 T400 300 T600 300V360H0Z" fill="#7fc8ad"/>'
            '<path d="M72 302 Q62 260 84 232 M84 278 Q112 264 122 236 M84 286 Q52 270 47 244" '
            'fill="none" stroke="#e9829d" stroke-width="14" stroke-linecap="round"/>'
            '<path d="M526 305 Q510 264 526 234 M526 280 Q552 265 562 240 M526 284 Q498 264 490 245" '
            'fill="none" stroke="#f4a261" stroke-width="13" stroke-linecap="round"/>'
            '<circle cx="178" cy="82" r="8" fill="#ffffff" opacity=".45"/>'
            '<circle cx="450" cy="112" r="5" fill="#ffffff" opacity=".5"/>'
        )

    shapes = "".join(make_shape_svg(item) for item in items)
    return (
        '<svg width="100%" viewBox="0 0 600 360" role="img" '
        'aria-label="원으로 만든 바다 생물 그림판" xmlns="http://www.w3.org/2000/svg">'
        f"{backdrop}{shapes}</svg>"
    )


def show_drawing(items: list[dict], habitat: str | None = None, height: int = 400) -> None:
    artwork = drawing_svg(items, habitat)
    st.iframe(
        f'<style>html,body{{margin:0;background:transparent}}</style>{artwork}',
        width="stretch",
        height=height,
        alt="완성 중인 바다 생물 그림판",
    )


def render_progress() -> None:
    page = st.session_state.page
    if st.session_state.habitat is None:
        current = 0
    elif page == "finish" or page == "complete":
        current = 3
    elif page == "board":
        current = 2
    else:
        current = 1
    labels = ["서식지 선택", "부품 선택·문제 풀이", "생물 조립", "완성·공유"]
    cols = st.columns(4)
    for index, (column, label) in enumerate(zip(cols, labels)):
        style = (
            "background:#c8fff0;color:#07574c;border:2px solid #6be0bc;"
            if index <= current
            else "background:#f4fffc;color:#39716d;border:1px solid #c5e9df;"
        )
        with column:
            st.markdown(
                f'<div style="text-align:center;padding:12px 6px;border-radius:16px;'
                f'font-weight:700;{style}">{index + 1}. {label}</div>',
                unsafe_allow_html=True,
            )
    st.markdown("")


def render_creature_guide() -> None:
    st.markdown("#### 🐚 탐사 생물 도감")
    st.caption("바다 생물의 특징을 아이디어로 살펴보세요. 어떤 도형을 쓸지는 여러분이 정해요!")
    columns = st.columns(3)
    for (emoji, name, feature), column in zip(HABITAT_CREATURES[st.session_state.habitat], columns):
        with column:
            with st.container(border=True):
                st.markdown(f"### {emoji} {name}")
                st.markdown(feature)


def render_habitat_selection() -> None:
    st.markdown(
        '<div class="hero"><div class="eyebrow">오늘의 탐험</div>'
        '<h1>미지의 바다 생물 발견!</h1>'
        '<p>원을 모아 나만의 생물을 만들고, 어떤 바다에 사는지 친구에게 맞혀 보세요.</p></div>',
        unsafe_allow_html=True,
    )
    st.subheader("어떤 바다를 탐험할까요?")
    columns = st.columns(3)
    for (name, habitat), column in zip(HABITATS.items(), columns):
        with column:
            with st.container(border=True):
                st.markdown(f"## {habitat['icon']} {name}")
                st.markdown(f"**{habitat['tagline']}**")
                st.caption(habitat["mission"])
                if st.button(f"{name}를 선택해요", key=f"habitat_{name}", type="primary", use_container_width=True):
                    st.session_state.habitat = name
                    st.session_state.page = "problem"
                    st.rerun()


def get_hint(question: dict, answer: float, correct_answer: float) -> str:
    shape = question["shape"]
    radius = question["radius"]
    measure = question["measure"]
    if measure == "둘레" and shape == "semicircle" and math.isclose(answer, 3 * radius):
        return "둥근 부분의 길이는 맞았어요. 테두리를 한 바퀴 돌려면 어떤 곧은 부분도 지나야 할까요?"
    if measure == "둘레" and shape == "quarter" and math.isclose(answer, 6 * radius / 4):
        return "둥근 부분 말고도 곧은 변이 있어요. 곧은 변은 몇 개이고, 각각의 길이는 얼마인가요?"
    if (
        measure == "넓이"
        and shape in {"semicircle", "quarter"}
        and math.isclose(answer, PI * radius**2)
    ):
        return "지금 구한 값은 원 전체의 넓이예요. 필요한 부품은 원 전체를 몇 등분한 것 중 하나인가요?"
    if measure == "둘레":
        return "테두리를 따라가며 둥근 부분과 곧은 변을 모두 확인해 보세요."
    return "도형 안쪽의 넓이를 생각해 보세요. 원 전체에서 필요한 부분만 골라야 해요."


def make_piece(question: dict) -> dict:
    piece_id = question["id"]
    return {
        "id": piece_id,
        "shape": question["shape"],
        "radius": question["radius"],
        "color": "파랑",
        "x": 50,
        "y": 50,
        "rotation": 0,
        "placed": False,
    }


def place_piece(piece: dict) -> None:
    if piece["placed"]:
        return
    placed_count = sum(part["placed"] for part in st.session_state.parts)
    piece["x"] = 25 + (placed_count * 17) % 55
    piece["y"] = 28 + (placed_count * 19) % 48
    piece["placed"] = True
    st.session_state.edit_part_ids = [piece["id"]]


def sync_creature_canvas_event(canvas_event: dict, placed_parts: list[dict]) -> bool:
    event_id = canvas_event.get("event_id")
    if not isinstance(event_id, str) or not event_id:
        st.warning("그림판 이벤트를 확인하지 못했어요. 다시 선택하거나 이동해 주세요.")
        return False
    if event_id == st.session_state.last_canvas_event_id:
        return False

    action = canvas_event.get("action")
    selected_ids = canvas_event.get("selected_ids")
    if action not in {"selection", "move", "place"} or not isinstance(selected_ids, list):
        st.warning("그림판에서 선택 정보를 확인하지 못했어요.")
        st.session_state.last_canvas_event_id = event_id
        return False

    if action == "place":
        piece_id = canvas_event.get("piece_id")
        x = canvas_event.get("x")
        y = canvas_event.get("y")
        available_by_id = {
            piece["id"]: piece for piece in st.session_state.parts if not piece["placed"]
        }
        if (
            not isinstance(piece_id, str)
            or piece_id not in available_by_id
            or selected_ids != [piece_id]
            or isinstance(x, bool)
            or isinstance(y, bool)
            or not isinstance(x, (int, float))
            or not isinstance(y, (int, float))
            or not math.isfinite(x)
            or not math.isfinite(y)
        ):
            st.warning("보관함 부품을 그림판에 배치하지 못했어요. 다시 끌어놓아 주세요.")
            st.session_state.last_canvas_event_id = event_id
            return False

        piece = available_by_id[piece_id]
        piece["x"] = round(max(5, min(95, x)))
        piece["y"] = round(max(5, min(95, y)))
        piece["placed"] = True
        st.session_state.edit_part_ids = [piece_id]
        st.session_state[f"edit_x_{piece_id}"] = piece["x"]
        st.session_state[f"edit_y_{piece_id}"] = piece["y"]
        st.session_state.last_canvas_event_id = event_id
        return True

    placed_by_id = {piece["id"]: piece for piece in placed_parts}
    valid_selected_ids = [
        part_id
        for part_id in selected_ids
        if isinstance(part_id, str) and part_id in placed_by_id
    ]
    if action == "move":
        position_updates = canvas_event.get("parts")
        if not isinstance(position_updates, list) or len(position_updates) != len(placed_parts):
            st.warning("그림판의 위치 정보를 확인하지 못했어요.")
            st.session_state.last_canvas_event_id = event_id
            return False
        for update in position_updates:
            if not isinstance(update, dict) or update.get("id") not in placed_by_id:
                st.warning("그림판의 부품 정보를 확인하지 못했어요.")
                st.session_state.last_canvas_event_id = event_id
                return False
            x = update.get("x")
            y = update.get("y")
            if (
                not isinstance(x, (int, float))
                or not isinstance(y, (int, float))
                or not math.isfinite(x)
                or not math.isfinite(y)
            ):
                st.warning("그림판에서 받은 위치 값이 올바르지 않아요.")
                st.session_state.last_canvas_event_id = event_id
                return False
        for update in position_updates:
            piece = placed_by_id[update["id"]]
            piece["x"] = round(max(5, min(95, update["x"])))
            piece["y"] = round(max(5, min(95, update["y"])))
            st.session_state[f"edit_x_{piece['id']}"] = piece["x"]
            st.session_state[f"edit_y_{piece['id']}"] = piece["y"]

    st.session_state.edit_part_ids = valid_selected_ids
    st.session_state.last_canvas_event_id = event_id
    return False


def update_selected_pieces_color() -> None:
    selected_color = st.session_state.edit_group_color
    if selected_color not in COLORS:
        return
    selected_ids = set(st.session_state.edit_part_ids or [])
    for piece in st.session_state.parts:
        if piece["placed"] and piece["id"] in selected_ids:
            piece["color"] = selected_color


def update_piece_value(piece_id: str, field: str) -> None:
    value = st.session_state[f"edit_{field}_{piece_id}"]
    for part in st.session_state.parts:
        if part["id"] == piece_id:
            part[field] = value
            return


def render_problem_page() -> None:
    habitat = HABITATS[st.session_state.habitat]
    st.markdown(f"### {habitat['icon']} {st.session_state.habitat} 탐험")
    st.info(f"**설계 미션:** {habitat['mission']} 모양과 도형 조합은 여러분이 직접 정해요!")
    render_creature_guide()
    action_cols = st.columns([1, 1, 4])
    with action_cols[0]:
        if st.button("생물 조립 보기", use_container_width=True):
            clear_active_question()
            st.session_state.page = "board"
            st.rerun()
    with action_cols[1]:
        if st.button("서식지 다시 선택", use_container_width=True):
            clear_active_question()
            st.session_state.habitat = None
            st.session_state.page = "habitat"
            st.rerun()

    question = st.session_state.active_question
    if question is None:
        st.subheader("필요한 부품부터 골라요")
        selection_cols = st.columns([1, 1, 1.5])
        with selection_cols[0]:
            shape_label = st.selectbox("만들 도형", list(SHAPES), key="selected_shape")
        with selection_cols[1]:
            radius = st.selectbox("반지름", RADII, key="selected_radius")
        with selection_cols[2]:
            st.markdown("#### 도형 미리보기")
            st.caption("아래 그림은 그림판과 같은 비율이에요. 테두리를 살펴보세요.")
            preview = {
                "shape": SHAPES[shape_label],
                "radius": radius,
                "color": "파랑",
                "x": 50,
                "y": 50,
                "rotation": 0,
            }
            st.iframe(
                f'<style>html,body{{margin:0;background:transparent}}</style>'
                f'<svg width="100%" viewBox="0 0 600 360" xmlns="http://www.w3.org/2000/svg">'
                f'<rect width="600" height="360" rx="22" fill="#effbf5"/>'
                f'<path d="M30 30H570M30 90H570M30 150H570M30 210H570M30 270H570M30 330H570 '
                f'M30 30V330M90 30V330M150 30V330M210 30V330M270 30V330M330 30V330'
                f'M390 30V330M450 30V330M510 30V330M570 30V330" '
                f'stroke="#b8ded0" stroke-width="1" stroke-dasharray="2 7"/>'
                f'{make_shape_svg(preview)}</svg>',
                width="stretch",
                height=230,
                alt="선택한 도형 미리보기",
            )
        st.caption("원주율은 이 활동에서만 3으로 계산해요. 문제는 둘레와 넓이가 번갈아 나와요.")
        if st.button("이 부품 문제 받기", type="primary", use_container_width=True):
            measure = "둘레" if st.session_state.question_count % 2 == 0 else "넓이"
            question_id = f"question-{st.session_state.question_count + 1}"
            st.session_state.question_count += 1
            st.session_state.active_question = {
                "id": question_id,
                "shape": SHAPES[shape_label],
                "shape_label": shape_label,
                "radius": radius,
                "measure": measure,
                "solved": False,
            }
            st.session_state.hint = ""
            st.session_state.feedback = ""
            st.rerun()
        return

    shape_label = question["shape_label"]
    radius = question["radius"]
    measure = question["measure"]
    preview = {
        "shape": question["shape"],
        "radius": radius * 2,
        "color": "파랑",
        "x": 50,
        "y": 50,
        "rotation": 0,
    }
    problem_cols = st.columns([1, 1.5])
    with problem_cols[0]:
        st.markdown("#### 이번 부품")
        st.markdown(f"**반지름 {radius}인 {shape_label}**")
        st.iframe(
            f'<style>html,body{{margin:0;background:transparent}}</style>'
            f'<svg width="100%" viewBox="0 -40 600 440" xmlns="http://www.w3.org/2000/svg">'
            f'<rect y="-40" width="600" height="440" rx="22" fill="#effbf5"/>'
            f'{make_shape_svg(preview)}{make_boundary_highlight_svg(preview)}</svg>',
            width="stretch",
            height=230,
            alt="문제에 나온 도형",
        )
        if question["shape"] in {"semicircle", "quarter"}:
            straight_edge_label = "지름" if question["shape"] == "semicircle" else "반지름(곧은 변)"
            st.markdown(
                '<div style="display:flex;gap:18px;flex-wrap:wrap;font-weight:700">'
                '<span style="color:#f97316">━ 호</span>'
                f'<span style="color:#2563eb">━ {straight_edge_label}</span></div>',
                unsafe_allow_html=True,
            )
    with problem_cols[1]:
        st.subheader(f"{measure}를 구해 부품을 얻어요")
        st.markdown(
            f"원주율은 **3**이에요. 반지름이 **{radius}**인 "
            f"**{shape_label}**의 **{measure}**는 얼마일까요?"
        )
        if measure == "둘레":
            st.warning("둘레는 둥근 부분뿐 아니라 곧은 변까지 모두 더한 테두리 길이예요.")
        else:
            st.caption("넓이는 도형 안쪽의 크기예요.")
        with st.form(f"answer_form_{question['id']}"):
            answer = st.number_input(
                "정답 (숫자만 입력)",
                min_value=0,
                step=1,
                value=0,
                key=f"answer_{question['id']}",
            )
            submitted = st.form_submit_button("답 확인하기", type="primary", use_container_width=True)
        if submitted and not question["solved"]:
            correct_answer = shape_measure(radius, question["shape"], measure)
            if math.isclose(answer, correct_answer, abs_tol=0.001):
                if question["id"] not in st.session_state.earned_question_ids:
                    st.session_state.parts.append(make_piece(question))
                    st.session_state.earned_question_ids.add(question["id"])
                question["solved"] = True
                st.session_state.hint = ""
                st.session_state.feedback = (
                    f"정답이에요! {shape_formula(radius, question['shape'], measure)} "
                    f"= {format_number(correct_answer)}. 부품을 얻었어요!"
                )
                st.rerun()
            else:
                st.session_state.hint = get_hint(question, answer, correct_answer)
                st.rerun()

    if st.session_state.hint and not question["solved"]:
        st.warning(st.session_state.hint)
    if question["solved"]:
        st.success(st.session_state.feedback)
        earned_piece = next(
            (piece for piece in st.session_state.parts if piece["id"] == question["id"]),
            None,
        )
        if earned_piece is not None:
            result_cols = st.columns(2)
            with result_cols[0]:
                if st.button("그림판에 놓기", type="primary", use_container_width=True):
                    place_piece(earned_piece)
                    clear_active_question()
                    st.session_state.page = "board"
                    st.rerun()
            with result_cols[1]:
                if st.button("부품 더 얻기", use_container_width=True):
                    st.session_state.active_question = None
                    st.session_state.page = "problem"
                    st.rerun()


def render_board_page() -> None:
    habitat_name = st.session_state.habitat
    habitat = HABITATS[habitat_name]
    st.markdown(f"### {habitat['icon']} {habitat_name}에서 생물 조립하기")
    st.info(f"**설계 미션:** {habitat['mission']}")
    nav_cols = st.columns([1, 1, 3])
    with nav_cols[0]:
        if st.button("부품 선택·문제 풀이", use_container_width=True):
            clear_active_question()
            st.session_state.page = "problem"
            st.rerun()
    with nav_cols[1]:
        if st.button("부품 더 얻기", type="primary", use_container_width=True):
            clear_active_question()
            st.session_state.page = "problem"
            st.rerun()

    available_parts = [piece for piece in st.session_state.parts if not piece["placed"]]
    placed_parts = [piece for piece in st.session_state.parts if piece["placed"]]
    placed_by_id = {piece["id"]: piece for piece in placed_parts}
    previous_selection = st.session_state.edit_part_ids
    selected_ids = (
        [part_id for part_id in previous_selection if part_id in placed_by_id]
        if previous_selection is not None
        else []
    )
    if placed_parts and (
        previous_selection is None or (previous_selection and not selected_ids)
    ):
        selected_ids = [placed_parts[0]["id"]]
    st.session_state.edit_part_ids = selected_ids
    st.markdown(f"**부품 보관함:** {len(available_parts)}개 남음 · **그림판:** {len(placed_parts)}개 배치")
    st.caption(
        "그림판 아래 보관함의 부품을 끌어놓아 배치하세요. 캔버스의 빈 곳에서 드래그해 여러 도형을 "
        "선택하고, 선택한 도형 중 하나를 드래그하면 함께 이동합니다. Shift+클릭으로 선택을 조정할 수 있어요."
    )
    canvas_result = creature_canvas_component(
        background_svg=drawing_svg([], habitat_name),
        parts=[
            {
                "id": piece["id"],
                "shape": piece["shape"],
                "radius": piece["radius"],
                "color": COLORS[piece["color"]],
                "x": piece["x"],
                "y": piece["y"],
                "rotation": piece["rotation"],
            }
            for piece in placed_parts
        ],
        available_parts=[
            {
                "id": piece["id"],
                "shape": piece["shape"],
                "shape_label": SHAPE_LABELS[piece["shape"]],
                "radius": piece["radius"],
                "color": COLORS[piece["color"]],
            }
            for piece in available_parts
        ],
        selected_ids=selected_ids,
        key="creature_canvas",
    )
    if isinstance(canvas_result, dict):
        if sync_creature_canvas_event(canvas_result, placed_parts):
            st.rerun()
        available_parts = [piece for piece in st.session_state.parts if not piece["placed"]]
        placed_parts = [piece for piece in st.session_state.parts if piece["placed"]]
        placed_by_id = {piece["id"]: piece for piece in placed_parts}
    selected_ids = st.session_state.edit_part_ids or []

    if available_parts:
        st.markdown("#### 보관함에서 부품 선택해 놓기")
        st.caption("드래그 대신 아래 목록에서 부품을 골라 버튼으로 배치할 수도 있어요.")
        part_by_id = {piece["id"]: piece for piece in available_parts}
        selected_part_id = st.selectbox(
            "그림판에 놓을 부품",
            list(part_by_id),
            format_func=lambda part_id: (
                f"{SHAPE_LABELS[part_by_id[part_id]['shape']]} · "
                f"반지름 {part_by_id[part_id]['radius']}"
            ),
            key="available_part_id",
        )
        if st.button("선택한 부품을 그림판에 놓기", type="primary"):
            place_piece(part_by_id[selected_part_id])
            st.rerun()
    elif not st.session_state.parts:
        st.caption("먼저 문제를 풀어 부품을 얻어 보세요.")
    else:
        st.caption("남은 부품이 없어요. 배치한 도형을 삭제하면 보관함으로 돌아와요.")

    if placed_parts:
        st.markdown("#### 도형 고르기 · 움직이기 · 꾸미기")
        selected_colors = {placed_by_id[part_id]["color"] for part_id in selected_ids}
        if len(selected_colors) == 1:
            group_color_options = list(COLORS)
            group_color_value = next(iter(selected_colors))
        elif selected_colors:
            group_color_options = ["여러 색", *COLORS]
            group_color_value = "여러 색"
        else:
            group_color_options = list(COLORS)
            group_color_value = list(COLORS)[0]
        st.session_state.edit_group_color = group_color_value
        selected_ids = st.multiselect(
            "편집할 도형",
            list(placed_by_id),
            format_func=lambda part_id: (
                f"{SHAPE_LABELS[placed_by_id[part_id]['shape']]} · "
                f"반지름 {placed_by_id[part_id]['radius']}"
            ),
            key="edit_part_ids",
        )
        st.selectbox(
            "선택한 도형 색상",
            group_color_options,
            key="edit_group_color",
            on_change=update_selected_pieces_color,
            disabled=not selected_ids,
        )
        st.caption(
            "반지름은 문제에서 고른 값으로 고정돼 있어요. 위치·회전·색은 조정할 수 있지만 "
            "도형 크기는 바꿀 수 없어요."
        )
        if selected_ids:
            for selected_id in selected_ids:
                piece = placed_by_id[selected_id]
                for field in ("x", "y", "rotation"):
                    st.session_state[f"edit_{field}_{selected_id}"] = int(piece[field])
                with st.container(border=True):
                    st.markdown(
                        f"**{SHAPE_LABELS[piece['shape']]} · 반지름 {piece['radius']}**"
                    )
                    edit_cols = st.columns(3)
                    with edit_cols[0]:
                        st.slider(
                            "가로 위치",
                            5,
                            95,
                            key=f"edit_x_{selected_id}",
                            on_change=update_piece_value,
                            args=(selected_id, "x"),
                        )
                    with edit_cols[1]:
                        st.slider(
                            "세로 위치 (막대를 오른쪽으로 → 위쪽)",
                            5,
                            95,
                            key=f"edit_y_{selected_id}",
                            on_change=update_piece_value,
                            args=(selected_id, "y"),
                        )
                    with edit_cols[2]:
                        st.slider(
                            "회전",
                            0,
                            345,
                            step=15,
                            key=f"edit_rotation_{selected_id}",
                            on_change=update_piece_value,
                            args=(selected_id, "rotation"),
                        )
                    if st.button(
                        "선택한 도형 삭제하고 보관함에 돌려놓기",
                        key=f"return_piece_{selected_id}",
                    ):
                        piece["placed"] = False
                        st.rerun()
        else:
            st.caption("드롭다운에서 조정할 도형을 선택해 주세요.")
    else:
        st.caption("도형을 놓은 뒤 위치와 회전, 색을 바꿀 수 있어요.")

    placed_shapes = {piece["shape"] for piece in placed_parts}
    ready_to_finish = len(placed_shapes) >= 2
    if ready_to_finish:
        st.success("서로 다른 도형을 두 가지 이상 배치했어요. 생물 완성 조건을 충족했어요!")
    else:
        st.info("완성 조건: 서로 다른 종류의 도형을 두 가지 이상 배치해 보세요.")
    if st.button("완성·공유로 가기", type="primary", disabled=not ready_to_finish):
        st.session_state.page = "finish"
        st.rerun()


def render_finish_page() -> None:
    habitat = HABITATS[st.session_state.habitat]
    st.info(f"**설계 미션:** {habitat['mission']}")
    if not st.session_state.published:
        st.subheader("생물에게 이름과 특별한 특징을 지어 주세요")
        st.caption("특징 설명은 정답을 맞히는 문제가 아니에요. 여러분의 생각을 들려주세요.")
        st.session_state.animal_name = st.text_input("생물 이름", st.session_state.animal_name, key="finish_name")
        st.session_state.animal_feature = st.text_area(
            "이 생물이 서식지에서 살아가는 데 도움이 되는 몸의 특징",
            st.session_state.animal_feature,
            key="finish_feature",
            height=110,
        )
        if st.button("작품 완성하기", type="primary", use_container_width=True):
            if not st.session_state.animal_name.strip() or not st.session_state.animal_feature.strip():
                st.warning("생물 이름과 몸의 특징을 모두 적어 주세요.")
            else:
                st.session_state.published = True
                st.session_state.page = "complete"
                st.rerun()
        return

    st.subheader("친구에게 보여 줄 작품")
    st.markdown("### 이 생물은 어떤 바다에 살까요?")
    # Keep the habitat-specific backdrop and its name hidden until the reveal button is pressed.
    show_drawing([piece for piece in st.session_state.parts if piece["placed"]], habitat=None, height=440)
    if not st.session_state.reveal_habitat:
        if st.button("서식지와 특징 공개", type="primary", use_container_width=True):
            st.session_state.reveal_habitat = True
            st.rerun()
    else:
        st.success(f"이름: **{st.session_state.animal_name}** · 서식지: **{st.session_state.habitat}**")
        st.markdown(f"**몸의 특징:** {st.session_state.animal_feature}")
        st.caption(habitat["mission"])
    st.markdown("---")
    st.markdown(
        "**생각해 보기:** 사용한 도형 하나를 골라, 왜 사용했는지와 둘레 또는 넓이를 어떻게 구했는지 설명해 보세요."
    )
    st.text_area("나의 설명", key="reflection", height=100)


st.markdown(
    """
    <style>
    .stApp {
        color: #174b52;
        background-color: #eafaf5;
        background-image:
            radial-gradient(circle at 8% 17%, #ffffffb8 0 5px, transparent 6px),
            radial-gradient(circle at 15% 23%, #ffffff90 0 3px, transparent 4px),
            radial-gradient(circle at 88% 20%, #ffffffa8 0 6px, transparent 7px),
            radial-gradient(circle at 94% 28%, #ffffff85 0 3px, transparent 4px),
            radial-gradient(circle at 84% 78%, #ffffff90 0 4px, transparent 5px),
            radial-gradient(ellipse at 0% 100%, #c1eee0 0, transparent 38%),
            radial-gradient(ellipse at 100% 0%, #d2f3f5 0, transparent 36%),
            linear-gradient(160deg, #f1fffb 0%, #e5f8f3 52%, #e6f4fb 100%);
        background-attachment: fixed;
    }
    .block-container { max-width: 1120px; padding-top: 2.5rem; padding-bottom: 3rem; }
    [data-testid="stAppViewContainer"] { background: transparent; }
    h1, h2, h3, h4, p, label, [data-testid="stCaptionContainer"] {
        color: #174b52;
    }
    [data-testid="stCaptionContainer"] { color: #52777a; }
    .ocean-details {
        display:flex; justify-content:space-around; align-items:center; flex-wrap:wrap;
        gap:8px; margin:4px 0 18px; padding:10px 16px;
        color:#28646a; background:#ffffffb8; border:1px solid #ccece3;
        border-radius:18px; box-shadow:0 4px 14px #4c9b8a12;
        font-size:.95rem; font-weight:700;
    }
    .hero {
        padding: 1.8rem 2rem; border-radius: 28px;
        background:
            radial-gradient(circle at 91% 30%, #ffffffb8 0 5px, transparent 6px),
            radial-gradient(circle at 86% 65%, #ffffff85 0 10px, transparent 11px),
            linear-gradient(120deg, #d7f7eb, #d9f3f4 65%, #e2efff);
        border: 2px solid #b9e8dc; margin-bottom: 1rem;
        box-shadow: 0 8px 24px #488e7c1c;
    }
    .hero h1 { color: #14515a; font-size: 2.2rem; margin: .2rem 0 .45rem; }
    .hero p { color: #386c70; font-size: 1.1rem; margin: 0; }
    .eyebrow {
        display: inline-block; color: #176253; background: #c2f3df;
        border-radius: 999px; padding: 5px 12px; font-weight: 800;
        letter-spacing: .04em;
    }
    [data-testid="stButton"] button {
        min-height: 3rem; border-radius: 14px; font-size: 1rem; font-weight: 700;
        border: 1px solid #8ccfc0;
    }
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: linear-gradient(145deg, #ffffff, #effbf7);
        border-radius: 22px; border-color: #c3e9de;
        box-shadow: 0 6px 18px #3a7d6a16;
    }
    [data-testid="stVerticalBlockBorderWrapper"] h1,
    [data-testid="stVerticalBlockBorderWrapper"] h2,
    [data-testid="stVerticalBlockBorderWrapper"] h3,
    [data-testid="stVerticalBlockBorderWrapper"] h4,
    [data-testid="stVerticalBlockBorderWrapper"] p,
    [data-testid="stVerticalBlockBorderWrapper"] label,
    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stCaptionContainer"] {
        color: #124a50;
    }
    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stCaptionContainer"] {
        color: #52777a;
    }
    [data-testid="stAlert"] p { color: #234f58; }
    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stNumberInput"] input {
        background-color: #f5fffc;
        color: #123e4a;
        border-radius: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

initialize_state()
render_progress()

if st.session_state.habitat is None:
    render_habitat_selection()
elif st.session_state.page == "problem":
    render_problem_page()
elif st.session_state.page == "board":
    render_board_page()
elif st.session_state.page in {"finish", "complete"}:
    render_finish_page()
