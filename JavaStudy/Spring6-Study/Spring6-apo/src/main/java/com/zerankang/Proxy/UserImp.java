package com.zerankang.Proxy;

public class UserImp implements User{
    @Override
    public void login() {
        System.out.println("com.zerankang.Proxy.User logining...");
    }

    @Override
    public void regis() {
        System.out.println("com.zerankang.Proxy.User regising...");
    }
}
