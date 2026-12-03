"""Person cut-out (matte) for every frame of a clip, using MODNet (Apache-2.0, onnx).
usage: python tools/matte.py SRC.mp4 OUT_matte.mp4 [PRE_FILTER]   (default: SRC is the sideways phone clip)
Model: https://huggingface.co/Xenova/modnet/resolve/main/onnx/model.onnx -> work/models/modnet.onnx
"""
import sys, subprocess, numpy as np, cv2, onnxruntime as ort
src, out = sys.argv[1], sys.argv[2]
pre = sys.argv[3] if len(sys.argv) > 3 else "transpose=2"      # filter that makes the clip upright 1280x720
W, H = 1280, 720
so = ort.SessionOptions(); so.intra_op_num_threads = 3
sess = ort.InferenceSession("work/models/modnet.onnx", so, providers=["CPUExecutionProvider"])
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", pre, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                        "-c:v", "libx264", "-crf", "8", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
prev = None; n = 0
while True:
    raw = dec.stdout.read(W * H * 3)
    if len(raw) < W * H * 3: break
    im = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
    x = cv2.resize(im, (1024, 576), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32) / 127.5 - 1
    m = np.squeeze(sess.run(None, {"input": x.transpose(2, 0, 1)[None]})[0])
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
    # keep only the biggest blob (drops stray furniture / reflections)
    nb, lab, st, _ = cv2.connectedComponentsWithStats((m > 0.5).astype(np.uint8), 8)
    if nb > 1:
        k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        keep = cv2.dilate((lab == k).astype(np.uint8), np.ones((9, 9), np.uint8))
        m = m * keep
    if prev is not None: m = 0.7 * m + 0.3 * prev   # light temporal smoothing against flicker
    prev = m
    enc.stdin.write((np.clip(m, 0, 1) * 255).astype(np.uint8).tobytes()); n += 1
enc.stdin.close(); enc.wait(); print(out, n, "frames")
