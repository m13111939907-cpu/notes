from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel

#数据库中的两个用户
fake_users_db = {
    "johndoe": {
        "username": "johndoe",
        "full_name": "John Doe",
        "email": "johndoe@example.com",
        "hashed_password": "fakehashedsecret",
        "disabled": False,
    },
    "alice": {
        "username": "alice",
        "full_name": "Alice Wonderson",
        "email": "alice@example.com",
        "hashed_password": "fakehashedsecret2",
        "disabled": True,
    },
}

app = FastAPI()

#加密密码
def fake_hash_password(password: str):
    return "fakehashed" + password

#自动获取请求头中的令牌
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


class User(BaseModel):
    username: str
    email: str | None = None
    full_name: str | None = None
    disabled: bool | None = None

#数据库中的类，密码是经过加密的
class UserInDB(User):
    hashed_password: str

#得到一个user对象
def get_user(db, username: str):
    if username in db:
        user_dict = db[username]
        return UserInDB(**user_dict)

#破解token，翻译一个对象
def fake_decode_token(token):
    # This doesn't provide any security at all
    # Check the next version
    user = get_user(fake_users_db, token)
    return user

#得到当前的对象
async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):
    user = fake_decode_token(token)
    if not user:#如果对象为空说明没有找到，报错了
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

#如果是有这个这个用户的
async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
):
    if current_user.disabled:#如果没有被禁止登陆
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

#从数据库校验，第一次登录时校验
@app.post("/token")
async def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user_dict = fake_users_db.get(form_data.username)
    if not user_dict:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    user = UserInDB(**user_dict)
    hashed_password = fake_hash_password(form_data.password)
    if not hashed_password == user.hashed_password:
        raise HTTPException(status_code=400, detail="Incorrect username or password")

    return {"access_token": user.username, "token_type": "bearer"}


@app.get("/users/me")
async def read_users_me(
    current_user: Annotated[User, Depends(get_current_active_user)],
):
    return current_user

#其实就是第一次登录的时候先正常从数据库中获取然后校验返回一个token
#然后后面每次登录,前端就拿这个token去发请求校验，
# 后端校验就是先吧这个token解密了，然后还原成一个对象，
# 最后是判断是否为空是否disabled，最后返回


#这里真正实现jwt校验：jwt令牌，和真正加密 哈希密码
#安装包：pyJWT,获取令牌
#安装 pwdlib,只能加密不能解密，推荐的算法是 “Argon2”。
from pwdlib import PasswordHash
password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("dummypassword")
# 创建一个工具函数来哈希用户传入的密码。
#
# 再创建一个工具函数来校验接收的密码是否匹配已存储的哈希。
#
# 再创建一个工具函数来进行身份验证并返回用户。



















