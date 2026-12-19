#安全校验：
'''流程：
第一次登录的时候正常处理：根据用户名得到整个用户对象，根据hash加密进行密码核对，还要防止时序攻击
然后封装制造jwt.encode()得到token,返回给前端，用户后续后续认证操作的时候，都会在请求头中携带这个token,
后续进行认证的时候，根据拿到的token进行解密jwt.decode()，继续从数据库拿出数据进行核对，
这么做的好处是：用户不用一次次的输入自己的信息，也保证安全性，
后续可以提高性能，用redis缓存用户的信息，不用一次次的查询数据库'''
from datetime import timedelta, datetime, timezone
import jwt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pwdlib import PasswordHash
from pydantic import BaseModel
from typing import Annotated

from response_test.main import get_session

#准备：对 JWT 令牌进行签名的随机密钥，相当于对令牌进行签名标记，如果有人擅自修改了，签名就会不匹配，就不会成功
#生成密钥：命令行：openssl rand -hex 32
SECRET_KEY = '8731beb252bfde46a650791bd5957813f02e9cfa6a395b1ea9962582dad4d033'
ALGORITHM = "HS256"#指定加密的算法algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = 30#生效的时间

#token的接收类型
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: str | None = None

class User(BaseModel):#业务代码中的模型
    username: str|None
    email: str | None = None
    full_name: str | None = None
    disabled: bool | None = None

class UserInDB(User):#从数据库中取出的数据，继承了User,好处是对外可以暴露User类型，对内可以使用UserInDB，保证安全
    hashed_password: str

password_hash = PasswordHash.recommended()#获得一个加密的对象，调用他的方法，verify()核对明文密码和加密密码是否匹配
DUMMY_HASH = password_hash.hash("dummypassword")#加密虚假字符串防止时序攻击

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")#告诉前端去哪里拿到token,面向前端和文档
'''之后拆分多功能模块，便于复用'''
'''核对密码'''

def verify_password(plain_pwd,hashed_pwd):#判断密码是否匹配
    '''
    核对明文密码是否与数据库中的加密密码匹配
    :param plain_pwd:
    :param hashed_pwd:
    :return:
    '''
    return password_hash.verify(plain_pwd,hashed_pwd)

def get_hash_password(plain_pwd):#得到加密过的密码
    '''
    加密密码
    :param plain_pwd:
    :return:
    '''
    return password_hash.hash(plain_pwd)


def get_user(username: str|None) -> UserInDB:#尝试从数据库中获取user对象
    '''
    从数据库中拿出user
    :param username:
    :param session:
    :return:
    '''
    #略user
    session = get_session()
    stmt = None
    db_user = session.execute(stmt)

    return db_user #注意此时的user，还需要验证是否为空，才可以

def authenticate_user(password:str,username):
    '''
    验证这个是否为空，具体有没有这个用户
    :param password:
    :param username:
    :return:
    '''
    db_user = get_user(username)
    if not db_user:
        verify_password(password, DUMMY_HASH)
        return False
    if not verify_password(password, db_user.hashed_password):
        return False
    user = User(username=db_user.username,email=db_user.email,full_name=db_user.full_name,disabled=db_user.disabled)
    return user

#之后创建token：先根据用户信息创建token，三个环节，设置过期时间，设置过期的信息'exp',封装数据到令牌中
#在第一次登录成功的时候要返回给这个用户
def create_access_token(data:dict,expires_delta:timedelta|None = None):
    '''
    创建token
    :param data:
    :param expires_delta:
    :return:
    '''
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta#返回的是一个时间的信息
    #如果没有传入的话，就设置默认值
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})#设置过期信息，会在过期的时候自动弹出
    #最后加密：
    en_jwt_pwd = jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)
    token = Token(access_token=en_jwt_pwd,token_type='bearer')
    return token


#之后每次登录的操作，检查token是否正确，正确就得到这个对象
async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):#oauth2_scheme这个方法是自动获取请求头中token
    '''
    检查token是否正确,正确就得到这个对象
    :param token:
    :return:
    '''
    try:
        payload = jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        username = payload.get('username')
        if username == None:#检查有没有这个数据，防止数据错误
            raise Exception
        token_data = TokenData(username=username)
    except Exception as e:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )
    db_user = get_user(token_data.username)
    #根据这个token的username，找到数据库中的uer
    if db_user == None :#并且做检查
        raise Exception
    user = User(username=db_user.username, email=db_user.email, full_name=db_user.full_name, disabled=db_user.disabled)
    return user

router = APIRouter(prefix='/post_check')


#路径处理方法：首先是第一次登录的是发请求要先去找后端要这个token,
@router.post('/token')#只有经过fastapi管理的函数才会解析Depends中的函数，
# 只要这个函数最终处于 FastAPI 的依赖链里，它就可以使用 Depends
async def response_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()])->Token:
    '''
    第一次登录路径处理返回这个token
    :param form_data:
    :return:
    '''
    user = authenticate_user(form_data.password,form_data.username)
    if user:
        expire_delta = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        en_jwt_pwd = create_access_token({'username':user.username},expire_delta)
        return en_jwt_pwd
    else:
        raise Exception

#接下来是验证每次请求带的token
@router.post('/authenticate_token')
async def check_token(user:Annotated[User,Depends(get_current_user)])->User:
    '''
    之后每次操作进行token安全校验
    :param user:
    :return:
    '''
    return user



