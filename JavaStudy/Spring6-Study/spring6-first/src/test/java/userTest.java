import com.zerankang.spring6.User;
import org.junit.jupiter.api.Test;
import org.springframework.context.support.ClassPathXmlApplicationContext;

public class userTest {
    /**
     * 此方法用于测试Spring配置文件创建对象特点
     */
    @Test
    public void testAdd(){
        ClassPathXmlApplicationContext app= new ClassPathXmlApplicationContext("bean.xml");
        User user = (User)app.getBean("user");
        Object user1 = app.getBean("user");
        //查看多次创建对象的是否是同一个
        System.out.println("0的地址是："+user);
        System.out.println("1的地址是："+user1);

        user.add();
    }
}
