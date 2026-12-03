"""Speech denoiser (DeepFilterNet3, 48 kHz) used for the voice track.
denoise(x) takes mono float32 at 48 kHz and returns the cleaned voice.
Model: work/models/dfn3/ (from huggingface.co/soniqo/DeepFilterNet3-ONNX, MIT)."""
import numpy as np, os
N, H, NB, NE, NDF, ORDER, LOOK, ALPHA = 960, 480, 481, 32, 96, 5, 2, 0.99
D = os.path.join(os.path.dirname(__file__), "..", "work", "models", "dfn3")

def denoise(x, keep=0.06):
    """keep = share of the original mixed back in, so the room does not sound dead"""
    import onnxruntime as ort
    aux = np.fromfile(os.path.join(D, "deepfilter-auxiliary.bin"), "<f4")
    fwd = aux[:NB * NE].reshape(NB, NE); inv = aux[NB * NE:2 * NB * NE].reshape(NE, NB); win = aux[2 * NB * NE:]
    n = len(x); xp = np.concatenate([np.zeros(H, np.float32), x.astype(np.float32), np.zeros(N + H, np.float32)])
    T = (len(xp) - N) // H + 1
    idx = np.arange(N)[None] + H * np.arange(T)[:, None]
    S = np.fft.rfft(xp[idx] * win, axis=1).astype(np.complex64) / N          # [T, 481]
    # features
    e = 10 * np.log10((np.abs(S) ** 2) @ fwd + 1e-10)
    st = np.linspace(-60, -90, NE).astype(np.float32); fe = np.empty_like(e)
    for t in range(T): st = e[t] * (1 - ALPHA) + st * ALPHA; fe[t] = (e[t] - st) / 40
    c = S[:, :NDF]; su = np.linspace(0.001, 0.0001, NDF).astype(np.float32); fc = np.empty_like(c); a = np.abs(c)
    for t in range(T): su = a[t] * (1 - ALPHA) + su * ALPHA; fc[t] = c[t] / np.sqrt(su)
    sess = ort.InferenceSession(os.path.join(D, "deepfilter.onnx"), providers=["CPUExecutionProvider"])
    mask, co = sess.run(None, {"feat_erb": fe[None, None].astype(np.float32),
                               "feat_spec": np.stack([fc.real, fc.imag])[None].astype(np.float32)})
    out = S * (mask[0, 0] @ inv)
    co = co[0, ..., 0] + 1j * co[0, ..., 1]                                   # [5, T, 96]
    pad = np.concatenate([np.zeros((ORDER - 1 - LOOK, NDF), np.complex64), c, np.zeros((LOOK, NDF), np.complex64)])
    out[:, :NDF] = sum(co[k] * pad[k:k + T] for k in range(ORDER))
    y = np.zeros(len(xp), np.float32); fr = np.fft.irfft(out * N, n=N, axis=1).astype(np.float32) * win
    for t in range(T): y[t * H:t * H + N] += fr[t]
    y = y[H:H + n]
    return y * (1 - keep) + x * keep

if __name__ == "__main__":
    import sys, subprocess
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", "48000", "-f", "f32le", "-"],
                                     capture_output=True).stdout, np.float32)
    y = denoise(a, 0.0)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "-", sys.argv[2]], stdin=subprocess.PIPE)
    p.stdin.write(y.tobytes()); p.stdin.close(); p.wait()
