package com.zerankang.dao.pojo;

import com.zerankang.dao.Schedule;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;

import java.util.List;


@Component
public class ScheduleImpl implements Schedule {
    private final JdbcTemplate jdbcTemplate;

    @Autowired
    public ScheduleImpl(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }


    @Override
    public int addSchedule(int uid, String title, String completed) {
        return 0;
    }

    @Override
    public int deleteSchedule(int uid) {
        return 0;
    }

    @Override
    public int updateSchedule(int title) {
        return 0;
    }

    @Override
    public List<ScheduleImpl> selectSchedule() {
        return List.of();
    }

    @Override
    public Long selectScheduleCount() {
        return 0L;
    }
}
