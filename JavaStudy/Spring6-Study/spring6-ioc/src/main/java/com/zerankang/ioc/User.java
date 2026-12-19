package com.zerankang.ioc;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class User {
    private String name;
    private int age;

    public void run(){
        System.out.println("银狼正在运行代码...");
    }
}

