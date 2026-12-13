package vn.fengshuiai;
import org.junit.Test;
import static org.junit.Assert.*;
public class SurveyTest {
 @Test public void wrap(){assertEquals(0,Survey.normalize(360),0);assertEquals(359,Survey.normalize(-1),0);}
 @Test public void eight(){assertEquals("Bắc",Survey.direction(359));assertEquals("Đông Nam",Survey.direction(135));}
 @Test public void twentyFour(){assertEquals("Tý",Survey.son(0));assertEquals("Nhâm",Survey.son(345));assertEquals("Tốn",Survey.son(135));}
 @Test public void boundaries(){assertTrue(Survey.traditionalHeading(7.5,1).contains("chưa chốt"));assertTrue(Survey.traditionalHeading(22.5,1).contains("gần ranh"));assertTrue(Survey.traditionalHeading(0,Double.NaN).contains("Chưa biết sai số"));}
 @Test public void axes(){assertEquals(0,Survey.cameraHeading(new float[]{1,0,0,0,0,-1,0,1,0}),0.01);assertEquals(90,Survey.cameraHeading(new float[]{0,0,-1,1,0,0,0,-1,0}),0.01);assertTrue(Double.isNaN(Survey.cameraHeading(new float[]{1,0,0,0,1,0,0,0,1})));}
 @Test public void unknown(){assertEquals("Chưa xác nhận.",Survey.observation(0,"Có","Không"));assertTrue(Survey.report("Phòng",Double.NaN,Double.NaN,"",Double.NaN,0,0,0).contains("Chưa đo."));}
 @Test public void light(){assertTrue(Survey.frameLight(10).contains("tối"));assertTrue(Survey.frameLight(240).contains("sáng"));assertTrue(Survey.frameLight(Double.NaN).contains("Chưa"));}
 @Test public void badBearing(){try{Survey.normalize(Double.NaN);fail();}catch(IllegalArgumentException expected){}}
}
