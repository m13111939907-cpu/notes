package com.zerankang.aop;

import org.springframework.stereotype.Component;

public class Student implements Persion {
    @Override
    public void speak() {
        System.out.println("she is speaking...");
    }

    @Override
    public void walk() {
        System.out.println("she is walking...");
    }
}
