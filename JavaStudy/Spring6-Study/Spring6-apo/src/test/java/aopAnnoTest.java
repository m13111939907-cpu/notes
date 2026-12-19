import com.zerankang.aop.ConfigAop;
import com.zerankang.aop.Persion;
import com.zerankang.aop.Student;
import org.junit.jupiter.api.Test;
import org.springframework.context.ApplicationContext;
import org.springframework.context.annotation.AnnotationConfigApplicationContext;
import org.springframework.context.support.ClassPathXmlApplicationContext;

public class aopAnnoTest {

    @Test
    public void testAopAnno(){
        AnnotationConfigApplicationContext context = new AnnotationConfigApplicationContext(ConfigAop.class);
        Persion bean = (Persion)context.getBean("student",Persion.class);
        bean.speak();
    }
}
