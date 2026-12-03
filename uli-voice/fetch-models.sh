#!/bin/sh
# Downloads Kokoro's model (int8, ~92 MB) and voices (~28 MB) from the kokoro-onnx release. Run before deploying.
set -e
cd "$(dirname "$0")" && mkdir -p models
B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -f models/kokoro-v1.0.int8.onnx ] || curl -fL -o models/kokoro-v1.0.int8.onnx "$B/kokoro-v1.0.int8.onnx"
[ -f models/voices-v1.0.bin ] || curl -fL -o models/voices-v1.0.bin "$B/voices-v1.0.bin"
ls -la models
