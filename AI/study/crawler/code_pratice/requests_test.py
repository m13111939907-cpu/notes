import requests
from bs4 import BeautifulSoup
class NoteContent:
    title: str = ""
    author: str = ""
    publish_date: str = ""
    detail_link: str = ""

    def __str__(self):
        return f"""
Title: {self.title}
User: {self.author}
Publish Date: {self.publish_date}
Detail Link: {self.detail_link}        
"""


html_context = '''
<div class="r-ent">
    <div class="nrec"><span class="hl f3">11</span></div>
    <div class="title">

        <a href="/bbs/Stock/M.1711544298.A.9F8.html">[新聞] 童子賢：用稅收補貼電費非長久之計 應共</a>

    </div>
    <div class="meta">
        <div class="author">addy7533967</div>
        <div class="article-menu">

            <div class="trigger">⋯</div>
            <div class="dropdown">
                <div class="item"><a href="/bbs/Stock/search?q=thread%3A%5B%E6%96%B0%E8%81%9E%5D+%E7%AB%A5%E5%AD%90%E8%B3%A2%EF%BC%9A%E7%94%A8%E7%A8%85%E6%94%B6%E8%A3%9C%E8%B2%BC%E9%9B%BB%E8%B2%BB%E9%9D%9E%E9%95%B7%E4%B9%85%E4%B9%8B%E8%A8%88+%E6%87%89%E5%85%B1">搜尋同標題文章</a></div>

                <div class="item"><a href="/bbs/Stock/search?q=author%3Aaddy7533967">搜尋看板內 addy7533967 的文章</a></div>

            </div>

        </div>
        <div class="date"> 3/27</div>
        <div class="mark"></div>
    </div>
</div>'''

note_content = NoteContent()
#soup = BeautifulSoup(reponse.text, "lxml")这个是创建一个soup对象，用的是高效的lxml解析器
soup = BeautifulSoup(html_context,'lxml')
note_content.title = soup.select('div.r-ent div.title a')[0].text.strip()
note_content.author = soup.select('div.r-ent div.meta div.author')[0].text.strip()
note_content.publish_date = soup.select('div.r-ent div.meta div.date')[0].text.strip()
note_content.detail_link = str(soup.select("div.r-ent div.title a")[0]["href"])
print(note_content)

#获取动态的网页
#思路是： 打开开发者工具找XHR/Fetch ,复制接口地址，用requests 直接请求
#如果是靠javascript渲染出来的，或者接口参数很复杂，就需要用浏览器自动化工具playwright
from playwright.sync_api import sync_playwright
with sync_playwright() as p : 
    browser = p.chromium.launch(headless = True)
    page = browser.new_page()
    page.goto('https://example.com')
    page.wait_for_timeout(2000)
    print(page.content())
    browser.close()

    
