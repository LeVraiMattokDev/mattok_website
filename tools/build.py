#!/usr/bin/env python3
"""Generate the static matt0k site from content/site.json."""

from __future__ import annotations

import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "content" / "site.json").read_text(encoding="utf-8"))

def e(value: object) -> str:
    return html.escape(str(value), quote=True)


def prefix(depth: int) -> str:
    return "../" * depth


def home_href(lang: str, depth: int) -> str:
    if lang == "fr":
        return prefix(depth) or "./"
    return prefix(depth) + "en/"


def project_href(lang: str, slug: str, depth: int) -> str:
    if lang == "fr":
        return f"{prefix(depth)}projets/{slug}/"
    return f"{prefix(depth)}en/projects/{slug}/"


def alt_href(lang: str, kind: str, slug: str | None, depth: int) -> str:
    other = "en" if lang == "fr" else "fr"
    if kind == "home":
        return home_href(other, depth)
    if kind == "project" and slug:
        return project_href(other, slug, depth)
    return home_href(other, depth)


def canonical(lang: str, kind: str, slug: str | None) -> str:
    origin = DATA["origin"].rstrip("/")
    if kind == "home":
        return origin + ("/" if lang == "fr" else "/en/")
    if kind == "project" and slug:
        path = f"/projets/{slug}/" if lang == "fr" else f"/en/projects/{slug}/"
        return origin + path
    return origin + "/"


def chrome(lang: str, depth: int, kind: str, slug: str | None, title: str, description: str, body: str) -> str:
    ui = DATA["ui"][lang]
    rel = prefix(depth)
    fr_current = ' aria-current="page"' if lang == "fr" else ""
    en_current = ' aria-current="page"' if lang == "en" else ""
    other_lang = "en" if lang == "fr" else "fr"
    canon = canonical(lang, kind, slug)
    alt = DATA["origin"].rstrip("/") + ("/en/" if lang == "fr" else "/")
    if kind == "project" and slug:
        alt = canonical(other_lang, "project", slug)
    og = DATA["origin"].rstrip("/") + "/og.png"
    json_ld = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": "Mathys",
        "alternateName": "matt0k",
        "url": DATA["origin"] + "/",
        "email": DATA["email"],
        "image": DATA["origin"] + "/images/portrait.jpg",
        "homeLocation": {"@type": "Place", "name": "Valais, Switzerland"},
        "knowsLanguage": ["fr", "en", "de", "pt"],
        "sameAs": [item["href"] for item in DATA["socials"]],
    }
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}" />
  <meta name="author" content="matt0k" />
  <meta name="theme-color" content="#163a78" />
  <link rel="canonical" href="{e(canon)}" />
  <link rel="alternate" hreflang="fr" href="{e(canonical('fr', kind if kind != 'missing' else 'home', slug))}" />
  <link rel="alternate" hreflang="en" href="{e(canonical('en', kind if kind != 'missing' else 'home', slug))}" />
  <link rel="alternate" hreflang="x-default" href="{e(canonical('fr', kind if kind != 'missing' else 'home', slug))}" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="matt0k" />
  <meta property="og:title" content="{e(title)}" />
  <meta property="og:description" content="{e(description)}" />
  <meta property="og:url" content="{e(canon)}" />
  <meta property="og:image" content="{e(og)}" />
  <meta property="og:locale" content="{'fr_CH' if lang == 'fr' else 'en_US'}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{e(title)}" />
  <meta name="twitter:description" content="{e(description)}" />
  <meta name="twitter:image" content="{e(og)}" />
  <link rel="icon" href="{rel}favicon.svg" type="image/svg+xml" />
  <link rel="apple-touch-icon" href="{rel}apple-touch-icon.png" />
  <link rel="manifest" href="{rel}site.webmanifest" />
  <link rel="preload" href="{rel}fonts/fraunces-latin.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="preload" href="{rel}fonts/familjen-latin.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="stylesheet" href="{rel}styles.css" />
  <script type="application/ld+json">{json.dumps(json_ld, ensure_ascii=False)}</script>
</head>
<body>
  <a class="skip" href="#main">{e(ui['skip'])}</a>
  <header class="bar">
    <div class="bar__inner">
      <a class="brand" href="{home_href(lang, depth)}"><span>matt0k</span></a>
      <div class="bar__tools">
        <a class="mail" href="mailto:{e(DATA['email'])}">{e(DATA['email'])}</a>
        <span class="when"><span class="dot" aria-hidden="true"></span><span data-clock data-label="{e(ui['clock'])}">{e(ui['available'])}</span></span>
        <nav class="langs" aria-label="Language">
          <a href="{home_href('fr', depth) if kind != 'project' else project_href('fr', slug or '', depth)}"{fr_current} hreflang="fr">fr</a>
          <a href="{home_href('en', depth) if kind != 'project' else project_href('en', slug or '', depth)}"{en_current} hreflang="en">en</a>
        </nav>
      </div>
    </div>
  </header>
  <main id="main" class="wrap">
{body}
  </main>
  <footer class="foot">
    <div class="wrap">
      <span>{e(ui['footer'])}</span>
      <span>© <span data-year>2027</span></span>
    </div>
  </footer>
  <script src="{rel}script.js"></script>
</body>
</html>
"""


def render_body_blocks(blocks: list[dict]) -> str:
    parts = []
    for block in blocks:
        if "h" in block:
            parts.append(f"      <h2>{e(block['h'])}</h2>")
        if "p" in block:
            parts.append(f"      <p>{e(block['p'])}</p>")
        if "list" in block:
            items = "\n".join(f"        <li>{e(item)}</li>" for item in block["list"])
            parts.append(f"      <ul>\n{items}\n      </ul>")
    return "\n".join(parts)


def home_page(lang: str) -> str:
    ui = DATA["ui"][lang]
    depth = 0 if lang == "fr" else 1
    projects = []
    for project in DATA["projects"]:
        flag = f'<span class="flag">{e(ui["stopped"])}</span>' if project["stopped"] else ""
        stopped = " is-stopped" if project["stopped"] else ""
        projects.append(
            f"""      <a class="project{stopped}" href="{project_href(lang, project['slug'], depth)}">
        <span class="project__name">{e(project['title'])}{flag}</span>
        <span class="project__year">{e(project['year'])}</span>
        <p class="project__desc">{e(project['summary'][lang])}</p>
      </a>"""
        )
    also = "\n".join(
        f'      <li><a href="{e(item["href"])}">{e(item[lang])}</a></li>' for item in DATA["also"]
    )
    about = "\n".join(f"        <p>{e(paragraph)}</p>" for paragraph in DATA["about"][lang])
    facts = "\n".join(
        f"          <dt>{e(fact['label'][lang])}</dt><dd>{e(fact['value'][lang])}</dd>" for fact in DATA["facts"]
    )
    skills = "\n".join(
        f"""        <div class="skill">
          <dt>{e(skill['group'][lang])}</dt>
          <dd>{e(', '.join(skill['items']))}</dd>
        </div>"""
        for skill in DATA["skills"]
    )
    journey = "\n".join(
        f"""        <li class="step">
          <time>{e(step['when'][lang])}</time>
          <div>
            <h3>{e(step['title'][lang])}</h3>
            <p class="role">{e(step['role'][lang])}</p>
            <p>{e(step['text'][lang])}</p>
          </div>
        </li>"""
        for step in DATA["journey"]
    )
    socials = "\n".join(
        f'        <li><a href="{e(item["href"])}">{e(item["label"])}</a></li>' for item in DATA["socials"]
    )
    body = f"""    <section class="hero">
      <p class="place">{e(DATA['place'][lang])}</p>
      <h1>matt<span class="zero">0</span>k</h1>
      <p class="hello">{e(DATA['intro'][lang])}</p>
      <p class="aside">{e(DATA['aside'][lang])}</p>
    </section>

    <section class="section" id="projets" aria-labelledby="projects-title">
      <h2 id="projects-title">{e(ui['projects'])}</h2>
      <div class="projects">
{chr(10).join(projects)}
      </div>
      <h2 class="also-title">{e(ui['also'])}</h2>
      <ul class="also">
{also}
      </ul>
    </section>

    <section class="section" id="a-propos" aria-labelledby="about-title">
      <h2 id="about-title">{e(ui['about'])}</h2>
      <div class="about">
        <img class="portrait" src="{prefix(depth)}{e(DATA['portrait'])}" alt="{e(DATA['portraitAlt'][lang])}" width="168" height="224" />
        <div>
{about}
          <dl class="facts">
{facts}
          </dl>
        </div>
      </div>
    </section>

    <section class="section" id="stack" aria-labelledby="stack-title">
      <h2 id="stack-title">{e(ui['stack'])}</h2>
      <dl class="skills">
{skills}
      </dl>
    </section>

    <section class="section" id="parcours" aria-labelledby="journey-title">
      <h2 id="journey-title">{e(ui['journey'])}</h2>
      <ol class="journey">
{journey}
      </ol>
    </section>

    <section class="section" id="contact" aria-labelledby="contact-title">
      <h2 id="contact-title">{e(ui['contact'])}</h2>
      <p class="contact__lead">{e(DATA['aside'][lang])}</p>
      <div class="contact__row">
        <a class="contact__mail" href="mailto:{e(DATA['email'])}">{e(DATA['email'])}</a>
        <button class="copy" type="button" data-copy="{e(DATA['email'])}" data-copied="{e(ui['copied'])}">{e(ui['copy'])}</button>
      </div>
      <ul class="socials">
{socials}
      </ul>
    </section>
"""
    title = "matt0k · Mathys, Valais" if lang == "fr" else "matt0k · Mathys, Valais, Switzerland"
    description = DATA["intro"][lang]
    return chrome(lang, depth, "home", None, title, description, body)


def project_page(lang: str, project: dict) -> str:
    ui = DATA["ui"][lang]
    depth = 2 if lang == "fr" else 3
    links = "\n".join(
        f'        <li><a href="{e(link["href"])}">{e(link[lang])}</a></li>' for link in project["links"]
    )
    body = f"""    <article class="page-head">
      <a class="back" href="{home_href(lang, depth)}">{e(ui['back'])}</a>
      <p class="kicker">{e(project['year'])}{f" · {ui['stopped']}" if project['stopped'] else ""}</p>
      <h1>{e(project['title'])}</h1>
      <p class="lede">{e(project['summary'][lang])}</p>
      <div class="meta">
        <div><span>{e(ui['role'])}</span>{e(project['role'][lang])}</div>
        <div><span>{e(ui['year'])}</span>{e(project['year'])}</div>
        <div><span>{e(ui['stackLabel'])}</span>{e(', '.join(project['stack']))}</div>
      </div>
      <div class="prose">
{render_body_blocks(project['body'][lang])}
      </div>
      <ul class="outlinks">
{links}
      </ul>
    </article>
"""
    title = f"{project['title']} · matt0k"
    return chrome(lang, depth, "project", project["slug"], title, project["summary"][lang], body)


def missing_page() -> str:
    lang = "fr"
    ui = DATA["ui"][lang]
    body = f"""    <section class="miss">
      <h1>{e(ui['missingTitle'])}</h1>
      <p>{e(ui['missingText'])}</p>
      <p><a href="./">{e(ui['missingHome'])}</a> · <a href="en/">English</a></p>
    </section>
"""
    return chrome(lang, 0, "missing", None, f"{ui['missingTitle']} · matt0k", ui["missingText"], body)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def sitemap() -> str:
    urls = [
        canonical("fr", "home", None),
        canonical("en", "home", None),
    ]
    for project in DATA["projects"]:
        urls.append(canonical("fr", "project", project["slug"]))
        urls.append(canonical("en", "project", project["slug"]))
    items = "\n".join(f"  <url><loc>{e(url)}</loc></url>" for url in urls)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{items}\n"
        "</urlset>\n"
    )


def llms() -> str:
    lines = [
        "# matt0k",
        "",
        "> Mathys (matt0k) est un développeur suisse de 17 ans, en Valais. Il code depuis ses 11 ans.",
        "",
        "## Profil",
        "- Nom : Mathys",
        "- Pseudo : matt0k",
        "- Lieu : Valais, Suisse",
        "- Langues : français, anglais, allemand, portugais",
        "",
        "## Projets",
    ]
    for project in DATA["projects"]:
        status = " (arrêté)" if project["stopped"] else ""
        lines.append(f"- [{project['title']}]({canonical('fr', 'project', project['slug'])}){status} — {project['summary']['fr']}")
    lines += [
        "",
        "## Contact",
        f"- Email : {DATA['email']}",
        "- GitHub : https://github.com/LeVraiMattokDev",
        "- X : https://x.com/matt0k_",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    for folder in ("projets", "en"):
        target = ROOT / folder
        if target.exists():
            shutil.rmtree(target)

    write(ROOT / "index.html", home_page("fr"))
    write(ROOT / "en" / "index.html", home_page("en"))
    write(ROOT / "404.html", missing_page())
    for project in DATA["projects"]:
        write(ROOT / "projets" / project["slug"] / "index.html", project_page("fr", project))
        write(ROOT / "en" / "projects" / project["slug"] / "index.html", project_page("en", project))
    write(ROOT / "sitemap.xml", sitemap())
    write(ROOT / "llms.txt", llms())
    print("built", 2 + 1 + len(DATA["projects"]) * 2, "pages")


if __name__ == "__main__":
    main()
