package com.zerankang.Mapper;

import com.zerankang.pojo.User;

public interface UserMapper {

    /**
     * 用来插入数据的
     * @param username
     * @param user_pwd
     * @return 返回受影响的行数
     */
    public int insertUser(String username,String user_pwd);

    /**
     * 此方法用于删除数据的
     * @param uid
     * @return 返回受影响的行数
     */
    public int deleteUser(int uid);

    /**
     * 用于修改密码的
     * @param uid
     * @param user_pwd
     * @return 返回受影响的行数
     */
    public int updataUser(int uid,String user_pwd);

    /**
     * 查询单个用户
     * @param uid
     * @return。返回用户对象
     */
    public User selectUser(int uid);
}
