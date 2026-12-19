import com.zerankang.Mapper.UserMapper;
import com.zerankang.pojo.User;
import org.apache.ibatis.io.Resources;
import org.apache.ibatis.session.SqlSession;
import org.apache.ibatis.session.SqlSessionFactory;
import org.apache.ibatis.session.SqlSessionFactoryBuilder;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.io.InputStream;

public class curdTest {

    public <T> T packSession(Class<T> clazz) throws IOException {
        SqlSessionFactoryBuilder sqlSessionFactoryBuilder = new SqlSessionFactoryBuilder();
        InputStream is = Resources.getResourceAsStream("mybatis-config.xml");
        SqlSessionFactory build = sqlSessionFactoryBuilder.build(is);
        SqlSession sqlSession = build.openSession(true);
        T mapper = sqlSession.getMapper(clazz);
        return mapper;
    }

    @Test
    public void testQuery() throws IOException {
        UserMapper mapper = packSession(UserMapper.class);
        User user = mapper.selectUser(3);
        System.out.println(user);
    }
    @Test
    public void testInsert() throws IOException {
        UserMapper mapper = packSession(UserMapper.class);
        int i = mapper.insertUser("爻光", "12345678");
        System.out.println("共有"+i+"行数据收到影响");
    }

}
