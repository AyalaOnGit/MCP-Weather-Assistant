import streamlit as st
import asyncio
from host import ChatHost  # ייבוא המחלקה מהקובץ הקיים שלך

# הגדרות עיצוב הדף
st.set_page_config(page_title="Gemini MCP Weather", page_icon="🌤️")

st.title("🌤️ תחזית מזג אוויר - Gemini MCP")
st.markdown("ממשק חכם המחובר לשרתי מזג אוויר בישראל ובארה\"ב")

# אתחול ה-Host בתוך ה-Session של Streamlit
if "host" not in st.session_state:
    st.session_state.host = ChatHost()
    st.session_state.messages = []

# הצגת היסטוריית השיחה
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# תיבת הקלט מהמשתמש
if query := st.chat_input("מה תרצי לדעת על מזג האוויר?"):
    # הוספת שאלת המשתמש למסך
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    # הרצת השאילתה מול ה-Host
    with st.chat_message("assistant"):
        with st.spinner("בודק נתונים..."):
            if "loop" not in st.session_state:
                st.session_state.loop = asyncio.new_event_loop()
                asyncio.set_event_loop(st.session_state.loop)
            response = st.session_state.loop.run_until_complete(st.session_state.host.process_query(query))
            
            st.markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})