

from xmlrpc import server

import customtkinter as ctk
from tkinter import messagebox
from tkinter import filedialog
from modules.news_scraper import fetch_news
from auth import (
    show_login,
    save_user_topic,
    get_user_topics,
    save_bookmark,
    get_user_bookmarks,
    remove_bookmark
)
from PIL import Image

import smtplib
from email.message import EmailMessage
from html import escape


# APPLICATION SETTINGS
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("News Insight")
app.geometry("1150x720")
app.minsize(950, 600)
app.configure(fg_color="#080D18")

# COLOURS
BLACK = "#080D18"
SIDEBAR = "#10151F"
BLUE = "#2467A5"
HOVER = "#3489CE"
WHITE = "#FFFFFF"
GREY = "#C5D0DD"

# LIVE NEWS
news_data = fetch_news(max_results=20)

bookmarks = []
recent_searches = []
my_topics = ["Business", "Artificial Intelligence", "Technology"]
# MAIN LAYOUT

sidebar = ctk.CTkFrame(
    app,
    width=260,
    fg_color=SIDEBAR,
    corner_radius=0
)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

main_area = ctk.CTkFrame(
    app,
    fg_color=BLACK,
    corner_radius=0
)
main_area.pack(side="right", fill="both", expand=True)

# CLEAR MAIN PAGE

def clear_page():
    for widget in main_area.winfo_children():
        widget.destroy()

# PAGE HEADING

def heading(title, subtitle=""):
    ctk.CTkLabel(
        main_area,
        text=title,
        font=("Arial", 27, "bold"),
        text_color=WHITE
    ).pack(anchor="w", padx=28, pady=(22, 5))

    if subtitle:
        ctk.CTkLabel(
            main_area,
            text=subtitle,
            font=("Arial", 13),
            text_color=GREY
        ).pack(anchor="w", padx=28, pady=(0, 12))

# NEWS CARDS

def create_news_card(parent, article):

    card = ctk.CTkFrame(
        parent,
        fg_color=BLUE,
        corner_radius=5,
        height=95
    )
    card.pack(fill="x", padx=10, pady=5)
    card.pack_propagate(False)

    saved = article in bookmarks

    bookmark_button = ctk.CTkButton(
        card,
        text="★" if saved else "☆",
        width=40,
        height=35,
        font=("Arial", 22),
        fg_color=BLUE,
        hover_color=HOVER,
        command=lambda a=article: toggle_bookmark(a)
    )

    bookmark_button.place(
        relx=1.0,
        x=-12,
        y=8,
        anchor="ne"
    )

    ctk.CTkLabel(
        card,
        text=article["title"],
        font=("Arial", 14, "bold"),
        text_color=WHITE,
        wraplength=650,
        justify="center"
    ).pack(fill="x", padx=(40, 65), pady=(15, 3))

    ctk.CTkLabel(
        card,
        text=article["source"] + "  |  " + article["time"],
        font=("Arial", 10),
        text_color=GREY
    ).pack(pady=(0, 5))

# BOOKMARK FUNCTION

def toggle_bookmark(article):

    global bookmarks

    existing_article = next(
        (item for item in bookmarks
         if item.get("link") == article.get("link")),
        None
    )

    if existing_article:
        remove_bookmark(current_user_id, existing_article)
        bookmarks.remove(existing_article)

    else:
        save_bookmark(current_user_id, article)
        bookmarks.append(article)

    show_dashboard()

def show_bookmarks():

    clear_page()

    heading(
        "My Bookmarks",
        "Your saved news articles."
    )

    saved_frame = ctk.CTkScrollableFrame(
        main_area,
        fg_color=BLACK
    )

    saved_frame.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=10
    )

    if bookmarks:
        for article in bookmarks:
            create_news_card(saved_frame, article)
    else:
        ctk.CTkLabel(
            saved_frame,
            text="No bookmarked articles yet.",
            text_color=GREY
        ).pack(pady=30)

# DASHBOARD

def show_dashboard():

    clear_page()

    heading(
        "Dashboard",
        "Welcome to News Insight"
    )

    news_frame = ctk.CTkScrollableFrame(
        main_area,
        fg_color=BLACK,
        scrollbar_button_color=BLUE
    )
    news_frame.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=10
    )

    for article in news_data:
        create_news_card(news_frame, article)


# SEARCH NEWS

def show_search():

    clear_page()

    heading(
        "Search News",
        "Search for news on any topic."
    )

    search_entry = ctk.CTkEntry(
        main_area,
        placeholder_text="Enter any keyword or topic...",
        width=400,
        height=40
    )
    search_entry.pack(anchor="w", padx=28, pady=10)

    results = ctk.CTkScrollableFrame(
        main_area,
        fg_color=BLACK
    )
    results.pack(fill="both", expand=True, padx=15, pady=10)

    def search():

        keyword = search_entry.get().strip()

        if not keyword:
            messagebox.showwarning(
                "Search",
                "Please enter a keyword."
            )
            return

        recent_searches.append(keyword)

        for widget in results.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            results,
            text="Searching for news...",
            text_color=WHITE
        ).pack(pady=15)

        results.update_idletasks()

        matching = fetch_news(
            topic=keyword,
            max_results=20
        )

        for widget in results.winfo_children():
            widget.destroy()

        if matching:
            for article in matching:
                create_news_card(results, article)
        else:
            ctk.CTkLabel(
                results,
                text="No news found. Please try another keyword.",
                text_color=GREY
            ).pack(pady=20)

    ctk.CTkButton(
        main_area,
        text="Search",
        width=120,
        command=search
    ).pack(anchor="w", padx=28, pady=5)

    search_entry.bind(
        "<Return>",
        lambda event: search()
    )

# NEWS BY CATEGORY
def show_categories():

    clear_page()

    heading(
        "News by Category",
        "Choose your preferred news category."
    )

    categories = [
        "World", "Sports", "Entertainment",
        "Education", "Science", "Technology",
        "Lifestyle", "Politics", "Food", "Business"
    ]

    category_frame = ctk.CTkFrame(
        main_area,
        fg_color=BLACK
    )
    category_frame.pack(fill="x", padx=20)

    results = ctk.CTkScrollableFrame(
        main_area,
        fg_color=BLACK
    )
    results.pack(fill="both", expand=True, padx=15, pady=10)

    def select_category(category):

        for widget in results.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            results,
            text=f"Loading {category} news...",
            text_color=WHITE
        ).pack(pady=15)

        results.update_idletasks()

        search_topics = {
            "World": "world latest news",
            "Sports": "sports cricket football latest news",
            "Entertainment": "entertainment movies latest news",
            "Education": "education universities students latest news",
            "Science": "science discoveries research latest news",
            "Technology": "technology artificial intelligence latest news",
            "Lifestyle": "lifestyle health fashion latest news",
            "Politics": "India world politics latest news",
            "Food": "food recipes food industry latest news",
            "Business": "business companies economy latest news"
        }

        topic = search_topics.get(category, category)

        matching = fetch_news(topic=topic, max_results=20)

        for widget in results.winfo_children():
            widget.destroy()

        if matching:
            for article in matching:
                create_news_card(results, article)
        else:
            ctk.CTkLabel(
                results,
                text=f"No news found for {category}.",
                text_color=GREY
            ).pack(pady=20)

    for i, category in enumerate(categories):

        ctk.CTkButton(
            category_frame,
            text=category,
            width=125,
            command=lambda c=category: select_category(c)
        ).grid(
            row=i // 3,
            column=i % 3,
            padx=5,
            pady=6
        )


# INFOGRAPHICS


def show_infographics():

    clear_page()

    heading(
        "News Analytics Dashboard",
        "Explore news trends and insights on any topic."
    )

    from collections import Counter
    from datetime import datetime
    from email.utils import parsedate_to_datetime
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

    search_frame = ctk.CTkFrame(
        main_area,
        fg_color=BLACK
    )
    search_frame.pack(fill="x", padx=20, pady=15)

    topic_entry = ctk.CTkEntry(
        search_frame,
        placeholder_text="Enter any topic (Cricket, Netflix, AI...)",
        width=350,
        height=40
    )
    topic_entry.pack(side="left", padx=10)

    chart_area = ctk.CTkScrollableFrame(
        main_area,
        fg_color=BLACK
    )
    chart_area.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=10
    )

    def analyse_topic():

        topic = topic_entry.get().strip()

        if not topic:
            messagebox.showwarning(
                "Missing Topic",
                "Please enter a topic to analyse."
            )
            return

        for widget in chart_area.winfo_children():
            widget.destroy()

        articles = fetch_news(
            topic=topic,
            max_results=50
        )

        if not articles:
            ctk.CTkLabel(
                chart_area,
                text="No news articles found.",
                text_color=GREY
            ).pack(pady=20)
            return

        ctk.CTkLabel(
            chart_area,
            text=f"News Analytics: {topic}",
            font=("Arial", 20, "bold"),
            text_color=WHITE
        ).pack(pady=15)

        ctk.CTkLabel(
            chart_area,
            text=f"Total articles found: {len(articles)}",
            font=("Arial", 16, "bold"),
            text_color=WHITE
        ).pack(pady=10)

        # 1. NEWS PUBLICATION TREND

        date_counts = Counter()

        for article in articles:

            try:
                published_date = parsedate_to_datetime(
                    article["time"]
                )

                date_counts[
                    published_date.date()
                ] += 1

            except (ValueError, TypeError, KeyError, OverflowError):
                continue

        if date_counts:

            sorted_dates = sorted(date_counts.items())

            dates = [
                date.strftime("%d %b")
                for date, count in sorted_dates
            ]

            counts = [
                count for date, count in sorted_dates
            ]

            figure = Figure(figsize=(8, 4), dpi=100)
            chart = figure.add_subplot(111)

            chart.plot(
                dates,
                counts,
                marker="o",
                linewidth=2
            )

            chart.set_title(f"Publication Trend: {topic}")
            chart.set_xlabel("Publication Date")
            chart.set_ylabel("Number of Articles")
            chart.grid(True, alpha=0.3)
            chart.tick_params(axis="x", rotation=30)

            figure.tight_layout()

            canvas = FigureCanvasTkAgg(
                figure,
                master=chart_area
            )

            canvas.draw()
            canvas.get_tk_widget().pack(
                fill="x",
                padx=15,
                pady=20
            )

        else:
            ctk.CTkLabel(
                chart_area,
                text="Publication dates unavailable.",
                text_color=GREY
            ).pack(pady=10)

        # 2. NEWS SOURCE COMPARISON

        source_counts = Counter()

        for article in articles:
            source = article.get("source", "Unknown")
            source_counts[source] += 1

        source_figure = Figure(figsize=(8, 4), dpi=100)
        source_chart = source_figure.add_subplot(111)

        sources = list(source_counts.keys())
        source_values = list(source_counts.values())

        source_chart.barh(
            sources,
            source_values
        )

        source_chart.set_title(
            f"News Source Comparison: {topic}"
        )

        source_chart.set_xlabel("Number of Articles")
        source_figure.tight_layout()

        source_canvas = FigureCanvasTkAgg(
            source_figure,
            master=chart_area
        )

        source_canvas.draw()
        source_canvas.get_tk_widget().pack(
            fill="x",
            padx=15,
            pady=20
        )

        # 3. SENTIMENT ANALYSIS

        positive_words = {
            "success", "growth", "profit", "win",
            "improve", "positive", "rise", "increase",
            "record", "best", "achievement", "launch",
            "benefit", "strong", "breakthrough"
        }

        negative_words = {
            "loss", "crisis", "decline", "fall",
            "negative", "fail", "drop", "risk",
            "attack", "fraud", "crash", "worst",
            "warning", "problem", "decrease"
        }

        sentiment_counts = Counter()

        for article in articles:

            headline = article.get("title", "").lower()

            positive_score = sum(
                1 for word in positive_words
                if word in headline
            )

            negative_score = sum(
                1 for word in negative_words
                if word in headline
            )

            if positive_score > negative_score:
                sentiment_counts["Positive"] += 1

            elif negative_score > positive_score:
                sentiment_counts["Negative"] += 1

            else:
                sentiment_counts["Neutral"] += 1

        sentiment_figure = Figure(figsize=(7, 4), dpi=100)
        sentiment_chart = sentiment_figure.add_subplot(111)

        sentiment_chart.pie(
            list(sentiment_counts.values()),
            labels=list(sentiment_counts.keys()),
            autopct="%1.1f%%",
            startangle=90
        )

        sentiment_chart.set_title(
            f"News Sentiment Analysis: {topic}"
        )

        sentiment_figure.tight_layout()

        sentiment_canvas = FigureCanvasTkAgg(
            sentiment_figure,
            master=chart_area
        )

        sentiment_canvas.draw()
        sentiment_canvas.get_tk_widget().pack(
            fill="x",
            padx=15,
            pady=20
        )

        # 4. CATEGORY DISTRIBUTION

        category_counts = Counter()

        for article in articles:

            title = article.get("title", "").lower()

            if any(word in title for word in [
                "cricket", "football", "sports", "match", "player"
            ]):
                category = "Sports"

            elif any(word in title for word in [
                "movie", "film", "netflix", "actor", "music"
            ]):
                category = "Entertainment"

            elif any(word in title for word in [
                "technology", "ai", "software", "google", "computer"
            ]):
                category = "Technology"

            elif any(word in title for word in [
                "business", "company", "market", "economy", "profit"
            ]):
                category = "Business"

            elif any(word in title for word in [
                "science", "research", "space", "study", "discovery"
            ]):
                category = "Science"

            else:
                category = "Other"

            category_counts[category] += 1

        category_figure = Figure(figsize=(7, 4), dpi=100)
        category_chart = category_figure.add_subplot(111)

        category_chart.pie(
            list(category_counts.values()),
            labels=list(category_counts.keys()),
            autopct="%1.1f%%",
            startangle=90
        )

        category_chart.set_title(
            "News Category Distribution"
        )

        category_figure.tight_layout()

        category_canvas = FigureCanvasTkAgg(
            category_figure,
            master=chart_area
        )

        category_canvas.draw()
        category_canvas.get_tk_widget().pack(
            fill="x",
            padx=15,
            pady=20
        )

    # ANALYSE BUTTON

    analyse_button = ctk.CTkButton(
        search_frame,
        text="Analyse",
        width=120,
        height=40,
        command=analyse_topic
    )

    analyse_button.pack(side="left", padx=10)

# MY PROFILE



def upload_profile_picture():

    file_path = filedialog.askopenfilename(
        title="Select Profile Picture",
        filetypes=[
            ("Image Files", "*.png *.jpg *.jpeg")
        ]
    )

    if not file_path:
        return

    try:
        pil_img = Image.open(file_path)
        pil_img = pil_img.convert("RGB")
        pil_img.save("profilepic.jpeg", "JPEG")

        messagebox.showinfo(
            "Success",
            "Profile picture updated successfully!"
        )

        show_profile()

    except Exception as e:
        messagebox.showerror(
            "Upload Error",
            str(e)
        )


def show_profile():

    clear_page()

    heading(
        "My Profile",
        "Manage your profile, favourite news topics and email sharing."
    )

    # PROFILE HEADER

    profile_header = ctk.CTkFrame(
        main_area,
        fg_color="transparent"
    )
    profile_header.pack(fill="x", padx=28, pady=5)

    # PROFILE IMAGE

    try:
        pil_img = Image.open("profilepic.jpeg")

        profile_img = ctk.CTkImage(
            light_image=pil_img,
            dark_image=pil_img,
            size=(110, 110)
        )

        profile_pic_label = ctk.CTkLabel(
            profile_header,
            image=profile_img,
            text=""
        )
        profile_pic_label.image = profile_img

    except FileNotFoundError:

        profile_pic_label = ctk.CTkLabel(
            profile_header,
            text="No Image",
            width=110,
            height=110,
            text_color=GREY
        )

    profile_pic_label.grid(
        row=0,
        column=0,
        rowspan=2,
        padx=(0, 20)
    )
    ctk.CTkButton(
        profile_header,
        text="Change Photo",
        width=110,
        height=28,
        font=("Arial", 11),
        command=upload_profile_picture
    ).grid(
        row=2,
        column=0,
        padx=(0, 20),
        pady=5
    )
    ctk.CTkLabel(
        profile_header,
        text="My Profile",
        font=("Arial", 22, "bold"),
        text_color=WHITE
    ).grid(row=0, column=1, sticky="w", pady=8)

    ctk.CTkLabel(
        profile_header,
        text="Welcome to News Insight!",
        font=("Arial", 14),
        text_color=GREY
    ).grid(row=1, column=1, sticky="w")

    # PROFILE TABS

    option_tab = ctk.CTkTabview(
        main_area,
        fg_color=BLACK,
        width=700,
        height=430
    )

    option_tab.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=5
    )

    my_news_tab = option_tab.add("My News")
    email_tab = option_tab.add("Email News")

    # ==================================
    # MY NEWS TAB
    # ==================================

    ctk.CTkLabel(
        my_news_tab,
        text="My Favourite News Topics",
        font=("Arial", 20, "bold"),
        text_color=WHITE
    ).pack(anchor="w", padx=15, pady=15)

    topic_entry = ctk.CTkEntry(
        my_news_tab,
        placeholder_text="Enter a topic (e.g. AI, Business, Technology)",
        width=350,
        height=38
    )
    topic_entry.pack(anchor="w", padx=15, pady=8)

    # LOAD SAVED TOPICS

    my_news_topics = get_user_topics(current_user_id)

    # TOPIC LIST

    topic_list = ctk.CTkScrollableFrame(
        my_news_tab,
        fg_color=BLACK
    )
    topic_list.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=10
    )

    # DISPLAY NEWS FOR A TOPIC

    def show_topic_news(topic):

        clear_page()

        heading(
            topic,
            "Latest news related to " + topic
        )

        articles = fetch_news(
            topic=topic,
            max_results=20
        )

        if not articles:
            ctk.CTkLabel(
                main_area,
                text="No news found for this topic.",
                text_color=GREY
            ).pack(pady=20)

            return

        for article in articles:
            create_news_card(main_area, article)

    # REFRESH TOPIC LIST

    def refresh_topics():

        for widget in topic_list.winfo_children():
            widget.destroy()

        if not my_news_topics:

            ctk.CTkLabel(
                topic_list,
                text="No topics added yet. Add your first topic above.",
                text_color=GREY
            ).pack(pady=15)

            return

        for topic in my_news_topics:

            ctk.CTkButton(
                topic_list,
                text=topic,
                width=250,
                anchor="w",
                command=lambda t=topic: show_topic_news(t)
            ).pack(anchor="w", pady=5)

    # ADD NEW TOPIC

    def add_topic():

        topic = topic_entry.get().strip()

        if not topic:

            messagebox.showwarning(
                "Missing Topic",
                "Please enter a topic."
            )
            return

        if topic.lower() in [t.lower() for t in my_news_topics]:

            messagebox.showinfo(
                "Already Added",
                "This topic is already in My News."
            )
            return

        saved = save_user_topic(
            current_user_id,
            topic
        )

        if not saved:

            messagebox.showinfo(
                "Already Added",
                "This topic is already saved."
            )
            return

        my_news_topics.append(topic)

        topic_entry.delete(0, "end")

        refresh_topics()

    # ADD TOPIC BUTTON

    ctk.CTkButton(
        my_news_tab,
        text="+ Add Topic",
        width=150,
        height=38,
        command=add_topic
    ).pack(
        anchor="w",
        padx=15,
        pady=8
    )

    refresh_topics()

    # ==================================
    # EMAIL NEWS TAB
    # ==================================

    # SCROLLABLE EMAIL CONTENT

    email_content = ctk.CTkScrollableFrame(
        email_tab,
        fg_color=BLACK
    )
    email_content.pack(
        fill="both",
        expand=True,
        padx=5,
        pady=5
    )

    ctk.CTkLabel(
        email_content,
        text="Send News to Your Email",
        font=("Arial", 20, "bold"),
        text_color=WHITE
    ).pack(anchor="w", padx=15, pady=15)

    ctk.CTkLabel(
        email_content,
        text="Enter your email details to share selected news.",
        font=("Arial", 13),
        text_color=GREY
    ).pack(anchor="w", padx=15, pady=5)

    # SENDER EMAIL

    sender_entry = ctk.CTkEntry(
        email_content,
        placeholder_text="Your Gmail address",
        width=350,
        height=38
    )
    sender_entry.pack(anchor="w", padx=15, pady=8)

    # GMAIL APP PASSWORD

    password_entry = ctk.CTkEntry(
        email_content,
        placeholder_text="Gmail App Password",
        show="*",
        width=350,
        height=38
    )
    password_entry.pack(anchor="w", padx=15, pady=8)

    # RECEIVER EMAIL

    receiver_entry = ctk.CTkEntry(
        email_content,
        placeholder_text="Receiver email address",
        width=350,
        height=38
    )
    receiver_entry.pack(anchor="w", padx=15, pady=8)

    # SELECT BOOKMARKED NEWS

    ctk.CTkLabel(
        email_content,
        text="Select News You Want to Share",
        font=("Arial", 16, "bold"),
        text_color=WHITE
    ).pack(anchor="w", padx=15, pady=12)

    selected_articles = []

    selection_frame = ctk.CTkScrollableFrame(
        email_content,
        fg_color=BLACK,
        height=120
    )
    selection_frame.pack(
        fill="x",
        padx=15,
        pady=5
    )

    # DISPLAY BOOKMARKED ARTICLES

    if not bookmarks:

        ctk.CTkLabel(
            selection_frame,
            text="No bookmarked news available.",
            text_color=GREY
        ).pack(pady=15)

    else:

        for article in bookmarks:

            article_var = ctk.BooleanVar(value=False)

            def update_selection(
                article=article,
                variable=article_var
            ):

                if variable.get():

                    if article not in selected_articles:
                        selected_articles.append(article)

                else:

                    if article in selected_articles:
                        selected_articles.remove(article)

            ctk.CTkCheckBox(
                selection_frame,
                text=article.get("title", "Untitled News"),
                variable=article_var,
                command=update_selection,
                text_color=WHITE
            ).pack(
                anchor="w",
                padx=10,
                pady=8
            )

    # SEND NEWS THROUGH EMAIL

    def send_news_email():

        sender = sender_entry.get().strip()

        app_password = (
            password_entry.get().strip().replace(" ", "")
        )

        receiver = receiver_entry.get().strip()

        # CHECK EMAIL DETAILS

        if not sender or not app_password or not receiver:

            messagebox.showwarning(
                "Missing Details",
                "Please enter sender email, app password and receiver email."
            )
            return

        # CHECK SELECTED ARTICLES

        if not selected_articles:

            messagebox.showwarning(
                "No News Selected",
                "Please select at least one bookmarked article."
            )
            return

        try:

            # CREATE EMAIL

            email = EmailMessage()

            email["Subject"] = "Shared News - News Insight"
            email["From"] = sender
            email["To"] = receiver

            plain_text = (
                "Here are the news articles I selected for you.\n\n"
            )

            html_content = """
            <html>
            <body>
                <h2>News Shared With You</h2>
                <p>Here are some interesting articles to read.</p>
            """

            # ADD SELECTED ARTICLES

            for article in selected_articles:

                title = article.get("title", "No title")
                description = article.get("description", "")
                source = article.get("source", "Google News")
                date = article.get("time", "Date unavailable")
                link = article.get("link", "")

                plain_text += f"{title}\n"
                plain_text += f"{description}\n"
                plain_text += f"Source: {source}\n"
                plain_text += f"Published: {date}\n"
                plain_text += f"Read: {link}\n\n"

                html_content += f"""
                <div style="margin-bottom:20px;">
                    <h3>{escape(title)}</h3>
                    <p>{escape(description)}</p>
                    <p><b>Source:</b> {escape(source)}</p>
                    <p><b>Published:</b> {escape(date)}</p>
                    <a href="{escape(link, quote=True)}">
                        Read Full Article
                    </a>
                </div>
                <hr>
                """

            html_content += """
            </body>
            </html>
            """

            email.set_content(plain_text)

            email.add_alternative(
                html_content,
                subtype="html"
            )

                        # SEND EMAIL

            with smtplib.SMTP(
                "smtp.gmail.com",
                587,
                timeout=30
            ) as server:
                
                server.ehlo()
                server.starttls()
                server.ehlo()

                server.login(sender, app_password)
                server.send_message(email)

            messagebox.showinfo(
                "Success",
                "Selected news articles shared successfully!"
            )

            password_entry.delete(0, "end")

        except Exception as e:

            messagebox.showerror(
                "Email Error",
                str(e)
            )

    # SEND SELECTED NEWS BUTTON

    ctk.CTkButton(
        email_content,
        text="Send Selected News",
        width=220,
        height=42,
        font=("Arial", 15, "bold"),
        command=send_news_email
    ).pack(
        anchor="w",
        padx=15,
        pady=20
    )

# SIDEBAR TITLE

ctk.CTkLabel(
    sidebar,
    text="NEWS INSIGHT",
    font=("Arial", 23, "bold"),
    text_color=WHITE
).pack(pady=(45, 55))

# EXACTLY SIX SIDEBAR BUTTONS

navigation = [
    ("Dashboard", show_dashboard),
    ("Search News", show_search),
    ("News by Category", show_categories),
    ("Infographics", show_infographics),
    ("My Bookmarks", show_bookmarks),
    ("My Profile", show_profile)
]

for name, function in navigation:

    ctk.CTkButton(
        sidebar,
        text=name,
        width=220,
        height=45,
        corner_radius=4,
        fg_color="#263F59",
        hover_color=HOVER,
        text_color=WHITE,
        font=("Arial", 14, "bold"),
        command=function
    ).pack(padx=20, pady=9)

# START APPLICATION


def open_dashboard(user_details):

    global current_user_id, current_user_name, bookmarks

    current_user_id = user_details[0]
    current_user_name = user_details[1]

    # LOAD SAVED BOOKMARKS
    bookmarks = get_user_bookmarks(current_user_id)

    app.deiconify()
    show_dashboard()

    print("Logged in successfully:", current_user_name)
    print("User ID:", current_user_id)



app.withdraw()

show_login(open_dashboard)

app.mainloop()



