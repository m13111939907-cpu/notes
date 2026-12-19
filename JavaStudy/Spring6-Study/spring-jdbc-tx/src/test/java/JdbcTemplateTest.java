import com.zerankang.UserImpl;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.BeanPropertyRowMapper;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;

import java.util.List;
import java.util.Map;

@SpringJUnitConfig(locations = "classpath:jdbc.xml")
public class JdbcTemplateTest {

    @Autowired
    private JdbcTemplate jdbcTemplate;

    @Test
    public void testAdd() {
        String sql = "insert into sys_user(uid,username,user_pwd) values(null,?,?)";
        String username = "火花花";
        String password = "关注火花喵～关注火花谢谢喵～";
        int update = jdbcTemplate.update(sql,username,password );
        if (update > 0)
            System.out.println("添加成功，受影响共" + update + "行");
        else System.out.println("添加失败");
    }

    @Test
    public void testDelete() {
        String sql = "delete from sys_user where uid =? ";
        int update = jdbcTemplate.update(sql, 3);
        if (update > 0)
            System.out.println("删除成功，受影响共" + update + "行");
        else System.out.println("删除失败");
    }

    @Test
    public void testUpdate() {
        String sql = "update sys_user set username=?,user_pwd=?";
        int update = jdbcTemplate.update(sql, "银狼", "Lv999");
        if (update > 0)
            System.out.println("修改成功，受影响共" + update + "行");
        else System.out.println("修改失败");
    }

    @Test
    public void testSelectCount() {
        String sql = "select count(1) from sys_user";
        List<Long> query = jdbcTemplate.query(sql, (rs, rowNum1) -> {

            long aLong = rs.getLong(1);
            return aLong;
        });
        Long first = query.getFirst();
        System.out.println("共有" + first + "行数据");
    }
    @Test
    public void testSelectAll(){

        String sql = "select uid,username,user_pwd from sys_user";
        List<UserImpl> userList = jdbcTemplate.query(sql, new BeanPropertyRowMapper<>(UserImpl.class));
        System.out.println(userList);
    }
}