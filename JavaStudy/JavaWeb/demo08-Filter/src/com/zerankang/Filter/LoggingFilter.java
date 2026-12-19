package com.zerankang.Filter;

import com.zerankang.Servlet.FilterServlet;
import jakarta.servlet.*;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.logging.LogRecord;


public class LoggingFilter implements Filter {

    SimpleDateFormat dateFormat = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss");

    @Override
    public void doFilter(ServletRequest servletRequest, ServletResponse servletResponse, FilterChain filterChain) throws IOException, ServletException {
        //请求到达目标资源的代码

        HttpServletRequest request = (HttpServletRequest) servletRequest;
        HttpServletResponse response = (HttpServletResponse) servletResponse;
        String requestURI = request.getRequestURI();
        String beforetime = dateFormat.format(new Date());
        String localAddr = request.getLocalAddr();
        System.out.println("用户"+localAddr+beforetime+"请求了"+requestURI);
        long l = System.currentTimeMillis();
        System.out.println("before the do filter");

        //请求到达目标资源后的放行代码：
        filterChain.doFilter(servletRequest,servletResponse);

        //放行之后
        long l1 = System.currentTimeMillis();
        System.out.println("用户"+"请求完毕"+requestURI+",耗时"+(l1 - l)+"秒");
        System.out.println("after the dofilter running");

    }
}