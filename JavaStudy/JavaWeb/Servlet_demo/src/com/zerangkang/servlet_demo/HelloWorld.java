package com.zerangkang.servlet_demo;

import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.io.PrintWriter;

public class HelloWorld extends HttpServlet {
    @Override
    protected void service(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        String username = req.getParameter("username");//参数名获取参数值
        String result = "YES";
        if(username.equals("zerankang")){
            result = "NO";
        }
        resp.setContentType("text/html");
        PrintWriter writer = resp.getWriter();
        writer.write(result);
    }
}
