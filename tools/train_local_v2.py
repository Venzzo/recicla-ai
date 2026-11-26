# -*- coding: utf-8 -*-
"""
RECICLA.AI - Treinamento Local Automatizado v2 (YOLOv8n - 20 ÉPOCAS)
Executa na CPU Oryon (Snapdragon X), exporta para ONNX e instala em assets/models/best.onnx.
"""

import os
import sys

# Corrige incompatibilidade do polars em ARM64 Windows (Snapdragon X)
os.environ["POLARS_SKIP_CPU_CHECK"] = "1"

# Garante saída com flush imediato
sys.stdout.reconfigure(line_buffering=True)

import json
import time
import shutil
import zipfile
import traceback
from datetime import datetime


class DualLogger:
    """Grava logs simultaneamente no console e no arquivo de log."""
    def __init__(self, log_path):
        self.terminal = sys.stdout
        self.log_file = open(log_path, "a", encoding="utf-8")

    def write(self, message):
        self.terminal.write(message)
        self.log_file.write(message)
        self.terminal.flush()
        self.log_file.flush()

    def flush(self):
        self.terminal.flush()
        self.log_file.flush()

    def isatty(self):
        return False


def ensure_dataset(root_dir):
    """Extrai o dataset estratificado se ainda não estiver presente e ajusta data.yaml."""
    zip_path = os.path.join(root_dir, "scratch", "colab_pack", "recicla_ai_dataset_stratified.zip")
    dataset_dir = os.path.join(root_dir, "scratch", "dataset_stratified")
    data_yaml_path = os.path.join(dataset_dir, "data.yaml")

    train_imgs = os.path.join(dataset_dir, "images", "train")
    if not (os.path.exists(dataset_dir) and os.path.exists(train_imgs) and len(os.listdir(train_imgs)) > 100):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Extraindo dataset de {zip_path}...")
        os.makedirs(dataset_dir, exist_ok=True)
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(dataset_dir)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Dataset extraído com sucesso!")

    # Ajusta o data.yaml para ter caminho absoluto normalizado
    norm_dataset_dir = dataset_dir.replace("\\", "/")
    yaml_content = f"""path: {norm_dataset_dir}
train: images/train
val: images/valid
test: images/test

names:
  0: biodegradable
  1: cardboard
  2: glass
  3: metal
  4: paper
  5: plastic
"""
    with open(data_yaml_path, "w", encoding="utf-8") as f:
        f.write(yaml_content)

    print(f"[{datetime.now().strftime('%H:%M:%S')}] data.yaml configurado em: {data_yaml_path}")
    return data_yaml_path


def main():
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    os.chdir(root_dir)

    log_dir = os.path.join(root_dir, "scratch")
    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, "local_training.log")

    logger = DualLogger(log_path)
    sys.stdout = logger
    sys.stderr = logger

    print("=" * 70)
    print(" RECICLA.AI - TREINAMENTO LOCAL v2 (YOLOv8n - 20 ÉPOCAS)")
    print(f" Início: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(" Hardware: Snapdragon X (ARM64 CPU - 8 cores)")
    print("=" * 70)

    # 1. Preparar Dataset
    data_yaml = ensure_dataset(root_dir)

    # 2. Configurar Treinamento
    from ultralytics import YOLO

    project_dir = os.path.join(root_dir, "runs", "local_train_v2")
    run_name = "yolov8n_20ep"
    run_dir = os.path.join(project_dir, run_name)
    weights_dir = os.path.join(run_dir, "weights")
    last_pt = os.path.join(weights_dir, "last.pt")
    best_pt = os.path.join(weights_dir, "best.pt")

    if os.path.exists(last_pt):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Checkpoint existente detectado ({last_pt}). Retomando treino...")
        model = YOLO(last_pt)
        resume_train = True
    else:
        # Se não há checkpoint salvo, remove pasta anterior incompleta para evitar conflitos de cache
        if os.path.exists(run_dir):
            try:
                shutil.rmtree(run_dir)
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Diretório anterior limpo para início limpo.")
            except Exception as e:
                print(f"Aviso ao limpar pasta: {e}")

        base_weights = os.path.join(root_dir, "yolov8n.pt")
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Iniciando novo treino a partir de {base_weights}...")
        model = YOLO(base_weights)
        resume_train = False

    epochs = 20
    imgsz = 320
    batch = 16
    device = "cpu"
    workers = 0  # Em Windows ARM64, workers=0 evita overhead de IPC

    print("\n--- Hiperparâmetros do Treino ---")
    print(f"  • Modelo base:      YOLOv8n (3.0M params)")
    print(f"  • Épocas:           {epochs}")
    print(f"  • Resolução:        {imgsz}x{imgsz}")
    print(f"  • Batch size:       {batch}")
    print(f"  • Device:           {device}")
    print(f"  • Workers:          {workers}")
    print(f"  • Cache:            RAM (cache=True para acelerar IO)")
    print(f"  • Cosine LR:        True")
    print(f"  • Checkpoint freq:  1 época (salva last.pt e best.pt)")
    print(f"  • Saída do treino:  {run_dir}\n")

    t_start = time.time()

    if resume_train:
        train_results = model.train(resume=True)
    else:
        train_results = model.train(
            data=data_yaml,
            epochs=epochs,
            imgsz=imgsz,
            batch=batch,
            device=device,
            workers=workers,
            cache=True,
            cos_lr=True,
            project=project_dir,
            name=run_name,
            exist_ok=True,
            save=True,
            save_period=1,
            plots=True,
            verbose=True,
        )

    duration_min = (time.time() - t_start) / 60.0
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Treinamento finalizado em {duration_min:.1f} minutos!")

    # 3. Avaliação no Test Set Estratificado
    print("\n" + "=" * 70)
    print(" AVALIAÇÃO FORMAL NO SPLIT DE TESTE (1.047 imagens não vistas)")
    print("=" * 70)

    best_model_path = best_pt if os.path.exists(best_pt) else os.path.join(weights_dir, "last.pt")
    print(f"Carregando melhores pesos: {best_model_path}...")
    best_model = YOLO(best_model_path)

    val_metrics = best_model.val(
        data=data_yaml,
        split="test",
        imgsz=imgsz,
        batch=batch,
        device=device,
        plots=True,
    )

    mp = float(val_metrics.box.mp)
    mr = float(val_metrics.box.mr)
    map50 = float(val_metrics.box.map50)
    map50_95 = float(val_metrics.box.map)
    f1 = float(2 * (mp * mr) / (mp + mr + 1e-16))

    print("\n--- Resultados no Test Split ---")
    print(f"  Precisão (P):   {mp * 100:.2f}%")
    print(f"  Recall (R):     {mr * 100:.2f}%")
    print(f"  F1-Score:       {f1 * 100:.2f}%")
    print(f"  mAP@0.50:       {map50 * 100:.2f}%")
    print(f"  mAP@0.50:0.95:  {map50_95 * 100:.2f}%")

    # 4. Exportação para ONNX (320x320 estático, Opset 12, Simplify)
    print("\n" + "=" * 70)
    print(" EXPORTAÇÃO ONNX RUNTIME")
    print("=" * 70)

    exported_onnx = best_model.export(
        format="onnx",
        imgsz=imgsz,
        opset=12,
        simplify=True,
        dynamic=False,
    )
    print(f"[{datetime.now().strftime('%H:%M:%S')}] ONNX exportado em: {exported_onnx}")

    # 5. Instalação no App Flutter e em scratch/v2_results/
    v2_results_dir = os.path.join(root_dir, "scratch", "v2_results")
    os.makedirs(v2_results_dir, exist_ok=True)

    assets_models_dir = os.path.join(root_dir, "assets", "models")
    os.makedirs(assets_models_dir, exist_ok=True)
    target_onnx = os.path.join(assets_models_dir, "best.onnx")

    # Backup do modelo original
    backup_onnx = os.path.join(root_dir, "scratch", "best_v1_backup.onnx")
    if os.path.exists(target_onnx) and not os.path.exists(backup_onnx):
        shutil.copy2(target_onnx, backup_onnx)
        print(f"Backup do modelo antigo salvo em: {backup_onnx}")

    # Copiar novo modelo ONNX para assets e para v2_results
    shutil.copy2(exported_onnx, target_onnx)
    shutil.copy2(exported_onnx, os.path.join(v2_results_dir, "best.onnx"))
    print(f"[OK] Modelo instalado com sucesso em: {target_onnx}")

    # Copiar gráficos gerados pelo Ultralytics para v2_results
    for plot_name in [
        "results.png", "results.csv", "confusion_matrix.png",
        "confusion_matrix_normalized.png", "PR_curve.png", "F1_curve.png",
        "P_curve.png", "R_curve.png", "labels.jpg", "val_batch0_pred.jpg"
    ]:
        src_plot = os.path.join(run_dir, plot_name)
        if os.path.exists(src_plot):
            shutil.copy2(src_plot, os.path.join(v2_results_dir, plot_name))

    # Validação com ONNX Runtime e medição de latência local
    import numpy as np
    import onnxruntime as ort

    sess = ort.InferenceSession(target_onnx, providers=["CPUExecutionProvider"])
    inp = sess.get_inputs()[0]
    out = sess.get_outputs()[0]
    dummy = np.random.rand(1, 3, imgsz, imgsz).astype(np.float32)

    # Warmup
    sess.run(None, {inp.name: dummy})
    runs = 15
    t_bench_start = time.perf_counter()
    for _ in range(runs):
        pred = sess.run(None, {inp.name: dummy})[0]
    avg_latency_ms = ((time.perf_counter() - t_bench_start) / runs) * 1000.0

    print(f"\n[OK] Validação ONNX Runtime Local:")
    print(f"  • Input Shape:   {inp.shape}")
    print(f"  • Output Shape:  {list(pred.shape)}")
    print(f"  • Latência Média: {avg_latency_ms:.2f} ms ({1000.0/avg_latency_ms:.1f} FPS)")

    # Salva JSON de métricas v2 consolidado
    class_names = ["biodegradable", "cardboard", "glass", "metal", "paper", "plastic"]
    per_class = {}
    try:
        for idx, cls_name in enumerate(class_names):
            per_class[cls_name] = {
                "precision": float(val_metrics.box.p[idx]) if idx < len(val_metrics.box.p) else 0.0,
                "recall": float(val_metrics.box.r[idx]) if idx < len(val_metrics.box.r) else 0.0,
                "map50": float(val_metrics.box.ap50[idx]) if idx < len(val_metrics.box.ap50) else 0.0,
                "map50_95": float(val_metrics.box.ap[idx]) if idx < len(val_metrics.box.ap) else 0.0,
            }
    except Exception as e:
        print(f"Nota: Métricas por classe: {e}")

    metrics_data = {
        "model": "YOLOv8n",
        "epochs": epochs,
        "imgsz": imgsz,
        "batch": batch,
        "train_duration_minutes": round(duration_min, 1),
        "test_precision": round(mp, 4),
        "test_recall": round(mr, 4),
        "test_f1": round(f1, 4),
        "test_map50": round(map50, 4),
        "test_map50_95": round(map50_95, 4),
        "onnx_input_shape": inp.shape,
        "onnx_output_shape": list(pred.shape),
        "onnx_latency_ms": round(avg_latency_ms, 2),
        "per_class": per_class,
        "timestamp": datetime.now().isoformat(),
    }

    metrics_file = os.path.join(v2_results_dir, "metrics_v2.json")
    with open(metrics_file, "w", encoding="utf-8") as f:
        json.dump(metrics_data, f, indent=2, ensure_ascii=False)

    print(f"[{datetime.now().strftime('%H:%M:%S')}] Métricas salvas em: {metrics_file}")
    print("\n" + "=" * 70)
    print(" PROCESSO DE TREINAMENTO E INSTALAÇÃO CONCLUÍDO COM SUCESSO!")
    print("=" * 70)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[ERRO CRÍTICO NO TREINAMENTO]: {e}")
        traceback.print_exc()
        sys.exit(1)
