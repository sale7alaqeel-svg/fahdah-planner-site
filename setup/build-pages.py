#!/usr/bin/env python3
"""يبني صفحات الخدمات والمعرض وخريطة الموقع وصور المشاركة.
التشغيل من جذر المستودع: python3 setup/build-pages.py   (يحتاج مكتبة Pillow)
عدّل النصوص أو أضف الصور في SERVICES ثم أعد التشغيل. لا تعدّل الصفحات الناتجة يدويًا.
"""
import datetime
import html
import json
import os
from urllib.parse import quote

from PIL import Image

SITE = "https://fahdahplanner.sa"
TODAY = datetime.date.today().isoformat()
WA = "https://wa.me/966531307477"
CSS_VERSION = "3"
# كل كتابات الاسم التي يبحث بها الناس. الرسمي بالتاء المربوطة، والبقية تعريف لمحركات البحث
ALT_NAMES = ["فهده بلانر", "Fahdah Planner", "FAHDAH PLANNER", "فهدة بلانر للحفلات والمناسبات", "فهده بلانر للحفلات والمناسبات"]

# slug, مجلد الصور, الاسم المختصر, العنوان, عنوان جوجل, الوصف, المقدمة, ما يشمله, ملاحظات, رقم صورة المشاركة وموضع قصها, وصف كل صورة
SERVICES = [
    dict(
        slug="reception", dir="reception", name="مدخل الاستقبال", h1="مدخل الاستقبال",
        title="مدخل استقبال للحفلات والمناسبات في بريدة | فهدة بلانر",
        desc="مدخل استقبال متكامل من فهدة بلانر في بريدة والقصيم: دولاب للعبايات، مرآة أنيقة، وأرفف منسّقة بالعطور والشموع والحلوى. شاهد الصور واحجز عبر واتساب.",
        intro="مدخل استقبال متكامل، صُمّم ليكون أول تفاصيل الفخامة في مناسبتك، ويجمع بين جمال التنسيق وثراء التفاصيل.",
        items=["دولاب مخصص لتعليق العبايات.", "مرآة أنيقة.", "أرفف منسّقة تضم الفازات والشموع.", "معطرات الجو.", "تشكيلة من الحلوى والفواكه المجففة."],
        note="تتوفر إضافة العطور وركن العناية (الباودر روم)، وإضافة الورد الطبيعي حسب الرغبة.",
        og=(12, .55),
        alts=["عطور مصفوفة على صوانٍ دائرية في مدخل الاستقبال", "إطار ذهبي بشعار فهدة بلانر بجانب العطور على رف الاستقبال",
              "أدوات عناية وتجميل في أوعية زجاجية على رف الاستقبال", "علب عناية عنابية بشعار فهدة بلانر في صندوق زجاجي بحواف ذهبية",
              "حلوى وفواكه مجففة في أوعية بيضاء مضلعة", "رف استقبال بالشموع والفازات وسلة بشعار فهدة بلانر",
              "مدخل استقبال أبيض بدولاب للعبايات ومرآة وأرفف مضاءة", "عطور على صينية دائرية في رف الاستقبال",
              "دولاب تعليق العبايات بإضاءة دافئة", "مرآة طويلة بإطار أبيض وإضاءة جانبية",
              "فواحات وشمعدان وإطار بشعار فهدة بلانر على طاولة جانبية", "مدخل الاستقبال كاملًا في مناسبة مسائية خارجية"]),
    dict(
        slug="hospitality-table", dir="dessert-table", name="طاولة الضيافة", h1="طاولة الضيافة والحلا",
        title="طاولة ضيافة وحلا للمناسبات في بريدة | فهدة بلانر",
        desc="طاولة ضيافة متكاملة من فهدة بلانر في بريدة والقصيم، بتنسيق الورد والأباجورات وصواني التقديم، بالهوية البيضاء أو الخضراء. شاهد الصور واحجز عبر واتساب.",
        intro="طاولة ضيافة متكاملة، تجمع بين أناقة العرض وجمال التنسيق، وتتوفر بالهوية البيضاء أو بحيوية اللون الأخضر.",
        items=["تنسيق الورد الصناعي.", "الأباجورات.", "8 صواني تقديم بدون تعبئة."],
        note="يمكن زيادة عدد الصواني حسب الطلب، ويتوفر تنسيق الورد الطبيعي حسب النوع والكمية.",
        og=(7, .55),
        alts=["طاولة ضيافة خضراء بأوانٍ من الشوكولاتة والورد", "أوانٍ من الحلا والشوكولاتة على طاولة ضيافة خضراء",
              "تفاصيل طاولة الضيافة الخضراء بالورد والأباجورة", "طاولة ضيافة بيضاء بالورد الوردي وصواني الحلا في مناسبة مسائية",
              "طاولة ضيافة بيضاء بتنسيق الورد والأباجورات", "صواني الشوكولاتة والبيتفور وهرم الحلا على طاولة الضيافة",
              "طاولة الضيافة البيضاء كاملة بتنسيق الورد الوردي"]),
    dict(
        slug="service-tables", dir="service-tables", name="طاولات الخدمة", h1="طاولات الخدمة",
        title="طاولات خدمة منسّقة للمناسبات في بريدة | فهدة بلانر",
        desc="طاولات خدمة منسّقة من فهدة بلانر في بريدة والقصيم: ورد وفواحة وأباجورة وماء وصحون خدمة، بالأبيض أو الأخضر. شاهد الصور واحجز عبر واتساب.",
        intro="تفاصيل صغيرة تصنع فرقًا كبيرًا؛ طاولة خدمة منسّقة بعناية لتجمع احتياجات ضيوفك في مساحة أنيقة ومتناسقة.",
        items=["تنسيق الورد الصناعي.", "علبة مناديل.", "قاعدة للماء.", "عبوتا ماء زجاجيتان.", "صحنان للخدمة.", "فواحة معطرة.", "أباجورة.", "صحن صغير للشوكولاتة أو التمر المحشي بدون تعبئة."],
        note="تتوفر إضافة الورد الطبيعي، ويُحدد سعره حسب نوع الورد والكمية.",
        og=(8, .62),
        alts=["طاولة خدمة خضراء بالورد والفواحة وعبوتي ماء زجاجيتين", "صحن تمر محشي على طاولة خدمة خضراء بجانب الورد",
              "طاولة خدمة خضراء بنقش شبكي وتنسيق ورد", "ورد وفواحة وصحن ضيافة على طاولة خدمة خضراء",
              "طاولات خدمة خضراء أمام طاولة الضيافة", "طاولتا خدمة بنقش شبكي أخضر وتنسيق الورد",
              "طاولة خدمة بيضاء بيضاوية بتنسيق ورد وردي", "طاولات خدمة بيضاء موزعة في المجلس أمام طاولة الضيافة",
              "ورد وردي وفواحة على طاولة خدمة بيضاء", "طاولة خدمة بيضاء بالورد وعلبة المناديل والماء",
              "طاولة خدمة بيضاء بأباجورة وتنسيق ورد", "طاولة خدمة بيضاء في مناسبة مسائية",
              "طاولات خدمة بيضاء موزعة أمام جلسة الضيوف"]),
    dict(
        slug="center-table", dir="center-table", name="طاولة المنتصف", h1="طاولة المنتصف",
        title="طاولة منتصف بالورد والفواحات للمناسبات في بريدة | فهدة بلانر",
        desc="طاولة منتصف منسّقة بالفازات والورد والفواحات العطرية من فهدة بلانر في بريدة والقصيم. شاهد الصور واحجز عبر واتساب.",
        intro="طاولة منتصف منسّقة بالفازات والورد، مع فواحات عطرية تضفي على المكان أجواءً دافئة ولمسة من الأناقة.",
        items=["تنسيق الفازات والورد.", "فواحات عطرية."],
        note="تتوفر إضافة أكريليك مخصص بالاسم، وتنسيق الورد الطبيعي حسب الرغبة.",
        og=(1, .5),
        alts=["طاولة منتصف بيضاء دائرية بفازات الورد والفواحات", "فواحات عطرية وفازات ورد على طاولة المنتصف",
              "طاولة المنتصف وسط جلسة الضيوف وقت الغروب"]),
    dict(
        slug="hostesses", dir="hostesses", name="المضيفات", inc="تشمل الضيافة", h1="المضيفات وباقات الضيافة",
        title="مضيفات وقهوجيات للمناسبات في بريدة | فهدة بلانر",
        desc="مضيفات وقهوجيات وباقات ضيافة من فهدة بلانر في بريدة والقصيم: قهوة عربية وشاي ومشروب ترحيبي ومباخر، لعدد 30 أو 50 أو 100 شخص. احجز عبر واتساب.",
        intro="نعتني بتفاصيل الاستقبال والتقديم، من أول مشروب ترحيبي وحتى آخر فنجان قهوة، من خلال طاقم ضيافة متكامل وتقديمات مختارة بعناية.",
        items=["مشروب ضيافة ترحيبي.", "قهوة عربية.", "تشكيلة من الشاي بأنواعه.", "كابتشينو أو قهوة سوداء.", "صواني تقديم مزينة بالورد الطبيعي.", "مباخر.", "دلال ملكية وترامس قهوة وأباريق شاي.", "حوامل فناجيل وفناجيل وبيالات."],
        note="تتوفر باقات الضيافة لعدد 30 شخصًا (قهوجية ومضيفتان)، و50 شخصًا (قهوجية و4 مضيفات)، و100 شخص (قهوجية و6 مضيفات).",
        og=(6, .42),
        alts=["مضيفة من فهدة بلانر تقدم الحلا على صحن مرتفع", "مضيفة تحمل مبخرة فضية أمام تنسيق الورد",
              "تبخير الضيوف بمبخرة مزخرفة", "مبخرة يتصاعد منها البخور في استقبال الضيوف",
              "تقديم الشاي على حامل فناجيل دائري", "تقديم المشروب الترحيبي على صينية مزينة بالورد",
              "تقديم الكابتشينو على صينية بيضاء مع الورد", "أكواب كابتشينو على صينية تقديم مزينة بالورد",
              "تقديم الشوكولاتة على صحن أبيض مرتفع", "هرم من الحلا يقدمه طاقم الضيافة",
              "تقديم الشاي على صينية بيضاء مزينة بالورد"]),
    dict(
        slug="name-stand", dir="stands", name="ستاند الاسم", h1="ستاند الاسم",
        title="ستاند اسم واستقبال للمناسبات في بريدة | فهدة بلانر",
        desc="ستاند استقبال يحمل اسم مناسبتك من فهدة بلانر في بريدة والقصيم، بالهوية البيضاء أو بلمسات خضراء، مع فازات الورد والطاولات الجانبية. احجز عبر واتساب.",
        intro="ستاند استقبال يحمل اسم مناسبتك بتنسيق أنيق، ويتوفر بالهوية البيضاء أو بلمسات خضراء هادئة.",
        items=["طباعة الاسم حسب الطلب.", "4 فازات منسّقة بالورد الصناعي.", "3 طاولات جانبية."],
        note="يتوفر تنسيق الورد الطبيعي حسب الرغبة، ويُحدد سعره حسب نوع الورد والكمية.",
        og=(10, .52),
        alts=["ستاند اسم بلوحة خضراء وفازات ورد في الحديقة", "ستاند اسم أخضر عند مدخل المناسبة",
              "ستاند اسم بين الورد والطاولات الجانبية", "لوحة الاسم الخضراء على الستاند",
              "أباجورة وشمعدان وفواحات بجانب ستاند الاسم", "شموع وفواحات على الطاولات الجانبية للستاند",
              "فازات ورد بنفسجي أمام ستاند الاسم", "ستاند الاسم مع الطاولات الجانبية والورد",
              "ستاند الاسم في مناسبة نهارية خارجية", "ستاند اسم أبيض مضاء في مناسبة مسائية",
              "ستاند الاسم بالهوية البيضاء مع الورد والأباجورة", "ستاند اسم أبيض بين فازات الورد البنفسجي",
              "ستاند الاسم الأبيض في مدخل المناسبة ليلًا"]),
]

# العنوان، النص، والصور المعروضة (مجلد الخدمة، رقم الصورة)
OCCASIONS = [
    ("الزواجات المختصرة", "نجهّز الزواج المختصر من مدخل الاستقبال حتى طاولة الضيافة: ستاند يحمل اسم العروسين، وطاولات خدمة منسّقة بالورد، ومضيفات يستقبلن الضيوف بالقهوة والبخور.", [("hospitality-table", 7), ("hostesses", 3)]),
    ("حفلات الشبكة والملكة", "تنسيق هادئ وأنيق يليق بليلة الملكة: كوشة بالورد الطبيعي، وطاولة ضيافة، وطاولة منتصف بالفازات والفواحات.", [("center-table", 1), ("service-tables", 9)]),
    ("حفلات التخرج", "احتفال بالنجاح يبدأ من ستاند الاسم عند المدخل، وطاولة حلا وضيافة تكفي ضيوفك، بالهوية البيضاء أو الباستيل.", [("name-stand", 1), ("hospitality-table", 2)]),
    ("استقبال المواليد", "نرتّب استقبال المولود بتفاصيل ناعمة: ستاند يحمل اسم المولود، وطاولات خدمة، وتقديم القهوة والحلا للضيوف.", [("hostesses", 7), ("name-stand", 7)]),
    ("الأعياد", "نهيّئ مجلسك للعيد بطاولة ضيافة متكاملة وطاولات خدمة منسّقة، مع القهوة العربية والمباخر.", [("hospitality-table", 1), ("hostesses", 4)]),
    ("الحفلات العامة والاجتماعات العائلية", "لكل مناسبة تنسيقها: اختر ما يناسبك من قائمة خدماتنا، ونرتّب لك الباقة كاملة أو القطع التي تحتاجها.", [("reception", 7), ("service-tables", 8)]),
]
QUESTIONS = [
    ("كيف أحجز تنسيق مناسبتي؟", "أرسل لنا عبر واتساب تاريخ المناسبة ومكانها، ونرسل لك الخيارات المتاحة."),
    ("ما المناطق التي تغطونها؟", "نحن في بريدة، ونغطي عنيزة والرس والبكيرية وبقية محافظات القصيم."),
    ("هل يتوفر الورد الطبيعي؟", "نعم، يتوفر تنسيق الورد الطبيعي حسب الرغبة، ويُحدد سعره حسب نوع الورد والكمية."),
    ("أين أجد الأسعار والبكجات؟", "في قائمة خدماتنا، وفيها أسعار القطع والبكجات وباقات الضيافة."),
]

e = html.escape


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"


def img_path(s, n, thumb=False):
    return f"/assets/gallery/{s['dir']}/{n:02d}{'-t' if thumb else ''}.webp"


def size(path):
    with Image.open("." + path) as im:
        return im.size


def wa_link(text):
    return f"{WA}?text={quote(text)}"


def share_image(s):
    """صورة مشاركة 1200×630 مقصوصة من صورة العمل الأصلية."""
    n, focus = s["og"]
    out = f"/assets/share/{s['slug']}.jpg"
    os.makedirs("assets/share", exist_ok=True)
    im = Image.open("." + img_path(s, n)).convert("RGB")
    h = round(im.width * 630 / 1200)
    top = min(max(round(im.height * focus - h / 2), 0), im.height - h)
    im.crop((0, top, im.width, top + h)).resize((1200, 630), Image.LANCZOS).save("." + out, quality=86, optimize=True, progressive=True)
    return out


def figure(s, n, eager):
    w, h = size(img_path(s, n, True))
    alt = f"{s['alts'][n - 1]} من تنسيق فهدة بلانر"
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<figure><a class="shot" href="{img_path(s, n)}"><img src="{img_path(s, n, True)}" alt="{e(alt)}" '
            f'width="{w}" height="{h}" {load} decoding="async"></a><figcaption>{e(s["alts"][n - 1])}</figcaption></figure>')


def head(title, desc, url, image, image_alt, graph):
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#39000F">
<meta name="format-detection" content="telephone=no">
<title>{e(title)}</title>
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="description" content="{e(desc)}">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/favicon.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta property="og:locale" content="ar_SA">
<meta property="og:type" content="website">
<meta property="og:site_name" content="فهدة بلانر">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(image_alt)}">
<meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/pages.css?v={CSS_VERSION}">
{ld({"@context": "https://schema.org", "@graph": graph})}
</head>
<body>
<header class="top">
  <a class="brand" href="/" aria-label="فهدة بلانر، الصفحة الرئيسية"><span class="em" aria-hidden="true"></span><span class="wm" role="img" aria-label="فهدة بلانر FAHDAH PLANNER"></span></a>
  <a class="hbtn" href="{WA}" target="_blank" rel="noopener">احجز</a>
</header>
<main>
"""


def crumbs(items):
    links = [f'<a href="{u}">{e(t)}</a>' for t, u in items[:-1]] + [f'<span aria-current="page">{e(items[-1][0])}</span>']
    return '<nav class="crumbs" aria-label="مسار الصفحة">' + '<i aria-hidden="true"></i>'.join(links) + "</nav>"


def crumbs_ld(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": t, "item": SITE + u} for i, (t, u) in enumerate(items)]}


def image_ld(s, n):
    w, h = size(img_path(s, n))
    return {"@type": "ImageObject", "contentUrl": SITE + img_path(s, n), "width": w, "height": h,
            "caption": f"{s['alts'][n - 1]} من تنسيق فهدة بلانر", "creditText": "فهدة بلانر",
            "creator": {"@id": SITE + "/#business"}, "copyrightNotice": "© مؤسسة فهدة بلانر للحفلات والمناسبات"}


def business():
    """تعريف مختصر، والتعريف الكامل في الصفحة الرئيسية بنفس @id."""
    return {"@type": "LocalBusiness", "@id": SITE + "/#business", "name": "فهدة بلانر", "alternateName": ALT_NAMES,
            "url": SITE + "/", "image": SITE + "/assets/logo-square.png", "telephone": "+966531307477",
            "address": {"@type": "PostalAddress", "addressLocality": "بريدة", "addressRegion": "القصيم", "addressCountry": "SA"}}


def foot(current):
    links = "".join(f'<a href="/{s["slug"]}/">{e(s["name"])}</a>' for s in SERVICES if s["slug"] != current)
    if current != "occasions":
        links += '<a href="/occasions/">مناسباتك</a>'
    if current != "gallery":
        links += '<a href="/gallery/">معرض أعمالنا</a>'
    if current != "about":
        links += '<a href="/about/">عن فهدة بلانر</a>'
    return f"""</main>
<footer class="foot">
  <nav class="more" aria-label="خدمات فهدة بلانر">{links}</nav>
  <p><a href="/">فهدة بلانر للحفلات والمناسبات</a></p>
  <p class="sm">بريدة، ونغطي محافظات القصيم</p>
</footer>
</body>
</html>
"""


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def service_page(s):
    url = f"{SITE}/{s['slug']}/"
    trail = [("فهدة بلانر", "/"), ("معرض أعمالنا", "/gallery/"), (s["name"], f"/{s['slug']}/")]
    share = share_image(s)
    count = len(s["alts"])
    graph = [
        {"@type": "WebPage", "@id": url, "url": url, "name": s["title"], "description": s["desc"], "inLanguage": "ar",
         "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": url + "#service"},
         "primaryImageOfPage": {"@type": "ImageObject", "contentUrl": SITE + share, "width": 1200, "height": 630}},
        {"@type": "Service", "@id": url + "#service", "name": s["h1"], "description": s["intro"], "url": url,
         "image": SITE + share, "provider": {"@id": SITE + "/#business"},
         "areaServed": {"@type": "AdministrativeArea", "name": "منطقة القصيم"}},
        business(), crumbs_ld(trail)] + [image_ld(s, n) for n in range(1, count + 1)]
    items = "".join(f"<li>{e(i)}</li>" for i in s["items"])
    shots = "\n".join(figure(s, n, n == 1) for n in range(1, count + 1))
    ask = wa_link(f"السلام عليكم، أرغب بالاستفسار عن {s['h1']}")
    write(f"{s['slug']}/index.html", head(s["title"], s["desc"], url, share, s["alts"][s["og"][0] - 1], graph) + f"""{crumbs(trail)}
<section class="intro">
  <div>
    <h1>{e(s['h1'])}</h1>
    <p class="lead">{e(s['intro'])}</p>
    <div class="acts"><a class="btn" href="{ask}" target="_blank" rel="noopener">احجز عبر واتساب</a><a class="btn ghost" href="/services.pdf" target="_blank" rel="noopener">الأسعار وقائمة خدماتنا</a></div>
  </div>
  <div class="inc">
    <h2>{e(s.get('inc', 'يشمل التنسيق'))}</h2>
    <ul>{items}</ul>
    <p>{e(s['note'])}</p>
  </div>
</section>
<section class="shots" aria-label="صور {e(s['name'])}">
{shots}
</section>
""" + foot(s["slug"]))


def gallery_page():
    url = f"{SITE}/gallery/"
    title = "معرض أعمال فهدة بلانر | صور تنسيق حفلات ومناسبات في بريدة"
    desc = "صور حقيقية من أعمال فهدة بلانر Fahdah Planner في بريدة والقصيم: مداخل استقبال، طاولات ضيافة وخدمة، طاولة المنتصف، مضيفات، وستاندات أسماء."
    trail = [("فهدة بلانر", "/"), ("معرض أعمالنا", "/gallery/")]
    share = f"/assets/share/{SERVICES[1]['slug']}.jpg"
    graph = [
        {"@type": "CollectionPage", "@id": url, "url": url, "name": title, "description": desc, "inLanguage": "ar",
         "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#business"},
         "primaryImageOfPage": {"@type": "ImageObject", "contentUrl": SITE + share, "width": 1200, "height": 630}},
        {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": s["h1"], "url": f"{SITE}/{s['slug']}/"} for i, s in enumerate(SERVICES)]},
        business(), crumbs_ld(trail)]
    parts = []
    for i, s in enumerate(SERVICES):
        picks = [s["og"][0]] + [n for n in range(1, len(s["alts"]) + 1) if n != s["og"][0]]
        shots = "\n".join(figure(s, n, i == 0 and k == 0) for k, n in enumerate(picks[:4]))
        parts.append(f"""<section class="sec">
  <div class="sh"><h2><a href="/{s['slug']}/">{e(s['h1'])}</a></h2><a class="all" href="/{s['slug']}/" aria-label="كل صور {e(s['name'])}">كل الصور</a></div>
  <p class="lead">{e(s['intro'])}</p>
  <div class="shots">
{shots}
  </div>
</section>""")
    write("gallery/index.html", head(title, desc, url, share, "طاولة ضيافة من تنسيق فهدة بلانر", graph) + crumbs(trail) + """
<section class="intro one">
  <div>
    <h1>معرض أعمال فهدة بلانر</h1>
    <p class="lead">صور من تنسيقاتنا للحفلات والمناسبات في بريدة ومحافظات القصيم.</p>
  </div>
</section>
""" + "\n".join(parts) + "\n" + foot("gallery"))


def occasions_page():
    url = f"{SITE}/occasions/"
    title = "تنسيق حفلات وزواجات ومناسبات في بريدة والقصيم | فهدة بلانر"
    desc = "فهدة بلانر لتنسيق وتنظيم المناسبات في بريدة والقصيم: زواجات مختصرة، شبكة وملكة، حفلات تخرج، استقبال مواليد وأعياد. شاهد صور أعمالنا واحجز عبر واتساب."
    trail = [("فهدة بلانر", "/"), ("مناسباتك", "/occasions/")]
    by_slug = {s["slug"]: s for s in SERVICES}
    share = "/assets/share/hospitality-table.jpg"
    graph = [
        {"@type": "WebPage", "@id": url, "url": url, "name": title, "description": desc, "inLanguage": "ar",
         "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#business"},
         "primaryImageOfPage": {"@type": "ImageObject", "contentUrl": SITE + share, "width": 1200, "height": 630}},
        business(), crumbs_ld(trail)] + [image_ld(by_slug[k], n) for _, _, pics in OCCASIONS for k, n in pics]
    parts = []
    for i, (name, text, pics) in enumerate(OCCASIONS):
        shots = "\n".join(figure(by_slug[k], n, i == 0 and j == 0) for j, (k, n) in enumerate(pics))
        parts.append(f"""<section class="oc">
  <div><h2>{e(name)}</h2><p class="lead">{e(text)}</p>
  <a class="all" href="{wa_link(f'السلام عليكم، أرغب بالاستفسار عن تنسيق {name}')}" target="_blank" rel="noopener" aria-label="استفسر عن {e(name)} عبر واتساب">استفسر عبر واتساب</a></div>
  <div class="shots two">
{shots}
  </div>
</section>""")
    qs = "".join(f"<div><dt>{e(q)}</dt><dd>{e(a)}</dd></div>" for q, a in QUESTIONS)
    write("occasions/index.html", head(title, desc, url, share, "طاولة ضيافة من تنسيق فهدة بلانر", graph) + crumbs(trail) + """
<section class="intro one">
  <div>
    <h1>تنسيق الحفلات والمناسبات في بريدة والقصيم</h1>
    <p class="lead">من الزواجات المختصرة والملكة إلى التخرج واستقبال المواليد، ننسّق مناسبتك كاملة ونتولى التجهيز والتنفيذ.</p>
    <div class="acts"><a class="btn" href="/gallery/">شاهد أعمالنا</a><a class="btn ghost" href="/services.pdf" target="_blank" rel="noopener">الأسعار وقائمة خدماتنا</a></div>
  </div>
</section>
""" + "\n".join(parts) + f"""
<section class="qa"><h2>أسئلة متكررة</h2><dl>{qs}</dl></section>
""" + foot("occasions"))


ABOUT = [
    ("هل فهده بلانر هي نفسها فهدة بلانر؟", "نعم. اسمنا الرسمي «فهدة بلانر» بالتاء المربوطة، ويكتبه البعض «فهده بلانر» بالهاء، وبالإنجليزية Fahdah Planner. كلها مؤسسة واحدة."),
    ("أين تقع فهدة بلانر؟", "في مدينة بريدة بمنطقة القصيم، ونصل إلى عنيزة والرس والبكيرية وبقية محافظات القصيم."),
    ("ما الذي تقدمه فهدة بلانر؟", "تنسيق مداخل الاستقبال، وطاولات الضيافة والخدمة، وطاولة المنتصف، وستاندات الأسماء، والمضيفات وباقات الضيافة."),
    ("كيف أتواصل مع فهدة بلانر؟", "عبر واتساب على الرقم 0531307477، على مدار الساعة."),
]
ACCOUNTS = [("إنستقرام", "https://www.instagram.com/fahdah.planner"), ("تيك توك", "https://www.tiktok.com/@fahdah.planner"),
            ("سناب شات", "https://www.snapchat.com/add/fahdah.planner"), ("إكس", "https://x.com/fahdah_planner")]


def about_page():
    url = f"{SITE}/about/"
    title = "عن فهدة بلانر (فهده بلانر) | تنسيق مناسبات في بريدة"
    desc = "فهدة بلانر، ويكتبها البعض فهده بلانر، مؤسسة لتنسيق الحفلات والمناسبات في بريدة والقصيم. تعرّف علينا وعلى حساباتنا الرسمية وطريقة الحجز."
    trail = [("فهدة بلانر", "/"), ("عن فهدة بلانر", "/about/")]
    by_slug = {s["slug"]: s for s in SERVICES}
    graph = [
        {"@type": "AboutPage", "@id": url, "url": url, "name": title, "description": desc, "inLanguage": "ar",
         "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#business"}, "mainEntity": {"@id": SITE + "/#business"},
         "primaryImageOfPage": {"@type": "ImageObject", "contentUrl": SITE + "/assets/share.jpg", "width": 1200, "height": 630}},
        business(), crumbs_ld(trail)]
    pics = [("hospitality-table", 7), ("reception", 7), ("hostesses", 6), ("name-stand", 11)]
    shots = "\n".join(figure(by_slug[k], n, i == 0) for i, (k, n) in enumerate(pics))
    qs = "".join(f"<div><dt>{e(q)}</dt><dd>{e(a)}</dd></div>" for q, a in ABOUT)
    acc = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{e(n)}</a></li>' for n, u in ACCOUNTS)
    write("about/index.html", head(title, desc, url, "/assets/share.jpg", "شعار فهدة بلانر FAHDAH PLANNER", graph) + crumbs(trail) + f"""
<section class="intro">
  <div>
    <h1>عن فهدة بلانر</h1>
    <p class="lead">فهدة بلانر مؤسسة لتنسيق الحفلات والمناسبات في بريدة والقصيم، نتولى تفاصيل مناسبتك من التخطيط والتنسيق إلى التجهيز والتنفيذ.</p>
    <div class="acts"><a class="btn" href="{wa_link('السلام عليكم، أرغب بالاستفسار عن خدمات فهدة بلانر')}" target="_blank" rel="noopener">تواصل عبر واتساب</a><a class="btn ghost" href="/gallery/">شاهد أعمالنا</a></div>
  </div>
  <div class="inc">
    <h2>حساباتنا الرسمية</h2>
    <ul class="acc">{acc}</ul>
    <p>الاسم النظامي: مؤسسة فهدة بلانر للحفلات والمناسبات، سجل تجاري <span dir="ltr">7055584366</span>.</p>
  </div>
</section>
<section class="shots" aria-label="من أعمال فهدة بلانر">
{shots}
</section>
<section class="qa ab"><h2>أسئلة عن فهدة بلانر</h2><dl>{qs}</dl></section>
""" + foot("about"))


def sitemap():
    def entry(path, images=()):
        pics = "".join(f"<image:image><image:loc>{SITE}{p}</image:loc></image:image>" for p in images)
        return f"  <url><loc>{SITE}{path}</loc><lastmod>{TODAY}</lastmod>{pics}</url>"
    rows = [entry("/", ["/assets/logo-square.png", "/assets/share.jpg"] + [f"/assets/share/{s['slug']}.jpg" for s in SERVICES]),
            entry("/about/"), entry("/gallery/"), entry("/occasions/")]
    rows += [entry(f"/{s['slug']}/", [img_path(s, n) for n in range(1, len(s["alts"]) + 1)]) for s in SERVICES]
    rows += [entry("/careers/"), entry("/services.pdf")]
    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "\n".join(rows) + "\n</urlset>\n")


if __name__ == "__main__":
    for s in SERVICES:
        files = [f for f in os.listdir(f"assets/gallery/{s['dir']}") if f.endswith("-t.webp")]
        assert len(files) == len(s["alts"]), f"{s['slug']}: {len(files)} صورة و{len(s['alts'])} وصفًا"
        service_page(s)
    gallery_page()
    occasions_page()
    about_page()
    sitemap()
    print("تم بناء", len(SERVICES) + 3, "صفحات وخريطة الموقع")
