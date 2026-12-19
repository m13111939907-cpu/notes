package com.zerankang;


import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@NoArgsConstructor
@AllArgsConstructor
@Data
public class UserImpl implements User{
    public Integer uId;
    public String username;
    public String userPwd;
}
