package com.zerankang.dao.pojo;

import com.zerankang.dao.User;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.BeanPropertyRowMapper;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;

import java.util.List;
import java.util.Map;

@Component
public class UserImpl implements User {
    private final JdbcTemplate jdbcTemplate;
    @Autowired
    public UserImpl(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public int addUser(String userName,String userPwd) {
        String sql = "insert into sys_user(username,userPwd) values(?,?)";
        int update = jdbcTemplate.update(sql, userName, userPwd);
        return update;
    }

    @Override
    public int deleteUser(String username, String password) {
        String sql = "delete from sys_user where username = ? and user_pwd = ?";
        int update = jdbcTemplate.update(sql, username, password);
        return update;
    }

    @Override
    public int updateUser(String username, String password) {
        String sql = "update sys_user set user_pwd = ? where username = ?";
        int update = jdbcTemplate.update(sql,username,password);
        return update;
    }

    @Override
    public Long selectUserCount() {
        String sql = "select count(1) from sys_user";
        Long l = jdbcTemplate.queryForObject(sql, Long.class);
        return l;
    }

    @Override
    public List<UserImpl> selectUser(String username) {
        String sql = "select uid, username, user_pwd from sys_user where username = ?";
        return jdbcTemplate.query(sql, new BeanPropertyRowMapper<>(UserImpl.class), username);
    }
}
