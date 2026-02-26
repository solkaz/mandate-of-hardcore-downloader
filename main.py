import os
import re
from dataclasses import dataclass
from typing import cast
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup, ResultSet, Tag

notice_title = re.compile("D\\d+N\\d+: .+")


@dataclass
class Notice:
    url: str
    title: str


def main():
    r = requests.get("https://mandateofhardcore.wordpress.com/category/notices/")
    main_element = cast(Tag, BeautifulSoup(r.text, features="html.parser").find("main"))
    if main is None:
        print("Couldn't find main element, exiting")
        exit(1)
        return
    notices_elements = cast(
        ResultSet[Tag],
        main_element.find_all("a", string=notice_title),  # type: ignore
    )
    os.mkdir("MoH")
    for notice_el in notices_elements:
        download_notice(
            Notice(url=cast(str, notice_el.attrs["href"]), title=notice_el.get_text())
        )


def download_notice(notice: Notice):
    r = requests.get(notice.url)
    content_el = cast(
        Tag,
        BeautifulSoup(r.text, features="html.parser").find(
            "div", class_="entry-content"
        ),
    )
    if content_el is None:
        print(f"Couldn't find content element for notice {notice.title}, exiting")
        exit(1)
        return

    image_elements = cast(ResultSet[Tag], content_el.find_all("img"))
    image_srcs = [clean_url(image_el.attrs["src"]) for image_el in image_elements]

    os.mkdir(os.path.join("MoH", notice.title))
    for image_src in image_srcs:
        print(urlparse(image_src).path.split("/")[-1])
        response = requests.get(image_src)
        with open(
            os.path.join("MoH", notice.title, urlparse(image_src).path.split("/")[-1]),
            "wb",
        ) as file:
            file.write(response.content)


def clean_url(url: str) -> str:
    return urljoin(url, urlparse(url).path)


if __name__ == "__main__":
    main()
