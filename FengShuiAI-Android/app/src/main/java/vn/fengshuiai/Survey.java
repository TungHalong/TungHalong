package vn.fengshuiai;

import java.util.Locale;

/** Pure Java domain functions. Camera bearing is magnetic, not geographic. */
public final class Survey {
    private Survey() {}
    private static final String[] DIR = {"Bắc","Đông Bắc","Đông","Đông Nam","Nam","Tây Nam","Tây","Tây Bắc"};
    private static final String[] SON = {"Tý","Quý","Sửu","Cấn","Dần","Giáp","Mão","Ất","Thìn","Tốn","Tỵ","Bính","Ngọ","Đinh","Mùi","Khôn","Thân","Canh","Dậu","Tân","Tuất","Càn","Hợi","Nhâm"};
    public static double normalize(double d) {
        if (!Double.isFinite(d)) throw new IllegalArgumentException("Invalid bearing");
        return ((d % 360) + 360) % 360;
    }
    public static String direction(double d) { return DIR[(int)Math.floor((normalize(d)+22.5)/45)%8]; }
    public static String son(double d) { return SON[(int)Math.floor((normalize(d)+7.5)/15)%24]; }
    public static double cameraHeading(float[] r) {
        if (r == null || r.length != 9) return Double.NaN;
        double east = -r[2], north = -r[5];
        if (!Double.isFinite(east) || !Double.isFinite(north) || Math.hypot(east,north)<0.5) return Double.NaN;
        return normalize(Math.toDegrees(Math.atan2(east,north)));
    }
    public static double boundaryDistance(double d, double width) {
        double offset = (normalize(d)+width/2)%width;
        return Math.min(offset,width-offset);
    }
    public static String traditionalHeading(double heading, double uncertainty) {
        if (!Double.isFinite(heading)) return "Chưa ghi nhận hướng.";
        if (!Double.isFinite(uncertainty) || uncertainty<0) return "Chưa biết sai số; không xác định sơn hướng.";
        String dir = boundaryDistance(heading,45)<=uncertainty ? "gần ranh 8 hướng" : direction(heading);
        String sector = boundaryDistance(heading,15)<=uncertainty ? "chưa chốt sơn (gần ranh)" : son(heading);
        return dir + " / " + sector;
    }
    public static String frameLight(double mean) {
        if (!Double.isFinite(mean) || mean<0 || mean>255) return "Chưa có khung hình.";
        if (mean<65) return "Khung hình tương đối tối; kiểm tra ánh sáng thực tế.";
        if (mean>205) return "Khung hình tương đối sáng; kiểm tra chói và phơi sáng.";
        return "Độ sáng khung hình trung bình; không thay thế đo lux.";
    }
    // 0 unknown, 1 yes, 2 no. Unknowns are never treated as negatives.
    public static String observation(int value, String yes, String no) {
        if(value==1) return yes;
        if(value==2) return no;
        return "Chưa xác nhận.";
    }
    public static String report(String room, double bearing, double error, String source, double mean, int blocked, int glare, int opposed) {
        String b = Double.isFinite(bearing) ? String.format(Locale.ROOT,"%.1f° (Bắc từ); nguồn: %s; sai số %s",normalize(bearing),source,Double.isFinite(error)?String.format(Locale.ROOT,"%.1f°",error):"chưa biết") : "Chưa đo.";
        return "FENG SHUI AI • PHIẾU KHẢO SÁT V0.1\nKhu vực: "+room+
          "\nHướng ghi nhận (trục nhìn ra ngoài do người dùng xác nhận): "+b+
          "\n\nA. KIẾN TRÚC / QUAN SÁT\nCamera: "+frameLight(mean)+
          "\nLối đi: "+observation(blocked,"Có vật cản; xem xét dọn lối đi.","Người dùng không ghi nhận vật cản.")+
          "\nChói: "+observation(glare,"Có chói; xem xét rèm hoặc đổi vị trí.","Người dùng không ghi nhận chói.")+
          "\n\nB. PHONG THỦY TRUYỀN THỐNG (THAM KHẢO)\nPhân vùng la bàn: "+traditionalHeading(bearing,error)+
          "\nCửa đối diện cửa: "+observation(opposed,"Theo một số quan niệm Loan đầu, có thể cân nhắc phân vùng bằng nội thất nếu không cản lối thoát.","Người dùng không ghi nhận hai cửa đối diện.")+
          "\nKhông kết luận cát/hung, sức khỏe, tài vận. Chưa tính Bát trạch hoặc Phi tinh. Không thay thế tư vấn kiến trúc, kết cấu hay phòng cháy.";
    }
}
