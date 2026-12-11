"""OpenCreator: a local-first creator workspace."""
from io import BytesIO

import pandas as pd
import streamlit as st

from opencreator.analytics import campaign_summary
from opencreator.db import execute, init_db, rows

st.set_page_config(page_title="OpenCreator", page_icon="✍️", layout="wide")
init_db()


def csv_download(label, data, filename, key):
    """Render a CSV download button when there is data to export."""
    if data:
        frame = pd.DataFrame(data)
        st.download_button(
            label=label,
            data=frame.to_csv(index=False).encode("utf-8"),
            file_name=filename,
            mime="text/csv",
            key=key,
        )


st.title("OpenCreator")
st.caption("A private workspace for planning creator campaigns and tracking results.")

campaigns = rows("SELECT * FROM campaigns ORDER BY id DESC")
section = st.sidebar.radio(
    "Workspace", ["Overview", "Campaigns", "Content tracker", "Referrals", "Data export"]
)

if section == "Overview":
    posts = rows("SELECT * FROM posts")
    totals = campaign_summary(posts)
    referral_totals = rows(
        "SELECT COALESCE(SUM(referral_count), 0) AS referrals, "
        "COALESCE(SUM(conversions), 0) AS conversions FROM referrals"
    )[0]
    a, b, c, d, e = st.columns(5)
    a.metric("Campaigns", len(campaigns))
    b.metric("Posts", len(posts))
    c.metric("Impressions", f"{totals['impressions']:,}")
    d.metric("Engagement rate", f"{totals['engagement_rate']}%")
    e.metric("Conversions", f"{referral_totals['conversions']:,}")

    st.subheader("Performance over time")
    dated_posts = [post for post in posts if post.get("publish_date") and post["impressions"] > 0]
    if dated_posts:
        chart_data = pd.DataFrame(dated_posts)
        chart_data["publish_date"] = pd.to_datetime(chart_data["publish_date"], errors="coerce")
        chart_data = chart_data.dropna(subset=["publish_date"])
        if not chart_data.empty:
            daily = chart_data.groupby("publish_date", as_index=True)["impressions"].sum().sort_index()
            st.line_chart(daily)
        else:
            st.info("Add valid publish dates and post impressions to see a chart.")
    else:
        st.info("Add post dates and performance numbers to see your first chart.")

    st.subheader("Recent campaigns")
    if campaigns:
        st.dataframe(pd.DataFrame(campaigns), use_container_width=True, hide_index=True)
    else:
        st.info("Create a campaign to get started.")

elif section == "Campaigns":
    st.subheader("Campaigns")
    with st.form("campaign_form", clear_on_submit=True):
        name = st.text_input("Campaign name")
        platform = st.text_input("Platform")
        status = st.selectbox("Status", ["Planning", "Active", "Completed", "Paused"])
        start_date = st.date_input("Start date")
        notes = st.text_area("Notes")
        submitted = st.form_submit_button("Save campaign")
    if submitted:
        if not name.strip():
            st.error("Campaign name is required.")
        else:
            execute(
                "INSERT INTO campaigns (name, platform, status, start_date, notes) VALUES (?, ?, ?, ?, ?)",
                (name.strip(), platform.strip(), status, start_date.isoformat(), notes.strip()),
            )
            st.success("Campaign saved.")
            st.rerun()

    if campaigns:
        st.dataframe(pd.DataFrame(campaigns), use_container_width=True, hide_index=True)
        csv_download("Export campaigns", campaigns, "opencreator-campaigns.csv", "campaign_csv")

elif section == "Content tracker":
    st.subheader("Content tracker")
    if not campaigns:
        st.info("Create a campaign before adding content.")
    else:
        campaign_options = {f"{item['name']} (#{item['id']})": item["id"] for item in campaigns}
        with st.form("post_form", clear_on_submit=True):
            campaign_label = st.selectbox("Campaign", list(campaign_options))
            title = st.text_input("Post or content title")
            publish_date = st.date_input("Publish date")
            status = st.selectbox("Status", ["Idea", "Draft", "Scheduled", "Published"])
            submitted = st.form_submit_button("Add content")
        if submitted:
            if not title.strip():
                st.error("Content title is required.")
            else:
                execute(
                    "INSERT INTO posts (campaign_id, title, publish_date, status) VALUES (?, ?, ?, ?)",
                    (campaign_options[campaign_label], title.strip(), publish_date.isoformat(), status),
                )
                st.success("Content added.")
                st.rerun()

        post_rows = rows(
            "SELECT posts.*, campaigns.name AS campaign FROM posts "
            "JOIN campaigns ON campaigns.id = posts.campaign_id ORDER BY posts.id DESC"
        )
        if post_rows:
            st.markdown("#### Filter content")
            f1, f2 = st.columns(2)
            campaign_filter = f1.selectbox("Campaign filter", ["All"] + list(campaign_options))
            status_filter = f2.selectbox("Status filter", ["All", "Idea", "Draft", "Scheduled", "Published"])
            visible = post_rows
            if campaign_filter != "All":
                visible = [p for p in visible if p["campaign_id"] == campaign_options[campaign_filter]]
            if status_filter != "All":
                visible = [p for p in visible if p["status"] == status_filter]
            st.dataframe(pd.DataFrame(visible), use_container_width=True, hide_index=True)
            csv_download("Export visible content", visible, "opencreator-content.csv", "content_csv")

            st.markdown("#### Update post performance")
            selected = st.selectbox(
                "Select a post to update", post_rows,
                format_func=lambda item: f"{item['title']} — {item['campaign']}",
            )
            with st.form("metrics_form"):
                fields = ["impressions", "likes", "comments", "shares", "clicks"]
                cols = st.columns(len(fields))
                values = {
                    field: col.number_input(field.title(), min_value=0, value=int(selected[field]), step=1)
                    for field, col in zip(fields, cols)
                }
                save = st.form_submit_button("Save metrics")
            if save:
                execute(
                    "UPDATE posts SET impressions=?, likes=?, comments=?, shares=?, clicks=? WHERE id=?",
                    tuple(values[field] for field in fields) + (selected["id"],),
                )
                st.success("Performance updated.")
                st.rerun()

elif section == "Referrals":
    st.subheader("Referral tracker")
    campaign_options = {"No campaign": None}
    campaign_options.update({f"{item['name']} (#{item['id']})": item["id"] for item in campaigns})
    with st.form("referral_form", clear_on_submit=True):
        campaign_label = st.selectbox("Related campaign", list(campaign_options))
        source = st.text_input("Referral source or partner")
        referral_count = st.number_input("Referrals", min_value=0, step=1)
        conversions = st.number_input("Conversions", min_value=0, step=1)
        notes = st.text_input("Notes")
        submitted = st.form_submit_button("Save referral record")
    if submitted:
        if not source.strip():
            st.error("Referral source is required.")
        elif conversions > referral_count:
            st.error("Conversions cannot exceed the number of referrals.")
        else:
            execute(
                "INSERT INTO referrals (campaign_id, source, referral_count, conversions, notes) VALUES (?, ?, ?, ?, ?)",
                (campaign_options[campaign_label], source.strip(), referral_count, conversions, notes.strip()),
            )
            st.success("Referral record saved.")
            st.rerun()
    referral_rows = rows(
        "SELECT referrals.*, campaigns.name AS campaign FROM referrals "
        "LEFT JOIN campaigns ON campaigns.id = referrals.campaign_id ORDER BY referrals.id DESC"
    )
    if referral_rows:
        st.dataframe(pd.DataFrame(referral_rows), use_container_width=True, hide_index=True)
        csv_download("Export referrals", referral_rows, "opencreator-referrals.csv", "referral_csv")

else:
    st.subheader("Export your workspace")
    st.write("Download copies of your records as CSV files. Exports are generated in your browser session.")
    post_rows = rows(
        "SELECT posts.*, campaigns.name AS campaign FROM posts "
        "JOIN campaigns ON campaigns.id = posts.campaign_id ORDER BY posts.id"
    )
    referral_rows = rows(
        "SELECT referrals.*, campaigns.name AS campaign FROM referrals "
        "LEFT JOIN campaigns ON campaigns.id = referrals.campaign_id ORDER BY referrals.id"
    )
    csv_download("Download campaigns CSV", campaigns, "opencreator-campaigns.csv", "all_campaigns_csv")
    csv_download("Download content CSV", post_rows, "opencreator-content.csv", "all_content_csv")
    csv_download("Download referrals CSV", referral_rows, "opencreator-referrals.csv", "all_referrals_csv")
    st.caption("Your SQLite database remains on the machine running the app. Keep your own backups.")

st.sidebar.divider()
st.sidebar.caption("Local-first storage · SQLite · Open source")
