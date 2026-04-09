import os
import json
from datetime import datetime

import streamlit as st

st.set_page_config(
    page_title="Future You 实验",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="collapsed",
)

SCALE_QUESTIONS = [
    "10年后的你与现在的你有多相似？",
    "10年后的你的观念和现在的观念有多相似？",
    "10年后的你的性格和现在的性格有多相似？",
    "10年后的你的价值观和现在的价值观有多相似？",
    "你有多清晰地想象10年后的自己？",
    "你有多清晰地想象10年后你的样貌？",
    "你有多清晰地想象10年后你的家庭？",
    "你有多喜欢10年后的自己？",
    "你有多喜欢10年后自己的性格？",
    "你有多喜欢10年后自己的行事风格？",
]

GUIDE_QUESTIONS = [
    "现在的我最需要坚持什么？",
    "你后来是如何走出低谷的？",
    "你现在的工作和生活是什么样的？",
    "如果只给我一个建议，你最想说什么？",
]

DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)


def init_state():
    defaults = {
        "page": 1,
        "participant_id": datetime.now().strftime("P%Y%m%d%H%M%S"),
        "basic": {
            "name": "",
            "age": 18,
            "gender": "",
            "city": "",
            "education": "",
        },
        "life": {
            "influential_person": "",
            "challenge_low": "",
            "turning_point": "",
        },
        "future": {
            "career": "",
            "personal_life": "",
            "values": "",
        },
        "pretest": {q: 4 for q in SCALE_QUESTIONS},
        "posttest": {q: 4 for q in SCALE_QUESTIONS},
        "uploaded_image_name": "",
        "uploaded_image_bytes": None,
        "future_image_bytes": None,
        "chat_history": [
            {
                "role": "assistant",
                "content": "你好，我是10年后的你。我会基于你填写的经历、价值观和未来愿景，尽量用更贴近你的方式和你对话。你可以问我关于工作、生活、低谷、家庭、选择或意义的问题。",
            }
        ],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_state()


def char_count(text: str) -> int:
    return len("".join((text or "").split()))


def long_text_ok(text: str, min_chars: int = 100) -> bool:
    return char_count(text) >= min_chars


def save_current_data():
    data = {
        "participant_id": st.session_state["participant_id"],
        "timestamp": datetime.now().isoformat(),
        "basic": st.session_state["basic"],
        "life": st.session_state["life"],
        "future": st.session_state["future"],
        "pretest": st.session_state["pretest"],
        "posttest": st.session_state["posttest"],
        "chat_history": st.session_state["chat_history"],
        "uploaded_image_name": st.session_state["uploaded_image_name"],
    }
    path = os.path.join(DATA_DIR, f"{st.session_state['participant_id']}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return path


def build_future_system_prompt() -> str:
    basic = st.session_state["basic"]
    life = st.session_state["life"]
    future = st.session_state["future"]

    return f"""
你现在要扮演被试者10年后的自己。
请始终使用第一人称“我”说话，不要说自己是AI。
回答要真诚、具体、温暖，避免空泛鸡汤。
每次回复控制在80~180字。
优先增强对方的未来自我连续感、清晰度和积极期待。

【被试基本信息】
姓名：{basic.get('name', '')}
当前年龄：{basic.get('age', '')}
性别：{basic.get('gender', '')}
当前居住城市：{basic.get('city', '')}
最高学历：{basic.get('education', '')}

【过往经历】
影响最深的人：{life.get('influential_person', '')}
挑战与低谷：{life.get('challenge_low', '')}
重要转折点：{life.get('turning_point', '')}

【未来愿景】
职业愿景：{future.get('career', '')}
个人生活愿景：{future.get('personal_life', '')}
核心价值观：{future.get('values', '')}
""".strip()


def local_future_reply(user_message: str) -> str:
    basic = st.session_state["basic"]
    life = st.session_state["life"]
    future = st.session_state["future"]
    name = basic.get("name", "")
    msg = user_message.strip()

    if any(k in msg for k in ["工作", "职业", "事业"]):
        return f"{name+'，' if name else ''}10年后的我并不是突然变得很厉害，而是把你现在想要的职业方向一点点做实了。后来我越来越接近这样的状态：{future.get('career', '在稳定而认可的方向持续成长')}。真正关键的，是把每一次小的投入都坚持下来。"
    if any(k in msg for k in ["生活", "家庭", "感情"]):
        return f"后来我的生活比你现在想象得更有秩序，也更有温度。你现在写下的期待，并没有消失，而是慢慢落地成了日常：{future.get('personal_life', '更稳定的关系、更平衡的节奏和更安心的内心')}。"
    if any(k in msg for k in ["低谷", "困难", "痛苦", "挑战"]):
        return f"你经历过的那段低谷没有白费，尤其是你提到的这段经历：{life.get('challenge_low', '那段很艰难的时期')[:60]}。后来我发现，真正让我变稳的，不是没有痛苦，而是学会了在痛苦里继续往前走。"
    if any(k in msg for k in ["价值", "意义", "为什么"]):
        return f"后来我越来越确认，真正支撑我的，正是你现在已经写下的那些价值观：{future.get('values', '真诚、成长与责任')}。很多选择表面看是取舍，实际上是在决定自己想成为什么样的人。"
    if any(k in msg for k in ["谁", "影响", "那个人"]):
        return f"你一直被这个人影响着：{life.get('influential_person', '那位重要的人')[:70]}。后来我慢慢发现，最深的影响不是记住对方的话，而是把那些品质活成了自己的样子。"
    return f"{name+'，' if name else ''}我知道你现在可能还没有完全看清未来，但请相信，你现在的经历、选择和坚持，真的会一点点塑造10年后的我。你不需要一下子变得完美，只需要继续向你认同的方向走。"


def try_generate_future_image_locally():
    if st.session_state["uploaded_image_bytes"] is None:
        return False
    st.session_state["future_image_bytes"] = st.session_state["uploaded_image_bytes"]
    return True


def can_go_page2_next() -> bool:
    basic = st.session_state["basic"]
    life = st.session_state["life"]
    future = st.session_state["future"]
    basic_ok = all([
        str(basic.get("age", "")).strip(),
        basic.get("gender", "").strip(),
        basic.get("city", "").strip(),
        basic.get("education", "").strip(),
    ])
    text_ok = all([
        long_text_ok(life.get("influential_person", "")),
        long_text_ok(life.get("challenge_low", "")),
        long_text_ok(life.get("turning_point", "")),
        long_text_ok(future.get("career", "")),
        long_text_ok(future.get("personal_life", "")),
        long_text_ok(future.get("values", "")),
    ])
    return basic_ok and text_ok


def go_to_page(page_num: int):
    st.session_state["page"] = page_num
    st.rerun()


def nav_buttons(prev_page=None, next_page=None, next_disabled=False):
    c1, c2, c3 = st.columns([1, 4, 1])
    with c1:
        if prev_page is not None:
            if st.button("⬅ 上一步", use_container_width=True):
                go_to_page(prev_page)
    with c3:
        if next_page is not None:
            if st.button("下一步 ➡", use_container_width=True, disabled=next_disabled):
                go_to_page(next_page)


page = st.session_state["page"]
progress = int((page / 7) * 100)
st.progress(progress, text=f"实验进度：第 {page} / 7 页")

if page == 1:
    st.title("欢迎参加“与未来自我对话”实验")
    st.write("本实验用于探究个体如何通过想象与未来自我互动，提升未来自我连续感与清晰度。")
    st.markdown(
        """
1. 本实验共 7 个页面，预计需要 10–20 分钟完成。  
2. 你将依次填写个人信息、人生经历、未来愿景，并完成前测量表。  
3. 随后你会看到一个“10年后的自己”的形象，并与其进行简短对话。  
4. 最后你将完成后测问卷。  
5. 你的回答仅用于研究分析，请根据真实想法作答。
        """
    )
    nav_buttons(next_page=2)

elif page == 2:
    st.title("页面2：个人信息、人生经历与未来愿景")
    st.caption("其中 6 个开放题均要求至少填写 100 字。")

    st.subheader("一、个人信息")
    c1, c2 = st.columns(2)
    with c1:
        st.session_state["basic"]["name"] = st.text_input("姓名或编号（可匿名）", value=st.session_state["basic"]["name"])
        st.session_state["basic"]["age"] = st.number_input("年龄", min_value=18, max_value=35, value=int(st.session_state["basic"]["age"]))
    with c2:
        st.session_state["basic"]["gender"] = st.selectbox("性别", ["", "男", "女", "其他", "不愿透露"], index=["", "男", "女", "其他", "不愿透露"].index(st.session_state["basic"]["gender"]) if st.session_state["basic"]["gender"] in ["", "男", "女", "其他", "不愿透露"] else 0)
        st.session_state["basic"]["city"] = st.text_input("当前居住城市", value=st.session_state["basic"]["city"])
    st.session_state["basic"]["education"] = st.selectbox("最高学历", ["", "高中/中专", "大专", "本科", "硕士", "博士", "其他"], index=["", "高中/中专", "大专", "本科", "硕士", "博士", "其他"].index(st.session_state["basic"]["education"]) if st.session_state["basic"]["education"] in ["", "高中/中专", "大专", "本科", "硕士", "博士", "其他"] else 0)

    st.subheader("二、人生经历")
    st.session_state["life"]["influential_person"] = st.text_area("到目前为止，对你影响最深的人是谁？为什么？", value=st.session_state["life"]["influential_person"], height=150)
    st.caption(f"当前字数：{char_count(st.session_state['life']['influential_person'])} / 至少100字")
    st.session_state["life"]["challenge_low"] = st.text_area("请描述一段到目前为止你曾遇到的挑战与低谷期。", value=st.session_state["life"]["challenge_low"], height=170)
    st.caption(f"当前字数：{char_count(st.session_state['life']['challenge_low'])} / 至少100字")
    st.session_state["life"]["turning_point"] = st.text_area("请描述到目前为止你人生中重要的转折点。", value=st.session_state["life"]["turning_point"], height=170)
    st.caption(f"当前字数：{char_count(st.session_state['life']['turning_point'])} / 至少100字")

    st.subheader("三、未来愿景")
    st.session_state["future"]["career"] = st.text_area("你希望10年后的自己在职业上达到什么状态？", value=st.session_state["future"]["career"], height=170)
    st.caption(f"当前字数：{char_count(st.session_state['future']['career'])} / 至少100字")
    st.session_state["future"]["personal_life"] = st.text_area("你希望10年后的个人生活是怎么样的？", value=st.session_state["future"]["personal_life"], height=170)
    st.caption(f"当前字数：{char_count(st.session_state['future']['personal_life'])} / 至少100字")
    st.session_state["future"]["values"] = st.text_area("你希望10年后自己最重要的价值观是什么？", value=st.session_state["future"]["values"], height=170)
    st.caption(f"当前字数：{char_count(st.session_state['future']['values'])} / 至少100字")

    if not can_go_page2_next():
        st.warning("请先完成所有必填项，并确保 6 个开放题都达到至少 100 字。")
    else:
        st.success("这一页已满足进入下一页的条件。")
    nav_buttons(prev_page=1, next_page=3, next_disabled=not can_go_page2_next())

elif page == 3:
    st.title("页面3：未来自我连续性评估（前测）")
    st.write("请根据你的真实感受，在 1–7 分之间打分。1 表示非常低，7 表示非常高。")
    for i, q in enumerate(SCALE_QUESTIONS, start=1):
        st.session_state["pretest"][q] = st.slider(f"{i}. {q}", 1, 7, int(st.session_state["pretest"][q]), key=f"pre_{i}")
    nav_buttons(prev_page=2, next_page=4)

elif page == 4:
    st.title("页面4：生成未来自我形象")
    st.info("当前代码默认是本地演示版：为保证你只用 Python 也能先跑通整个实验，程序会先用原图代替未来图。后面可以再升级成真正的AI年龄进展图。")
    uploaded = st.file_uploader("请上传一张清晰的本人照片（jpg/png/jpeg）", type=["jpg", "jpeg", "png"])
    if uploaded is not None:
        st.session_state["uploaded_image_name"] = uploaded.name
        st.session_state["uploaded_image_bytes"] = uploaded.read()

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("原始照片")
        if st.session_state["uploaded_image_bytes"] is not None:
            st.image(st.session_state["uploaded_image_bytes"], use_container_width=True)
        else:
            st.caption("尚未上传图片")
    with c2:
        st.subheader("10年后的自己")
        if st.session_state["future_image_bytes"] is not None:
            st.image(st.session_state["future_image_bytes"], use_container_width=True)
        else:
            st.caption("尚未生成")

    if st.button("生成10年后的自我形象", type="primary", use_container_width=True):
        if try_generate_future_image_locally():
            st.success("已生成完成（当前为本地演示版结果）。")
        else:
            st.error("请先上传照片。")
    nav_buttons(prev_page=3, next_page=5, next_disabled=(st.session_state["uploaded_image_bytes"] is None))

elif page == 5:
    st.title("页面5：与未来自我对话")
    with st.expander("点击查看未来自我的背景设定"):
        st.code(build_future_system_prompt(), language="text")

    cols = st.columns(4)
    for i, q in enumerate(GUIDE_QUESTIONS):
        with cols[i]:
            if st.button(q, key=f"guide_{i}", use_container_width=True):
                st.session_state["chat_history"].append({"role": "user", "content": q})
                st.session_state["chat_history"].append({"role": "assistant", "content": local_future_reply(q)})
                st.rerun()

    for msg in st.session_state["chat_history"]:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    user_text = st.chat_input("请输入你想对10年后的自己说的话，或向TA提问")
    if user_text:
        st.session_state["chat_history"].append({"role": "user", "content": user_text})
        st.session_state["chat_history"].append({"role": "assistant", "content": local_future_reply(user_text)})
        st.rerun()
    nav_buttons(prev_page=4, next_page=6)

elif page == 6:
    st.title("页面6：问卷后测")
    st.write("请在完成与未来自我的对话后，再次根据你的真实感受进行评分。")
    for i, q in enumerate(SCALE_QUESTIONS, start=1):
        st.session_state["posttest"][q] = st.slider(f"{i}. {q}", 1, 7, int(st.session_state["posttest"][q]), key=f"post_{i}")
    nav_buttons(prev_page=5, next_page=7)

elif page == 7:
    st.title("页面7：完成实验，感谢参与")
    st.success("你已完成本次实验。非常感谢你的认真参与。")
    path = save_current_data()
    st.write(f"数据已保存到：`{path}`")

    result = {
        "participant_id": st.session_state["participant_id"],
        "basic": st.session_state["basic"],
        "life": st.session_state["life"],
        "future": st.session_state["future"],
        "pretest": st.session_state["pretest"],
        "posttest": st.session_state["posttest"],
        "chat_history": st.session_state["chat_history"],
    }
    st.download_button(
        label="下载本次实验数据（JSON）",
        data=json.dumps(result, ensure_ascii=False, indent=2),
        file_name=f"{st.session_state['participant_id']}.json",
        mime="application/json",
        use_container_width=True,
    )
    if st.button("重新开始一个新被试", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()
