#目标站点URL：https://finance.yahoo.com/crypto 
#爬取目标站点所有数字货币的数据，请使用API请求，不要用模拟浏览器驱动的方式

#先开F12，选中XHR, 打开上面的目标页面 https://finance.yahoo.com/crypto 找到表格，



#静态页面与动态页面的区别： 
#静态页面可以直接通过html源码获取数据
#动态页面需要通过js渲染才能获取到数据


#请求动态页面，可以用crul模拟发送网络请求，并打印出相应的内容-H表示请求头带的参数
#请求动态页面，可以可以不用带着所有的Header,但是应该有，url，params,timeout
#如果网络拒绝，再逐步添加： header = {"User-Agent": "Mozilla/5.0",
#                                   "Referer":"https://finance.yahoo.com/",
#                                   "Accept": "application/json"}
#Cookie 也不要一开始就复制。只有遇到以下情况才可能需要：
# 必须登录
# 接口需要会话
# 请求需要临时令牌
# 返回 401、403
# 不带 Cookie 时返回空数据

import requests
from urllib.parse import parse_qsl,urlparse

#query 指的是查询字符串，也就是 ? 后面的部分

class Quote:
    def __init__(self) -> None:
        self.symbol = ''
        self.stockPickURL = ''
    def __str__(self) -> str:
        return f'''symbol:{self.symbol},stockPickURL:{self.stockPickURL}'''

url =("https://query1.finance.yahoo.com/v7/finance/quote?fields=regularMarketChangePercent%2CregularMarketTime%2Cregula"
"rMarketChange%2CregularMarketPrice%2CregularMarketVolume&formatted=tru"
"e&imgHeights=50&imgLabels=logoUrl&imgWidths=50&symbols=%5EDJI%2C%5EGSPC%2CAAPL%2C"
"AMZN%2CNVDA%2CBTC-USD%2CXRP-USD%2CDOGE-USD%2CRIVN%2CIREN%2CMSFT%2CSNDK%2CRDDT%2CCOIN"
"%2CMSTR%2CSTRC%2CSYK&enablePrivateCompany=true&overnightPrice=true&lang=en-US&region=US")

params = dict(parse_qsl(urlparse(url).query))

header = {
    'user-agent': 'AppleWebKit/537.36 Chrome/150.0.0.0 Safari/537.36'}
quotes = Quote()
for attempt in range(3):
    response = requests.get(
    url = 'https://query1.finance.yahoo.com/v7/finance/quote',
    params=params,
    headers=header,
    timeout = 10
)

    if response.status_code!=200: 
        response.raise_for_status()
        print('被限流了...')
    else:
        data = response.json()
        quotes.symbol = data['quoteResponse']['result'][0]['symbol']
        quotes.stockPickURL = data['quoteResponse']['result'][1]['stockPickURL']

print(str(quotes))


#一般知识图谱的构建需要隔5-10分钟获取一次数据，用sleep或者异步就行了



