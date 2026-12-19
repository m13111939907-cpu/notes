package com.zerankang.aop;

import org.aspectj.lang.annotation.After;
import org.aspectj.lang.annotation.Aspect;
import org.aspectj.lang.annotation.Before;
import org.aspectj.lang.annotation.Pointcut;
import org.springframework.stereotype.Component;

@Aspect
@Component
public class AopMethod {

    // 1. 先定义切点
    @Pointcut("execution(* com.zerankang..*.*(..))")
    public void pointcut(){}  // 注意：是 pointcut 不是 poincut！

    // 2. @Before 必须写在方法上面！
    @Before("pointcut()")  // 引用切点
    public void beforeMethod() {
        // 这里写你要执行的逻辑
        System.out.println("【前置通知】方法执行前……");
    }
    @After("pointcut()")
    public void afterMathod(){
        System.out.println("【后置通知】方法执行后……");
    }
}