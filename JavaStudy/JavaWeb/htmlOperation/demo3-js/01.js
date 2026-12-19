var add =function(a,b){
    console.log(a+"+"+b+"="+(a+b));
    console.log(typeof a);
}
var sayhello = function(){
    alert("hello js");
}
var obj = {
    name: "bob",
    age : "2",
    eat:function(food){
        console.log(this.name+"吃"+food);
    }
}