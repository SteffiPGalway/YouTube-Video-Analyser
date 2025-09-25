import streamlit as st
from auth import register_user, login_user, get_user_by_email
# from stripe_integration import create_checkout_session, verify_subscription
from analyser import process_videos  # ✅ using analyser.py (your file)
from reports import generate_pdf_report

st.title("YouTube Competitor Analyzer 📊")

# -----------------------
# User Authentication
# -----------------------
auth_choice = st.radio("Login / Register", ["Login", "Register"])
email = st.text_input("Email")
password = st.text_input("Password", type="password")

user = None
user_logged_in = False

if auth_choice == "Register" and st.button("Register"):
    if register_user(email, password):
        st.success("Registered! Please login.")
    else:
        st.error("Email already exists.")

if auth_choice == "Login" and st.button("Login"):
    if login_user(email, password):
        st.success("Logged in!")
        user = get_user_by_email(email)
        st.session_state["user"] = user
        user_logged_in = True
    else:
        st.error("Invalid credentials.")

# Restore user session
if "user" in st.session_state:
    user = st.session_state["user"]
    user_logged_in = True

# -----------------------
# Paywall + Admin + Free Tier
# -----------------------
if user_logged_in and user:
    st.write(f"Logged in as: {user['email']}")

    if user.get("is_admin"):
        st.success("Admin access — full features unlocked!")
        subscription_type = "admin"
    else:
        subscription_type = user.get("subscription_type", "free")

        if subscription_type == "paid":
            st.success("✅ Paid subscription active — full features unlocked.")
        elif subscription_type == "free":
            st.info("⚠️ You are on the FREE tier (limited analysis). Upgrade for full reports!")
            # Stripe placeholder here
            # price_id = "price_XXXXXXXXXXXX"
            # success_url = "https://yourdomain.com/success"
            # cancel_url = "https://yourdomain.com/cancel"
            # if st.button("Upgrade to Paid"):
            #     session_url = create_checkout_session(price_id, success_url, cancel_url)
            #     st.markdown(f"[Click here to pay]({session_url})")

    # -----------------------
    # Video Analysis
    # -----------------------
    urls_input = st.text_area("Enter YouTube video URLs (comma-separated)")
    if st.button("Analyze Videos"):
        if urls_input.strip():
            urls = [u.strip() for u in urls_input.split(",")]

            # --- Free Tier Restrictions ---
            if subscription_type == "free":
                urls = urls[:2]  # limit to 2 videos
                st.warning("Free tier: Limited to 2 videos and top 5 keywords.")
                video_data_list = process_videos(urls, top_keywords=5)

                # Show basic results inline
                for v in video_data_list:
                    st.write("###", v['metadata']['title'])
                    st.write("Uploader:", v['metadata']['uploader'])
                    st.write("Views:", v['metadata']['views'])
                    st.write("Top Keywords:", v['keywords'])

                st.info("Upgrade to Paid to unlock full PDF reports and unlimited analysis.")

            # --- Paid + Admin: Full Features ---
            else:
                video_data_list = process_videos(urls, top_keywords=15)
                pdf_path = generate_pdf_report(video_data_list)
                with open(pdf_path, "rb") as f:
                    st.download_button(
                        "Download Full PDF Report",
                        f,
                        file_name="YouTube_Insight_Report.pdf"
                    )
        else:
            st.warning("Enter at least one video URL.")
else:
    st.info("Please login or register to continue.")
