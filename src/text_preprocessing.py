"""Các quy tắc chuẩn hóa và tách token dùng chung trong chương văn bản."""

from html import unescape
import re
import unicodedata

from nltk.tokenize import wordpunct_tokenize

TAG = re.compile(r"</?[A-Za-z][^<>]*>|<!--.*?-->", flags=re.DOTALL)
URL = re.compile(r"(?i)\b(?:https?://|www\.)[^\s<]+")
SOCIAL = re.compile(r"(?<!\w)[@#](?=[^\W\d_])\w+", flags=re.UNICODE)
WHITESPACE = re.compile(r"\s+")


def lower(text):
    return unicodedata.normalize("NFKC", text).lower()


def markup(text):
    # AG News dùng các thực thể dạng #36; ở một số văn bản.
    text = re.sub(r"(?<!&)#(\d{2,5});", r"&#\1;", text)
    return TAG.sub(" ", unescape(text))


def links(text):
    def keep_terminal_punctuation(match):
        url = match.group()
        return " " + url[len(url.rstrip(".!?")):]
    return URL.sub(keep_terminal_punctuation, text)


def social(text):
    return SOCIAL.sub(lambda m: " " + m.group()[1:] if m.group().startswith("#") else " ", text)


def special(text, keep_digits=True):
    # Giữ dấu kết câu. Chuỗi backslash trong bản tin được tách thành khoảng trắng.
    text = re.sub(r"[^\w\s.!?]", " ", text, flags=re.UNICODE).replace("_", " ")
    return text if keep_digits else re.sub(r"\d+", " ", text)


def whitespace(text):
    return WHITESPACE.sub(" ", text).strip()


STEPS = {
    "HTML + entity": markup,
    "Unicode + lowercase": lower,
    "URL": links,
    "Mention + hashtag": social,
    "Ký tự đặc biệt (giữ số)": special,
    "Whitespace": whitespace,
}


def clean_text(text):
    for step in STEPS.values():
        text = step(text)
    return text


def words(text):
    return [t for t in wordpunct_tokenize(text) if t.isalnum()]
