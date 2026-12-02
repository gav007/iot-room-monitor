import urllib.request
import xml.etree.ElementTree as ET

def get_news():
    url = "https://www.rte.ie/feeds/rss/?index=/news/&limit=100"

    request = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0"}
    )

    data = urllib.request.urlopen(request).read()

    root = ET.fromstring(data)

    articles = root.findall("./channel/item")


    news = []

    for article in articles[0:10]:

        # empty dict
        news_item = {}

        # get title
        title = article.findtext("title")
        news_item["title"]=title
        
        # get link
        link = article.findtext("link")
        news_item["link"]=link


        # get description
        description = article.findtext("description")
        news_item["description"]=description

        # get pubDate
        pubDate = article.findtext("pubDate")
        news_item["pubDate"]=pubDate

        # get guid
        guid = article.findtext("guid")
        news_item["guid"]=guid

        # get category
        category = article.findtext("category")
        news_item["category"]=category

        # get image
        image = article.find("{http://search.yahoo.com/mrss/}content")

        if image is not None:
            news_item["image"] = image.attrib["url"]
        else:
            news_item["image"] = None

        news.append(news_item)



    return news

