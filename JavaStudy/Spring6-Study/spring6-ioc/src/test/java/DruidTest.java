import com.alibaba.druid.pool.DruidDataSource;
import com.alibaba.druid.pool.DruidPooledConnection;
import com.zerankang.config.Xml_tool;
import org.junit.jupiter.api.Test;
import org.springframework.context.ApplicationContext;
import org.springframework.context.annotation.AnnotationConfigApplicationContext;
import org.springframework.context.support.ClassPathXmlApplicationContext;

import javax.sql.DataSource;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;

public class DruidTest {
    @Test
    public void  testDurid() throws SQLException {
        ClassPathXmlApplicationContext classPathXmlApplicationContext = new ClassPathXmlApplicationContext("bean-jdbc.xml");
        DruidDataSource bean = classPathXmlApplicationContext.getBean(DruidDataSource.class);
        DruidPooledConnection connection = bean.getConnection();
        String sql = "select count(1) from sys_user";
        PreparedStatement preparedStatement = connection.prepareStatement(sql);
        ResultSet resultSet = preparedStatement.executeQuery();
        long aLong = 0L;
        if(resultSet.next()){
            aLong = resultSet.getLong(1);
        }
        System.out.println("读取数据库成功,共有"+aLong+"行");
    }
    @Test
    public void testXmlDruid() throws SQLException {
        ApplicationContext context = new AnnotationConfigApplicationContext(Xml_tool.class);
        DataSource druidSource = context.getBean("druidSource", DataSource.class);
        Connection connection = druidSource.getConnection();
        PreparedStatement preparedStatement = connection.prepareStatement("select count(1) from sys_user");
        ResultSet resultSet = preparedStatement.executeQuery();
        if (resultSet.next()){
            long aLong = resultSet.getLong(1);
            System.out.println("共有"+aLong);
        }else System.out.println("失败");
    }
}
