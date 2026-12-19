package com.zerankang.dao;

import com.mysql.cj.xdevapi.SessionImpl;
import com.zerankang.dao.pojo.ScheduleImpl;

import java.util.List;

public interface Schedule {

    public int addSchedule(int uid ,String title,String completed);

    public int deleteSchedule(int uid);

    public int updateSchedule(int title);

    public List<ScheduleImpl>  selectSchedule();

    public Long selectScheduleCount();
}
