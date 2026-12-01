from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser


def is_allowed_to_crawl(url, user_agent):
    parser = RobotFileParser(urljoin(url, "/robots.txt"))
    parser.read()
    return parser.can_fetch(user_agent, url)
