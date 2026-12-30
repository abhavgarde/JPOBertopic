#!/bin/bash
set -eu
mkdir -p private/bert
for file in config.json tokenizer_config.json vocab.txt pytorch_model.bin; do
  if [ ! -s private/bert/$file ]; then
    curl -fLsS --retry 4 "https://huggingface.co/microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract/resolve/d673b8835373c6fa116d6d8006b33d48734e305d/$file" -o private/bert/$file.part
    mv private/bert/$file.part private/bert/$file
  fi
done
