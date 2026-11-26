# -*- coding: utf-8 -*-
"""
RECICLA.AI - Instalador do Modelo v2 treinado no Google Colab
Descompacta recicla_ai_entrega_v2.zip, atualiza assets/models/best.onnx,
salva metricas/graficos em scratch/v2_results/ e valida o ONNX localmente.

Uso:
    python tools/install_trained_model.py --zip caminho/para/recicla_ai_entrega_v2.zip
"""

import os
import sys
import json
import time
import shutil
import zipfile
import argparse


def find_default_zip():
    candidates = [
        "recicla_ai_entrega_v2.zip",
        os.path.join("scratch", "colab_pack", "recicla_ai_entrega_v2.zip"),
        os.path.join(os.path.expanduser("~"), "Downloads", "recicla_ai_entrega_v2.zip"),
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    return None


def main():
    parser = argparse.ArgumentParser(description="Instala o pacote recicla_ai_entrega_v2.zip no projeto.")
    parser.add_argument("--zip", type=str, default="", help="Caminho para recicla_ai_entrega_v2.zip")
    args = parser.parse_args()

    zip_path = args.zip if args.zip else find_default_zip()
    if not zip_path or not os.path.exists(zip_path):
        print("[ERRO] Arquivo 'recicla_ai_entrega_v2.zip' não encontrado.")
        print("Informe o caminho com: python tools/install_trained_model.py --zip C:\\caminho\\recicla_ai_entrega_v2.zip")
        sys.exit(1)

    out_results = os.path.join("scratch", "v2_results")
    os.makedirs(out_results, exist_ok=True)

    print(f"Extraindo {zip_path} para {out_results} ...")
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(out_results)

    src_onnx = os.path.join(out_results, "best.onnx")
    if not os.path.exists(src_onnx):
        print(f"[ERRO] best.onnx não encontrado dentro de {zip_path}")
        sys.exit(1)

    # Backup do modelo antigo v1 (caso ainda não exista backup)
    dst_onnx = os.path.join("assets", "models", "best.onnx")
    backup_onnx = os.path.join("scratch", "best_v1_backup.onnx")
    if os.path.exists(dst_onnx) and not os.path.exists(backup_onnx):
        shutil.copy2(dst_onnx, backup_onnx)
        print(f"[OK] Backup do modelo v1 salvo em: {backup_onnx}")

    shutil.copy2(src_onnx, dst_onnx)
    size_mb = os.path.getsize(dst_onnx) / (1024 * 1024)
    print(f"[OK] Modelo v2 instalado em: {dst_onnx} ({size_mb:.2f} MB)")

    metrics_path = os.path.join(out_results, "metrics_v2.json")
    if os.path.exists(metrics_path):
        with open(metrics_path, "r", encoding="utf-8") as f:
            m = json.load(f)
        print("\n=== Resumo das Métricas v2 (Split Teste Estratificado) ===")
        print(f"  Modelo:        {m.get('model')}")
        print(f"  Resolução:     {m.get('imgsz')}x{m.get('imgsz')}")
        print(f"  Precisão (P):  {m.get('test_precision', 0)*100:.2f}%")
        print(f"  Recall (R):    {m.get('test_recall', 0)*100:.2f}%")
        print(f"  F1-Score:      {m.get('test_f1', 0)*100:.2f}%")
        print(f"  mAP@0.50:      {m.get('test_map50', 0)*100:.2f}%")
        print(f"  mAP@0.50:0.95: {m.get('test_map50_95', 0)*100:.2f}%")
        print(f"  Input shape:   {m.get('onnx_input_shape')}")
        print(f"  Output shape:  {m.get('onnx_output_shape')}")

    # Validação rápida local com ONNX Runtime (se instalado)
    try:
        import numpy as np
        import onnxruntime as ort

        sess = ort.InferenceSession(dst_onnx, providers=["CPUExecutionProvider"])
        inp = sess.get_inputs()[0]
        out = sess.get_outputs()[0]
        shape = [1 if not isinstance(d, int) else d for d in inp.shape]
        dummy = np.random.rand(*shape).astype(np.float32)
        sess.run(None, {inp.name: dummy})
        t0 = time.perf_counter()
        runs = 15
        for _ in range(runs):
            pred = sess.run(None, {inp.name: dummy})[0]
        ms = ((time.perf_counter() - t0) / runs) * 1000.0
        print(f"\n[OK] Validação local ONNX Runtime concluída!")
        print(f"  • Input:  {inp.name} {inp.shape}")
        print(f"  • Output: {out.name} {list(pred.shape)}")
        print(f"  • Latência local (CPU): {ms:.2f} ms ({1000.0/ms:.1f} FPS)")
    except Exception as e:
        print(f"[AVISO] Validação local ONNX Runtime pulada: {e}")


if __name__ == "__main__":
    main()
