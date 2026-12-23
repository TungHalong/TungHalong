"""Offline research contract. Clinical inference permanently disabled in V1.3."""
import hashlib,json,math
from pathlib import Path
LABELS=('DEMO-pattern-a','DEMO-pattern-b')
def require(ok,msg):
 if not ok:raise ValueError(msg)
def model_status():return {'clinical':'locked','model':'none','research_adapter':'ONNX CPU, synthetic tensors only','notice':'Không tải ảnh bệnh nhân; không đưa tên bệnh hoặc xác suất bệnh.'}
def validate_manifest(m,model):
 require(isinstance(m,dict) and m.get('purpose')=='synthetic_pipeline_only' and m.get('labels')==list(LABELS),'Chỉ mô hình kiểm thử phi lâm sàng')
 require(m.get('input_shape')==[1,3,64,64] and m.get('output_shape')==[1,2],'Sai hợp đồng tensor')
 require(isinstance(m.get('license'),str) and bool(m['license'].strip()) and isinstance(m.get('origin'),str) and bool(m['origin'].strip()),'Thiếu nguồn/quyền')
 p=Path(model);require(p.suffix=='.onnx' and p.is_file() and 0<p.stat().st_size<=100_000_000,'Tệp không hợp lệ')
 require(hashlib.sha256(p.read_bytes()).hexdigest()==m.get('sha256'),'Sai hash mô hình')
 return True
def synthetic_tensor(pattern):
 import numpy as np
 require(pattern in LABELS,'Chỉ mẫu tổng hợp')
 a=np.zeros((1,3,64,64),dtype=np.float32)
 if pattern==LABELS[0]:a[:,:,:,::2]=1
 else:a[:,:,::2,:]=1
 return a
def infer_synthetic(manifest,model,pattern):
 validate_manifest(manifest,model);a=synthetic_tensor(pattern)
 import numpy as np
 import onnxruntime as ort
 # Reject external tensor references and custom ops; parser is an optional dependency.
 import onnx
 graph=onnx.load(str(model),load_external_data=False)
 require(all(t.data_location!=onnx.TensorProto.EXTERNAL for t in graph.graph.initializer),'Không cho phép dữ liệu ONNX bên ngoài')
 require(all(n.domain in ('','ai.onnx') for n in graph.graph.node),'Không cho phép custom ops')
 opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1
 sess=ort.InferenceSession(str(model),sess_options=opts,providers=['CPUExecutionProvider'])
 inputs=sess.get_inputs();outputs=sess.get_outputs()
 require(len(inputs)==len(outputs)==1 and inputs[0].shape==[1,3,64,64] and outputs[0].shape==[1,2],'Sai mô hình')
 v=np.asarray(sess.run([outputs[0].name],{inputs[0].name:a})[0])
 require(v.shape==(1,2) and np.isfinite(v).all(),'Kết quả không hợp lệ')
 return {'synthetic_label':LABELS[int(v.argmax())],'clinical':False}
def quality_metrics(pixels,w,h):
 """Luminance histogram + mean squared adjacent differences; engineering thresholds only."""
 require(type(w)==type(h)==int and 2<=w<=256 and 2<=h<=256,'Sai kích thước')
 require(len(pixels)==w*h and all(type(v) in (float,int) and 0<=v<=255 and math.isfinite(v) for v in pixels),'Sai pixel')
 n=len(pixels);dark=sum(v<20 for v in pixels)/n;bright=sum(v>235 for v in pixels)/n
 edge=sum((pixels[y*w+x]-pixels[y*w+x-1])**2 for y in range(h) for x in range(1,w))/(h*(w-1))
 return {'dark_fraction':dark,'bright_fraction':bright,'edge_metric':edge,'flags':[k for k,v in [('dark',dark>.5),('bright',bright>.5),('low_detail',edge<12)] if v],'clinical':False}
