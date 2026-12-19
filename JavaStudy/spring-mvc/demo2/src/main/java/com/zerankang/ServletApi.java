package com.zerankang;


import jakarta.servlet.http.HttpServletRequest;
import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.RequestMapping;

@Controller
public class ServletApi {

    @RequestMapping("/servletApi")
    public String testServletApi(HttpServletRequest request){
        request.setAttribute("username","zhangsan");
        return "success";
    }
    @RequestMapping("/")
    public String index(){
        return "head";
    }
}
