import shutil
from pathlib import Path

import frontmatter
import markdown
from jinja2 import Environment, FileSystemLoader

MAIN_PATH = Path("content")
STYLE_PATH = Path("style")
BLOG_PATH = MAIN_PATH / "blog"
BLOG_POST_PATH = BLOG_PATH / "posts"

OUTPUT_PATH = Path("build")
POST_OUTPUT_PATH = OUTPUT_PATH / "posts"

# copied into the output as is
STATIC_DIRS = ["assets", "style"]
STATIC_FILES = ["theme.js", "robots.txt", "CNAME"]

RECENT_POST_COUNT = 4

env = Environment(loader=FileSystemLoader("templates"), autoescape=True)
main_template = env.get_template("main.html.j2")
blog_template = env.get_template("blog.html.j2")
post_template = env.get_template("post.html.j2")

md = markdown.Markdown(
    extensions=["extra", "smarty", "codehilite", "pymdownx.arithmatex"],
    extension_configs={
        "codehilite": {"guess_lang": False},
        "pymdownx.arithmatex": {"generic": True},
    },
)

def load_page(path: Path) -> dict[str, object]:
    post = frontmatter.load(path)
    data = dict(post.metadata)
    data["content"] = md.reset().convert(post.content)
    return data

def collect_posts() -> list[dict[str, object]]:
    contents = []
    for post in BLOG_POST_PATH.glob("*.md"):
        post_content = load_page(post)
        post_output_path = POST_OUTPUT_PATH / f"{post.stem}.html"
        post_content["link"] = post_output_path.relative_to(OUTPUT_PATH).as_posix()
        contents.append(post_content)  # pyright: ignore[reportUnknownMemberType]
    return contents  # pyright: ignore[reportUnknownVariableType]


def main():
    # start clean so deleted posts don't linger
    shutil.rmtree(OUTPUT_PATH, ignore_errors=True)
    POST_OUTPUT_PATH.mkdir(parents=True)

    for name in STATIC_DIRS:
        _ = shutil.copytree(name, OUTPUT_PATH / name)
    for name in STATIC_FILES:
        _ = shutil.copy(name, OUTPUT_PATH)
    
    for src in MAIN_PATH.glob("*.md"):
        context = load_page(src)
        output_file = (OUTPUT_PATH / f"{src.stem}.html")
        with open(output_file, '+w') as f:
            _ = f.write(main_template.render(**context))
        print(f"wrote output to {output_file}")

    posts = collect_posts()
    posts.sort(key=(lambda p : str(p["date"])))
    posts.reverse()
    recent_posts = posts[:RECENT_POST_COUNT]

    for src in BLOG_PATH.glob("*.md"):
        context = load_page(src)
        context["posts"] = posts
        context["recent_posts"] = recent_posts
        output_file = (OUTPUT_PATH / f"{src.stem}.html")
        with open(output_file, '+w') as f:
            _ = f.write(blog_template.render(**context))
        print(f"wrote output to {output_file}")


    for src in BLOG_POST_PATH.glob("*.md"):
        context = load_page(src)
        context["recent_posts"] = recent_posts
        output_file = (POST_OUTPUT_PATH / f"{src.stem}.html")
        with open(output_file, '+w') as f:
            _ = f.write(post_template.render(**context))
        print(f"wrote output to {output_file}")

if __name__ == "__main__":
    main()
