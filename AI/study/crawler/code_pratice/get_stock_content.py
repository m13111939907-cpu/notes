#爬取一个BBS论坛的股票讨论部分
import requests
from bs4 import BeautifulSoup
from typing import List
import re
import time
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

#这里请求的时候应该改成带重试的session()
#否则会报错ssl.SSLEOFError: [SSL: UNEXPECTED_EOF_WHILE_READING]


#total=3：总共最多重试 3 次
# backoff_factor=1：每次重试之间会等一会儿，间隔逐渐变长
# status_forcelist=[429, 500, 502, 503, 504]：遇到这些状态码时触发重试
session = requests.Session()
retry = Retry(
    total = 3 , 
    backoff_factor = 1,
    status_forcelist = [429, 500, 502, 503, 504]
)
#创建适配器对象，用来重试的驱动
adapter = HTTPAdapter(max_retries = retry)
#给session挂载适配器
session.mount('http://',adapter)
session.mount('https://',adapter)

#目标站点地址：https://www.ptt.cc/bbs/Stock/index.html 需要采集前N页的信息

#信息内容包括： 前N页的帖子列表汇总   前N页的每一个帖子内容信息信息  前N页的每一个帖子的推文信息（可以理解为评论信息）获取

#安装依赖 requests  beautifulsoup4  lxml  httpx  parsel


URL = 'https://www.ptt.cc/bbs/Stock/index.html'

BASEURL = 'https://www.ptt.cc/bbs/Stock/index'
FIRST_N_PAGE = 1
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
}


class NoteContent:
    def __init__(self) -> None:
        self.title = ''
        self.author = ''
        self.publish_date = ''
        self.detail_link = ''

    def __str__(self):
        return f"""
Title: {self.title}
User: {self.author}
Publish Date: {self.publish_date}
Detail Link: {self.detail_link}        
"""



#提取帖子的notecontent 
def parse_note_use_bs(html_context:str) -> NoteContent:
    #初始化一个帖子对象
    note_content = NoteContent()
    soup = BeautifulSoup(html_context,'lxml')
    title_selector_str = 'div.r-ent div.title a'
    author_selector_str = 'div.r-ent div.meta div.author'
    date_selector_str = 'div.r-ent div.meta div.date'
    link_selector_str = 'div.r-ent div.title a'
    #返回第一个元素
    title_tag = soup.select_one(title_selector_str)    
    note_content.title = title_tag.text.strip() if title_tag else ""
    note_content.author = soup.select(author_selector_str)[0].text.strip() if title_tag else ""
    note_content.publish_date = soup.select(date_selector_str)[0].text.strip() if title_tag else ""
    note_content.detail_link = str(soup.select(link_selector_str)[0]['href']) if title_tag else ""
    
    return note_content
    

#解析最新页的页码
def parse_html_use_bs(html_context:str):
    '''
    使用BeautifulSoup提取帖子标题、作者、发布日期,基于css选择器提取
    :param html_context:
    :return:
    '''
    
    #然后初始化一个解析器
    soup = BeautifulSoup(html_context,'lxml')
    #提取标题，用的是select方法： 基于css选择器的，首先层层深入用空格隔开，然后找到最后的标签
    #用标签.class的形式表示具体的标签，如果是用id的话就是#main,ul li 表示ul下所有的li
    #div > p 表示的是div下的直接的子元素
    selector_str = '#action-bar-container > div > div.btn-group.btn-group-paging > a:nth-child(2)'
    last_page_link = str(soup.select(selector_str)[0]['href'])
    print(last_page_link)
    m = re.search(r'index(\d+)',last_page_link)
    try:
        if m:
            last_page_number = int (m.group(1))
            return last_page_number+1
        else : 
          raise ValueError(f"无法解析页码: {last_page_link}")
      
    except ValueError as e : 
        print(e)
    
    

def fetch_bbs_page_list(html_context:str)->List[NoteContent]|None:
    #首先先创建一个空列表用来存储一个个的content
    notes_list: List[NoteContent] = []
    cur_page_number:int|None = parse_html_use_bs(html_context)
    if cur_page_number:
        goal_page_number:int = cur_page_number - FIRST_N_PAGE
    else :
        return None
    
    
    for page in range(cur_page_number,goal_page_number,-1):
        url = f'https://www.ptt.cc/bbs/Stock/index{page}.html'
        response = session.get(url=url,headers =HEADERS,timeout=10)
        html_str = response.text
        soup = BeautifulSoup(html_str,'lxml')
        selector_contents = 'div.r-ent'
        all_note_elements = soup.select(selector_contents)#获取标签对象
        
        for element in all_note_elements:
            # 调用prettify()方法可以获取整个div元素的HTML内容
            note_content = parse_note_use_bs(element.prettify())
            notes_list.append(note_content)
        
    return notes_list

def fetch_bbs_note_detail(note_content: NoteContent)->str|None:
    '''
    这里根据一个帖子对象获取一个帖子的具体内容
    '''
    #首先这里初始化帖子
    
    
    cur_content = NoteContent()
    cur_content.title = note_content.title
    cur_content.author = note_content.author
    cur_content.publish_date = note_content.publish_date
    cur_content.detail_link = note_content.detail_link
    detail: str = ''+str(cur_content)
    
    
    response = session.get("https://www.ptt.cc" + cur_content.detail_link,headers=HEADERS,timeout = 10)
    time.sleep(0.5)
    #通过状态码判断获取成功
    if response.status_code!=200: 
        print(f'获取信息异常,状态码{response.status_code}')
        return None
    print(f'开始获取{cur_content.title}帖子的详细内容...')
    soup = BeautifulSoup(response.text,'lxml')
    push_elements = soup.select('div.push')
    for push in push_elements:
        #只要是 Tag 对象，就都可以继续用 select() 在它内部继续找子元素
        span_elements = push.select('span')
        if len(span_elements)<3:
            continue
        for span in span_elements: 
            detail = detail + span.text.strip()
            detail = detail+ '\t'
        detail = detail + '\n'
    return detail
            
            
def runner_crawler():
    print(f'开始获取前{FIRST_N_PAGE}页的帖子的数据...')
    
    cur_html = requests.get(URL,headers=HEADERS).text
    cur_page_number = parse_html_use_bs(cur_html)
    print(f'最新页为{cur_page_number}页')
    print(f'正在读取帖子列表...')
    all_page_list = fetch_bbs_page_list(cur_html)
    if all_page_list is None :
        return None
    print('获取全部列表完成')
    with open('clawer_stock_data.txt','w',encoding='utf-8') as f:
        for item in all_page_list:
            detail = fetch_bbs_note_detail(item)
            if detail is None :
                continue
            
            f.write(str(detail))
        print('爬去完毕')
    print(f'已存入clawer_stock_data.txt中')
        
if __name__ == '__main__':
    runner_crawler()
