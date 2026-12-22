# run a branch's own tts_ep.py with one CPU thread per process
import sys,runpy,onnxruntime as ort
I=ort.InferenceSession
def S(p,*a,**k):
    so=ort.SessionOptions(); so.intra_op_num_threads=1; k.pop('sess_options',None); k['providers']=['CPUExecutionProvider']; return I(p,sess_options=so,**k)
ort.InferenceSession=S; sys.argv=sys.argv[1:]; runpy.run_path(sys.argv[0],run_name='__main__')
