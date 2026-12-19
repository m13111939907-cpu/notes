import java.util.Objects;

import static java.util.Objects.hash;

public class firstone {
    public int a;
    public int b;
    public int c;
    //重写equals()
    @Override
    public boolean equals(Object obj) {
        if(obj==this)
            return true;
        if(obj==null)
            return false;
        if(obj.getClass()!=this.getClass())
            return false;
        firstone other = (firstone)obj;
            if(other.a==this.a&&other.b==this.b&&other.c==this.c)
                return true;
            else return false ;
    }
    @Override
    public int hashCode(){
        return Objects.hash(a,b,c);
    }
}
