package com.zerankang;


import com.zerankang.pojo.User;
import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.RequestMapping;

@Controller
public class ParamsTest {

    @RequestMapping("/demo1")
    public String testRequest(User user){
        System.out.println(user);
        return "success";
    }
    @RequestMapping("/")
    public String redictThefirst(){
        return "head";
    }

}
