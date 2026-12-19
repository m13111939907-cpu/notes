import com.zerankang.Proxy.ProxyGet;
import com.zerankang.Proxy.User;
import com.zerankang.Proxy.UserImp;
import org.junit.jupiter.api.Test;
import org.springframework.context.ApplicationContext;
import org.springframework.context.support.ClassPathXmlApplicationContext;

public class proxyTest {
    @Test
    public void testProxy(){
        User userImp = new UserImp();
        ProxyGet proxyGet = new ProxyGet();
        User proxy = (User) proxyGet.getProxy(userImp);
        proxy.login();
        proxy.regis();
    }
    @Test
    public void testBeanProxy(){
        ApplicationContext context = new ClassPathXmlApplicationContext("proxy.xml");
        ProxyGet bean =context.getBean(ProxyGet.class);
        User user = new UserImp();
        User proxy =(User) bean.getProxy(user);
        proxy.login();
        proxy.regis();
    }
}
