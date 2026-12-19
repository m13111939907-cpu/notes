import com.zerankang.config.Xml_tool;
import com.zerankang.ioc.User;
import org.junit.jupiter.api.Test;
import org.springframework.context.annotation.AnnotationConfigApplicationContext;
import org.springframework.context.support.ClassPathXmlApplicationContext;

public class XmlTest {

    @Test
    public void testGetBean(){
        AnnotationConfigApplicationContext annotationConfigApplicationContext = new AnnotationConfigApplicationContext(Xml_tool.class);
        User one = annotationConfigApplicationContext.getBean("one",User.class);
        one.run();
    }
}
