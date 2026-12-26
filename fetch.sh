#!/bin/sh
set -eu
mkdir -p data
m=https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/1110a243fdf4706b3f48f1d95db1a4f5529b4d41
fetch(){
 test -f data/"$1" || curl --proto '=https' -fsSL --max-filesize 110000000 --retry 2 "$2" -o data/"$1"
}
fetch model.onnx "$m/onnx/model.onnx"
fetch tokenizer.json "$m/tokenizer.json"
fetch hotpot.parquet https://huggingface.co/datasets/hotpotqa/hotpot_qa/resolve/1908d6afbbead072334abe2965f91bd2709910ab/distractor/validation-00000-of-00001.parquet
fetch scifact.zip https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/scifact.zip
shasum -a 256 -c references/SHA256SUMS
