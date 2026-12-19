package com.zerankang.mapper;

import com.zerankang.pojo.User;

import java.util.List;

public interface UserMapper {

    /**
     * 获取所有用户的信息
     * @return 返回一个list集合
     */
    public List<User> getAllUser();


}
