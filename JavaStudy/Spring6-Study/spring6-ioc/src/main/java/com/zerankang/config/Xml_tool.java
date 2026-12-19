package com.zerankang.config;

import com.alibaba.druid.pool.DruidDataSourceFactory;
import com.zerankang.ioc.User;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.ComponentScan;
import org.springframework.context.annotation.Configuration;

import javax.sql.DataSource;
import java.io.InputStream;
import java.util.Properties;

@Configuration
@ComponentScan(basePackages = "com.zerankang.ioc")
public class Xml_tool {
    @Bean(name = "druidSource")
    public DataSource GetDruid() throws Exception {
        InputStream resourceAsStream = Xml_tool.class.getClassLoader().getResourceAsStream("jdbc.properties");
        Properties properties = new Properties();
        properties.load(resourceAsStream);
        DataSource dataSource = DruidDataSourceFactory.createDataSource(properties);
        return dataSource;
    }
    @Bean(name = "one")
    public User getUser(){
        User user = new User("张三",1);
        return user;
    }
}
