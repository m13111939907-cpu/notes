import java.util.ArrayDeque;
import java.util.Deque;

public class DepthFirstSearch{

}
public void getLoad(int[][] load, int endX, int endY) {

    int m = load.length;//行数
    int n = load[0].length;//列数

    Deque<Location> stack = new ArrayDeque<>();
    boolean[][] visited = new boolean[m][n];//标记已经走过的坐标

    stack.push(new Location(0, 0));//压入初始位置
    visited[0][0] = true;//标记初始位置

    int[][] dirs = {{1,0}, {-1,0}, {0,1}, {0,-1}};//简单的方向选择

    while (!stack.isEmpty()) {//当栈为空的时候就会退出，说明没找到出口

        Location cur = stack.pop();//先弹出

        if (cur.x == endX && cur.y == endY) {//判断是不是出口
            System.out.println("到达出口");
            return;
        }
//如果不是出口就要移动移动
        for (int[] d : dirs) {//妙手回春啊大夫
            int nx = cur.x + d[0];
            int ny = cur.y + d[1];

            if (nx >= 0 && nx < m &&//移动了之后就要判断，判断是不是墙，判断是不是边界
                    ny >= 0 && ny < n &&
                    load[nx][ny] == 0 &&//地图数组中为零的坐标元素是可以走的
                    !visited[nx][ny]) {

                visited[nx][ny] = true;//标记
                stack.push(new Location(nx, ny));//判断成功就压入
            }
        }
    }

    System.out.println("老鼠到不了出口");//退出循环说明走不到出口
}
class Location{
    public int x;
    public int y;
    public Location(){}
    public Location(int x,int y){
        this.x = x;
        this.y = y;
    }
    public static void main(String[]args){}
}
//没有动态规划版的，因为走迷宫有环，动态规划中
void main() {}

