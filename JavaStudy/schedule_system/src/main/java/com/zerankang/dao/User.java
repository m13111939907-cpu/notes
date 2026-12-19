package com.zerankang.dao;

import com.zerankang.dao.pojo.UserImpl;

import java.util.List;

public interface User {

    /**
     * 此方法用于添加用户
     * @param username 用户名
     * @param password 用户密码
     * @return 返回受影响的行数
     */
    public int addUser(String username ,String password);

    /**
     * 此方法用于删除用户
     * @param username 需要用户名
     * @param password 需要用户密码
     * @return 返回受影响的行数
     */
    public int deleteUser(String username,String password);

    /**
     * 此方法用于更新用户密码
     * @param username 需要用户名
     * @param password 需要原来用户密码
     * @return 返回的是受影响的行数
     */
    public int updateUser(String username,String password);

    /**
     * 此方法用于统计当前有多少用户
     * @return 返回的是一个用户总数
     */
    public Long selectUserCount();

    /**
     * 此方法用于查询用户的具体信息
     * @param username 需要用户名
     * @return 返回的是一个list集合
     */
    public List<UserImpl> selectUser(String username);

}
