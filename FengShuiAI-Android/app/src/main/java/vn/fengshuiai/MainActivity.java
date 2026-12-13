package vn.fengshuiai;

import android.Manifest;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.hardware.*;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.ViewGroup;
import android.widget.*;
import androidx.activity.ComponentActivity;
import androidx.activity.result.ActivityResultLauncher;
import androidx.activity.result.contract.ActivityResultContracts;
import androidx.camera.core.*;
import androidx.camera.lifecycle.ProcessCameraProvider;
import androidx.camera.view.PreviewView;
import androidx.core.content.ContextCompat;
import java.io.OutputStream;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public final class MainActivity extends ComponentActivity implements SensorEventListener {
    private final ExecutorService executor=Executors.newSingleThreadExecutor();
    private SensorManager sensors;
    private Sensor rotation;
    private PreviewView preview;
    private TextView bearingView, lightView, savedView, resultView, status;
    private EditText room, manual, manualError;
    private Spinner blocked, glare, opposed;
    private ProcessCameraProvider provider;
    private double heading=Double.NaN, error=Double.NaN, locked=Double.NaN, lockedError=Double.NaN;
    private double frameMean=Double.NaN;
    private long headingAt=0, frameAt=0;
    private int sensorAccuracy=SensorManager.SENSOR_STATUS_UNRELIABLE;
    private String source="", lastReport="";
    private String pendingExport="";
    private boolean started=false, foreground=false;
    private long lastFrameProcessed=0;
    private final ActivityResultLauncher<String> permission=registerForActivityResult(new ActivityResultContracts.RequestPermission(), ok -> {
        if(ok) startCamera(); else status.setText("Không có quyền camera. Vẫn có thể nhập khảo sát thủ công.");
    });
    private final ActivityResultLauncher<String> export=registerForActivityResult(new ActivityResultContracts.CreateDocument("text/plain"), uri -> {
        if(uri==null) return;
        try(OutputStream out=getContentResolver().openOutputStream(uri,"w")){
            if(out==null) throw new java.io.IOException("No output");
            out.write(pendingExport.getBytes(StandardCharsets.UTF_8));
            status.setText("Đã xuất phiếu theo yêu cầu.");
        }catch(Exception e){status.setText("Không xuất được phiếu: "+e.getClass().getSimpleName());}
    });
    @Override public void onCreate(Bundle b){
        super.onCreate(b);
        sensors=(SensorManager)getSystemService(SENSOR_SERVICE);
        rotation=sensors==null?null:sensors.getDefaultSensor(Sensor.TYPE_ROTATION_VECTOR);
        ScrollView scroll=new ScrollView(this);
        LinearLayout form=new LinearLayout(this);form.setOrientation(LinearLayout.VERTICAL);
        form.setPadding(dp(18),dp(16),dp(18),dp(18));form.setBackgroundColor(Color.rgb(17,31,26));
        scroll.setBackgroundColor(Color.rgb(17,31,26));
        scroll.addView(form);
        scroll.setOnApplyWindowInsetsListener((v,insets)->{v.setPadding(insets.getSystemWindowInsetLeft(),insets.getSystemWindowInsetTop(),insets.getSystemWindowInsetRight(),insets.getSystemWindowInsetBottom());return insets;});
        setContentView(scroll);
        addText(form,"FENG SHUI AI",26,0xffddbd75);
        addText(form,"Khảo sát kiến trúc • offline • V0.1",14,0xffd7e3d9);
        status=addText(form,"Chưa bật camera. Ảnh không lưu và không gửi mạng.",14,Color.WHITE);
        preview=new PreviewView(this);preview.setScaleType(PreviewView.ScaleType.FIT_CENTER);
        form.addView(preview,new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT,dp(290)));
        button(form,"Bật camera",()->{
            if(ContextCompat.checkSelfPermission(this,Manifest.permission.CAMERA)==PackageManager.PERMISSION_GRANTED) startCamera();
            else permission.launch(Manifest.permission.CAMERA);
        });
        bearingView=addText(form,"Hướng camera: chưa có dữ liệu.",18,0xffddbd75);
        lightView=addText(form,"Khung hình: chưa có dữ liệu.",14,Color.WHITE);
        addText(form,"Đứng tại vị trí cần đo, hướng camera sau từ trong ra ngoài theo phương vuông góc mặt cửa. Tránh kim loại, giữ máy gần ngang. Hướng là Bắc từ.",14,0xffd7e3d9);
        button(form,"Xác nhận hướng đang đo",this::lockHeading);
        manual=edit(form,"Hoặc nhập hướng Bắc từ (0–360°)",true);
        manualError=edit(form,"Sai số đo ngoài (độ, có thể bỏ trống)",true);
        button(form,"Xác nhận hướng nhập tay",this::lockManual);
        savedView=addText(form,"Chưa xác nhận hướng.",14,0xffddbd75);
        room=edit(form,"Tên khu vực / phòng",false);
        blocked=question(form,"Lối đi có vật cản?");
        glare=question(form,"Có hiện tượng chói gây khó chịu?");
        opposed=question(form,"Có hai cửa đối diện nhau?");
        button(form,"Lập phiếu khảo sát",()->{
            String area=room.getText().toString().trim();
            double l=SystemClock.elapsedRealtime()-frameAt<=2000?frameMean:Double.NaN;
            lastReport=Survey.report(area.isEmpty()?"Chưa đặt tên":area,locked,lockedError,source,l,blocked.getSelectedItemPosition(),glare.getSelectedItemPosition(),opposed.getSelectedItemPosition());
            resultView.setText(lastReport);
        });
        button(form,"Xuất phiếu TXT",()->{if(lastReport.isEmpty()) status.setText("Hãy lập phiếu trước khi xuất.");else{pendingExport=lastReport;export.launch("FengShui-survey.txt");}});
        button(form,"Xóa khảo sát",()->{
            room.setText("");manual.setText("");manualError.setText("");locked=lockedError=Double.NaN;source="";
            blocked.setSelection(0);glare.setSelection(0);opposed.setSelection(0);
            savedView.setText("Chưa xác nhận hướng.");lastReport="";pendingExport="";resultView.setText("");
        });
        resultView=addText(form,"",15,Color.WHITE);resultView.setTextIsSelectable(true);
        if(rotation==null) bearingView.setText("Thiết bị thiếu cảm biến hướng; dùng nhập tay.");
    }
    private int dp(int d){return Math.round(d*getResources().getDisplayMetrics().density);}
    private TextView addText(LinearLayout p,String s,int size,int color){TextView t=new TextView(this);t.setText(s);t.setTextSize(size);t.setTextColor(color);t.setPadding(0,dp(6),0,dp(6));p.addView(t);return t;}
    private void button(LinearLayout p,String label,Runnable f){Button b=new Button(this);b.setText(label);b.setOnClickListener(v->f.run());p.addView(b);}
    private EditText edit(LinearLayout p,String hint,boolean numeric){EditText e=new EditText(this);e.setSingleLine(true);e.setHint(hint);e.setTextColor(Color.WHITE);e.setHintTextColor(0xffb1c2b5);if(numeric)e.setInputType(android.text.InputType.TYPE_CLASS_NUMBER|android.text.InputType.TYPE_NUMBER_FLAG_DECIMAL);p.addView(e);return e;}
    private Spinner question(LinearLayout p,String q){addText(p,q,15,Color.WHITE);Spinner s=new Spinner(this);ArrayAdapter<String>a=new ArrayAdapter<>(this,android.R.layout.simple_spinner_item,new String[]{"Chưa xác nhận","Có","Không"});a.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);s.setAdapter(a);p.addView(s);return s;}
    @Override protected void onResume(){super.onResume();foreground=true;if(rotation!=null)sensors.registerListener(this,rotation,SensorManager.SENSOR_DELAY_UI);}
    @Override protected void onPause(){foreground=false;if(sensors!=null)sensors.unregisterListener(this);heading=frameMean=error=Double.NaN;headingAt=frameAt=0;sensorAccuracy=SensorManager.SENSOR_STATUS_UNRELIABLE;super.onPause();}
    @Override protected void onDestroy(){if(provider!=null)provider.unbindAll();executor.shutdown();super.onDestroy();}
    @Override public void onAccuracyChanged(Sensor s,int a){sensorAccuracy=a;}
    @Override public void onSensorChanged(SensorEvent event){
        if(!foreground)return;
        float[] r=new float[9];SensorManager.getRotationMatrixFromVector(r,event.values);
        heading=Survey.cameraHeading(r);sensorAccuracy=event.accuracy;
        error=event.values.length>=5&&event.values[4]>=0?Math.toDegrees(event.values[4]):Double.NaN;
        headingAt=SystemClock.elapsedRealtime();
        if(!Double.isFinite(heading)||sensorAccuracy<SensorManager.SENSOR_STATUS_ACCURACY_MEDIUM){
            bearingView.setText("Hướng chưa tin cậy: giữ máy gần ngang, hiệu chuẩn la bàn.");return;
        }
        bearingView.setText(String.format(Locale.ROOT,"%.1f° • Bắc từ | %s",heading,Double.isFinite(error)?String.format(Locale.ROOT,"sai số %.1f°",error):"chưa biết sai số"));
    }
    private void lockHeading(){
        if(!Double.isFinite(heading)||SystemClock.elapsedRealtime()-headingAt>1500||sensorAccuracy<SensorManager.SENSOR_STATUS_ACCURACY_MEDIUM){status.setText("Không thể chốt hướng: cảm biến yếu hoặc dữ liệu cũ.");return;}
        locked=heading;lockedError=error;source="cảm biến";showLocked();
    }
    private void lockManual(){
        try{double h=Double.parseDouble(manual.getText().toString().trim());String e=manualError.getText().toString().trim();double u=e.isEmpty()?Double.NaN:Double.parseDouble(e);
            if(!Double.isFinite(h)||h<0||h>360||(!e.isEmpty()&&(!Double.isFinite(u)||u<0||u>180)))throw new IllegalArgumentException();
            locked=Survey.normalize(h);lockedError=u;source="người dùng nhập";showLocked();
        }catch(Exception e){status.setText("Hướng phải trong 0–360°, sai số 0–180° hoặc bỏ trống.");}
    }
    private void showLocked(){savedView.setText(String.format(Locale.ROOT,"Đã xác nhận %.1f° • %s • %s",locked,source,Survey.traditionalHeading(locked,lockedError)));}
    private void startCamera(){
        if(started)return;started=true;
        com.google.common.util.concurrent.ListenableFuture<ProcessCameraProvider> future=ProcessCameraProvider.getInstance(this);
        future.addListener(()->{
            if(isDestroyed())return;
            try{
                provider=future.get();
                Preview p=new Preview.Builder().build();p.setSurfaceProvider(preview.getSurfaceProvider());
                ImageAnalysis a=new ImageAnalysis.Builder().setBackpressureStrategy(ImageAnalysis.STRATEGY_KEEP_ONLY_LATEST).build();
                a.setAnalyzer(executor,this::analyze);
                provider.unbindAll();provider.bindToLifecycle(this,CameraSelector.DEFAULT_BACK_CAMERA,p,a);
                status.setText("Camera đang khảo sát; không lưu khung hình.");
            }catch(Exception e){started=false;status.setText("Camera không khả dụng; dùng khảo sát thủ công.");}
        },ContextCompat.getMainExecutor(this));
    }
    private void analyze(ImageProxy img){
        try{
            long now=SystemClock.elapsedRealtime();if(now-lastFrameProcessed<500)return;lastFrameProcessed=now;
            ImageProxy.PlaneProxy[] ps=img.getPlanes();if(ps.length==0)return;
            ImageProxy.PlaneProxy p=ps[0];ByteBuffer buf=p.getBuffer();int base=buf.position(),limit=buf.limit();
            long total=0,count=0;
            android.graphics.Rect crop=img.getCropRect();
            for(int y=crop.top;y<crop.bottom;y+=8)for(int x=crop.left;x<crop.right;x+=8){
                long i=(long)base+(long)y*p.getRowStride()+(long)x*p.getPixelStride();
                if(i>=base&&i<limit){total+=buf.get((int)i)&255;count++;}
            }
            if(count==0)return;
            double value=(double)total/count;
            runOnUiThread(()->{if(!foreground||isDestroyed())return;frameMean=value;frameAt=now;lightView.setText(String.format(Locale.ROOT,"Y trung bình %.0f/255 • %s",value,Survey.frameLight(value)));});
        }finally{img.close();}
    }
}
