console.log("[login] login.js loaded");

function NameMatch() {
    var dm = document.getElementById("t01").value;
    var reg = /^[a-zA-Z]{1,19}$/;
    var msg = document.getElementById("msg1");

    if(!reg.test(dm)){
        msg.innerText = "账户格式不正确：请以字母开头，长度 1-19";
        console.log("已阻止");
        return false;
    } else {
        msg.innerText = "ok";
        console.log("未阻止");
        return true;
    }
}

function PasswordMatch() {
    var pm = document.getElementById("t02").value;
    var reg = /^[a-zA-Z]\w*\d$/;
    var msg2 = document.getElementById("msg2");

    if(!reg.test(pm)){
        msg2.innerText = "密码格式不正确：请以字母开头、以数字结尾";
        console.log("已阻止");
        return false;
    } else {
        msg2.innerText = "ok";
        console.log("未阻止");
        return true;
    }
}

function checkform(){
    if(NameMatch() && PasswordMatch()){
        return true; // 验证通过
    } else {
        return false; // 验证失败阻止提交
    }
}