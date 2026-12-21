"""
Project 9: Personal Book Library
Answers: books per genre, average rating per author, pages read vs pending.
"""
import pandas as pd

# ---------------------------------------------------------------
# PART 1: PYTHON BASICS (variables, lists/dicts, if/else, loops,
#         input validation)
# ---------------------------------------------------------------
VALID_STATUS = ["Completed", "Reading", "Pending"]   # list
LENGTH_LIMITS = {"Short": 200, "Medium": 400}         # dictionary


def ask_text(prompt):
    """Keep asking until the user types something non-empty."""
    while True:
        value = input(prompt).strip()
        if value == "":
            print("  ! This cannot be empty.")
        else:
            return value


def ask_pages():
    """Pages must be a positive whole number."""
    while True:
        value = input("Pages: ").strip()
        if not value.isdigit() or int(value) <= 0:
            print("  ! Enter a positive whole number.")
        else:
            return int(value)


def ask_status():
    while True:
        value = input("Status (Completed/Reading/Pending): ").strip().title()
        if value in VALID_STATUS:
            return value
        print("  ! Status must be one of:", VALID_STATUS)


def ask_rating(status):
    """Only completed books get a rating. Rating must be 1-5."""
    if status != "Completed":
        return None
    while True:
        value = input("Rating (1-5): ").strip()
        try:
            rating = float(value)
        except ValueError:
            print("  ! Rating must be a number.")
            continue
        if 1 <= rating <= 5:
            return rating
        print("  ! Rating must be between 1 and 5.")


def add_books_interactively(df):
    """Let the user add new books, with validation on every field."""
    while input("\nAdd a new book? (y/n): ").strip().lower() == "y":
        status = None
        new_book = {
            "title": ask_text("Title: "),
            "author": ask_text("Author: "),
            "genre": ask_text("Genre: "),
            "pages": ask_pages(),
        }
        status = ask_status()
        new_book["status"] = status
        new_book["rating"] = ask_rating(status)
        df = pd.concat([df, pd.DataFrame([new_book])], ignore_index=True)
        print("  Book added!")
    return df


# ---------------------------------------------------------------
# PART 2: PANDAS
# ---------------------------------------------------------------
# 1) Load and explore
df = pd.read_csv("books.csv")
print("=== FIRST 5 ROWS ===")
print(df.head())
print("\n=== INFO (before cleaning) ===")
df.info()
print("\n=== DESCRIBE ===")
print(df.describe())

# 2) Clean the data
# 2a) Wrong type: 'pages' has text ("three hundred") so it became a string.
df["pages"] = pd.to_numeric(df["pages"], errors="coerce")  # bad text -> NaN
df["pages"] = df["pages"].fillna(df["pages"].median()).astype(int)

# 2b) Missing values
df["genre"] = df["genre"].fillna("Unknown")
# Missing rating is normal for unread books, so we leave those as NaN
# (NaN is ignored when averaging).

print("\n=== INFO (after cleaning) ===")
df.info()

# 3) Optional: add books from the keyboard (with validation)
df = add_books_interactively(df)

# 4) Calculated column: length category using the dictionary + a loop
def categorize(pages):
    for label, limit in LENGTH_LIMITS.items():
        if pages < limit:
            return label
    return "Long"

df["length_category"] = df["pages"].apply(categorize)

# ---------------------------------------------------------------
# PART 3: ANSWER THE KEY QUESTIONS
# ---------------------------------------------------------------
# Q1: Books per genre (groupby + aggregate)
books_per_genre = (df.groupby("genre")["title"].count()
                     .sort_values(ascending=False)
                     .reset_index(name="num_books"))
print("\n=== BOOKS PER GENRE ===")
print(books_per_genre)

# Q2: Average rating per author (only rated books)
avg_rating = (df.groupby("author")["rating"].mean()
                .dropna()
                .round(2)
                .sort_values(ascending=False)
                .reset_index(name="avg_rating"))
print("\n=== AVERAGE RATING PER AUTHOR ===")
print(avg_rating)

# Q3: Pages read vs pending (filtering with conditions)
pages_read = df[df["status"] == "Completed"]["pages"].sum()
pages_pending = df[df["status"].isin(["Reading", "Pending"])]["pages"].sum()
total = pages_read + pages_pending
print("\n=== PAGES READ vs PENDING ===")
print(f"Read:    {pages_read} pages ({pages_read / total:.0%})")
print(f"Pending: {pages_pending} pages ({pages_pending / total:.0%})")

# Extra filtering example: completed books rated 4.5 or higher
favourites = df[(df["status"] == "Completed") & (df["rating"] >= 4.5)]
print("\n=== TOP-RATED BOOKS (4.5+) ===")
print(favourites[["title", "author", "rating"]]
      .sort_values("rating", ascending=False))

# ---------------------------------------------------------------
# PART 4: SAVE RESULTS
# ---------------------------------------------------------------
avg_rating.to_csv("author_ratings.csv", index=False)
df.to_csv("books_cleaned.csv", index=False)
print("\nSaved: author_ratings.csv and books_cleaned.csv")
