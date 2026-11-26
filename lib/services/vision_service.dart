import 'dart:async';
import 'dart:math';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart' show rootBundle;
import 'package:image/image.dart' as img;
import 'package:onnxruntime/onnxruntime.dart';
import '../models/detection_result.dart';
import 'catalog_service.dart';

enum YoloOutputFormat {
  yolov5, // [1, N, 4 + 1 + numClasses] -> ex.: [1, 6300, 11]
  yolov8, // [1, 4 + numClasses, N]     -> ex.: [1, 10, 3549]
}

class PreprocessedImage {
  final Float32List tensorData; // Shape: [1, 3, inputSize, inputSize] NCHW
  final Uint8List previewBytes; // Imagem letterbox para exibição didática
  final int inputSize;
  final int originalWidth;
  final int originalHeight;
  final double scale;
  final double padX;
  final double padY;

  PreprocessedImage({
    required this.tensorData,
    required this.previewBytes,
    this.inputSize = 320,
    required this.originalWidth,
    required this.originalHeight,
    required this.scale,
    required this.padX,
    required this.padY,
  });
}

class _PreprocessTaskArgs {
  final Uint8List imageBytes;
  final int inputSize;

  const _PreprocessTaskArgs(this.imageBytes, this.inputSize);
}

PreprocessedImage _preprocessInIsolate(_PreprocessTaskArgs args) {
  final decodedRaw = img.decodeImage(args.imageBytes);
  if (decodedRaw == null) {
    throw Exception('Não foi possível decodificar a imagem informada.');
  }

  // Corrige orientação EXIF da câmera para alinhar exatamente com o Image.memory do Flutter
  final decoded = img.bakeOrientation(decodedRaw);

  final origW = decoded.width;
  final origH = decoded.height;
  final targetSize = args.inputSize;

  // Calcular escala mantendo o aspect ratio (Letterbox)
  final scale = min(targetSize / origW, targetSize / origH);
  final newW = (origW * scale).round();
  final newH = (origH * scale).round();
  final padX = (targetSize - newW) / 2.0;
  final padY = (targetSize - newH) / 2.0;

  final resized = img.copyResize(
    decoded,
    width: newW,
    height: newH,
    interpolation: img.Interpolation.linear,
  );

  // Fundo cinza neutro (RGB 114, 114, 114 - padrão YOLO letterbox)
  final letterboxed = img.Image(
    width: targetSize,
    height: targetSize,
    backgroundColor: img.ColorRgb8(114, 114, 114),
  );

  img.compositeImage(
    letterboxed,
    resized,
    dstX: padX.round(),
    dstY: padY.round(),
  );

  // Converter para tensor NCHW Float32 [1, 3, targetSize, targetSize] normalizado em [0, 1]
  final channelStride = targetSize * targetSize;
  final tensorData = Float32List(3 * channelStride);

  for (int y = 0; y < targetSize; y++) {
    final rowOffset = y * targetSize;
    for (int x = 0; x < targetSize; x++) {
      final pixel = letterboxed.getPixel(x, y);
      final idx = rowOffset + x;
      tensorData[idx] = pixel.r / 255.0;
      tensorData[channelStride + idx] = pixel.g / 255.0;
      tensorData[2 * channelStride + idx] = pixel.b / 255.0;
    }
  }

  final previewBytes =
      Uint8List.fromList(img.encodeJpg(letterboxed, quality: 85));

  return PreprocessedImage(
    tensorData: tensorData,
    previewBytes: previewBytes,
    inputSize: targetSize,
    originalWidth: origW,
    originalHeight: origH,
    scale: scale,
    padX: padX,
    padY: padY,
  );
}

class VisionService {
  static final VisionService _instance = VisionService._internal();
  factory VisionService() => _instance;
  VisionService._internal();

  static const String modelAssetPath = 'assets/models/best.onnx';
  static const int numClasses = 6;
  static const double defaultConfThreshold = 0.30;
  static const double defaultIouThreshold = 0.45;
  static const List<String> classNames = [
    'biodegradable',
    'cardboard',
    'glass',
    'metal',
    'paper',
    'plastic',
  ];

  final CatalogService _catalog = CatalogService();

  OrtSession? _session;
  String _inputName = 'images';
  String _outputName = 'output0';
  int _inputSize = 320;
  YoloOutputFormat _modelFormat = YoloOutputFormat.yolov5;

  bool _isInitialized = false;
  Future<void>? _initFuture;
  String? _initializationError;
  double? _lastInferenceLatencyMs;

  bool get isInitialized => _isInitialized;
  int get inputSize => _inputSize;
  YoloOutputFormat get modelFormat => _modelFormat;
  String? get initializationError => _initializationError;
  double? get lastInferenceLatencyMs => _lastInferenceLatencyMs;

  double get recommendedConfThreshold =>
      _modelFormat == YoloOutputFormat.yolov8 ? 0.45 : defaultConfThreshold;

  String get modelArchitectureLabel {
    final arch =
        _modelFormat == YoloOutputFormat.yolov8 ? 'YOLOv8n' : 'YOLOv5n';
    return '$arch (${_inputSize}x$_inputSize • ONNX Runtime)';
  }

  /// Inicializa catálogo e sessão real do ONNX Runtime a partir de assets/models/best.onnx
  Future<void> initialize() {
    if (_isInitialized && _session != null) {
      return Future.value();
    }
    _initFuture ??= _performInitialize();
    return _initFuture!;
  }

  Future<void> _performInitialize() async {
    try {
      _initializationError = null;
      await _catalog.initialize();

      OrtEnv.instance.init();

      final sessionOptions = OrtSessionOptions()
        ..setIntraOpNumThreads(4)
        ..setSessionGraphOptimizationLevel(
          GraphOptimizationLevel.ortEnableAll,
        );

      try {
        final rawAssetFile = await rootBundle.load(modelAssetPath);
        final modelBytes = rawAssetFile.buffer.asUint8List(
          rawAssetFile.offsetInBytes,
          rawAssetFile.lengthInBytes,
        );

        _session?.release();
        _session = OrtSession.fromBuffer(modelBytes, sessionOptions);
      } finally {
        sessionOptions.release();
      }

      if (_session!.inputNames.isNotEmpty) {
        _inputName = _session!.inputNames.first;
      }
      if (_session!.outputNames.isNotEmpty) {
        _outputName = _session!.outputNames.first;
      }

      // Detecta automaticamente a resolução (320 / 416 / 640) e arquitetura (YOLOv5 vs YOLOv8)
      // e aquece (warmup) a sessão ONNX Runtime para a primeira foto ficar rápida.
      _probeAndWarmupSession();

      _isInitialized = true;
      debugPrint(
        '[VisionService] ONNX Runtime pronto: $modelArchitectureLabel '
        '(input=$_inputName, output=$_outputName)',
      );
    } catch (e, st) {
      _initializationError = e.toString();
      _initFuture = null;
      debugPrint('[VisionService] Erro ao inicializar ONNX Runtime: $e\n$st');
      rethrow;
    }
  }

  void _probeAndWarmupSession() {
    final session = _session;
    if (session == null) {
      throw StateError('Sessão ONNX não inicializada.');
    }

    // Testa resoluções suportadas; dimensões incorretas falham em < 1 ms antes da convolução
    const candidateSizes = [416, 320, 640];
    Object? lastError;

    for (final size in candidateSizes) {
      final dummy = Float32List(3 * size * size);
      OrtValueTensor? inputOrt;
      OrtRunOptions? runOptions;
      List<OrtValue?>? outputs;

      try {
        inputOrt = OrtValueTensor.createTensorWithDataList(
          dummy,
          [1, 3, size, size],
        );
        runOptions = OrtRunOptions();
        outputs = session.run(
          runOptions,
          {_inputName: inputOrt},
          [_outputName],
        );

        final rawVal = outputs.isNotEmpty ? outputs.first?.value : null;
        _inputSize = size;
        _modelFormat = _detectOutputFormat(rawVal);
        return;
      } catch (e) {
        lastError = e;
      } finally {
        inputOrt?.release();
        runOptions?.release();
        if (outputs != null) {
          for (final element in outputs) {
            element?.release();
          }
        }
      }
    }

    throw Exception(
      'Não foi possível determinar as dimensões de entrada do modelo ONNX '
      '(testado: 416, 320, 640). Erro: $lastError',
    );
  }

  YoloOutputFormat _detectOutputFormat(Object? rawVal) {
    if (rawVal is List && rawVal.isNotEmpty && rawVal.first is List) {
      final batch0 = rawVal.first as List;
      if (batch0.isNotEmpty && batch0.first is List) {
        final dim1 = batch0.length;
        final dim2 = (batch0.first as List).length;
        // YOLOv8 sem NMS: [1, 4 + numClasses, numPreds] -> [1, 10, 3549]
        if (dim1 == 4 + numClasses && dim2 > dim1) {
          return YoloOutputFormat.yolov8;
        }
        // YOLOv5: [1, numPreds, 5 + numClasses] -> [1, 6300, 11]
        if (dim2 == 5 + numClasses && dim1 > dim2) {
          return YoloOutputFormat.yolov5;
        }
      }
    }
    return YoloOutputFormat.yolov5;
  }

  /// Pré-processamento em Isolate: correção EXIF, Letterbox e Normalização NCHW [0, 1]
  Future<PreprocessedImage> preprocessImage(Uint8List imageBytes) async {
    await initialize();
    return compute(
      _preprocessInIsolate,
      _PreprocessTaskArgs(imageBytes, _inputSize),
    );
  }

  /// Executa inferência REAL on-device via ONNX Runtime sobre a imagem
  Future<List<DetectionResult>> detect(
    Uint8List imageBytes, {
    PreprocessedImage? preprocessed,
    double? confThreshold,
    double iouThreshold = defaultIouThreshold,
  }) async {
    await initialize();

    final session = _session;
    if (session == null) {
      throw StateError('Sessão ONNX Runtime não disponível.');
    }

    final prep = (preprocessed != null && preprocessed.inputSize == _inputSize)
        ? preprocessed
        : await preprocessImage(imageBytes);

    final effectiveConf = confThreshold ?? recommendedConfThreshold;

    OrtValueTensor? inputOrt;
    OrtRunOptions? runOptions;
    List<OrtValue?>? outputs;

    try {
      inputOrt = OrtValueTensor.createTensorWithDataList(
        prep.tensorData,
        [1, 3, prep.inputSize, prep.inputSize],
      );
      runOptions = OrtRunOptions();

      final sw = Stopwatch()..start();
      outputs = await session.runAsync(
        runOptions,
        {_inputName: inputOrt},
        [_outputName],
      );
      sw.stop();
      _lastInferenceLatencyMs = sw.elapsedMicroseconds / 1000.0;

      if (outputs == null || outputs.isEmpty || outputs.first == null) {
        return [];
      }

      final rawValue = outputs.first!.value;
      return parseOnnxTensorOutput(
        rawValue: rawValue,
        preprocessed: prep,
        confThreshold: effectiveConf,
        iouThreshold: iouThreshold,
      );
    } finally {
      inputOrt?.release();
      runOptions?.release();
      if (outputs != null) {
        for (final element in outputs) {
          element?.release();
        }
      }
    }
  }

  /// Decodifica a saída 3D retornada pelo ONNX Runtime (suporta YOLOv5 e YOLOv8 automaticamente)
  List<DetectionResult> parseOnnxTensorOutput({
    required Object? rawValue,
    required PreprocessedImage preprocessed,
    double confThreshold = defaultConfThreshold,
    double iouThreshold = defaultIouThreshold,
  }) {
    if (rawValue is! List || rawValue.isEmpty || rawValue.first is! List) {
      return [];
    }

    final batch0 = rawValue.first as List;
    if (batch0.isEmpty || batch0.first is! List) {
      return [];
    }

    final detectedFormat = _detectOutputFormat(rawValue);
    if (detectedFormat == YoloOutputFormat.yolov8) {
      return parseYoloV8Matrix(
        channelsFirst: batch0,
        preprocessed: preprocessed,
        confThreshold: confThreshold,
        iouThreshold: iouThreshold,
      );
    } else {
      return parseYoloV5Matrix(
        rows: batch0,
        preprocessed: preprocessed,
        confThreshold: confThreshold,
        iouThreshold: iouThreshold,
      );
    }
  }

  /// Pós-processamento YOLOv5 para matriz 2D [numPredictions][11]
  List<DetectionResult> parseYoloV5Matrix({
    required List rows,
    required PreprocessedImage preprocessed,
    double confThreshold = defaultConfThreshold,
    double iouThreshold = defaultIouThreshold,
  }) {
    final List<Map<String, dynamic>> candidates = [];

    for (int i = 0; i < rows.length; i++) {
      final row = rows[i] as List;
      if (row.length < 5 + numClasses) continue;

      final objConf = (row[4] as num).toDouble();
      if (objConf < confThreshold) continue;

      int bestClassId = 0;
      double maxClassScore = 0.0;
      for (int c = 0; c < numClasses; c++) {
        final classScore = (row[5 + c] as num).toDouble();
        if (classScore > maxClassScore) {
          maxClassScore = classScore;
          bestClassId = c;
        }
      }

      final confidence = objConf * maxClassScore;
      if (confidence < confThreshold) continue;

      final cx = (row[0] as num).toDouble();
      final cy = (row[1] as num).toDouble();
      final w = (row[2] as num).toDouble();
      final h = (row[3] as num).toDouble();

      final rect = _unletterboxToNormalizedRect(cx, cy, w, h, preprocessed);
      if (rect == null) continue;

      candidates.add({
        'rect': rect,
        'classId': bestClassId,
        'className': classNames[bestClassId],
        'confidence': confidence,
      });
    }

    return _applyNmsAndMapCatalog(candidates, iouThreshold);
  }

  /// Pós-processamento YOLOv8 para matriz 2D [4 + numClasses][numPredictions]
  List<DetectionResult> parseYoloV8Matrix({
    required List channelsFirst,
    required PreprocessedImage preprocessed,
    double confThreshold = 0.25,
    double iouThreshold = defaultIouThreshold,
  }) {
    if (channelsFirst.length < 4 + numClasses) return [];

    final rowCx = channelsFirst[0] as List;
    final rowCy = channelsFirst[1] as List;
    final rowW = channelsFirst[2] as List;
    final rowH = channelsFirst[3] as List;
    final numPredictions = rowCx.length;

    final List<Map<String, dynamic>> candidates = [];

    for (int i = 0; i < numPredictions; i++) {
      int bestClassId = 0;
      double maxClassScore = 0.0;

      for (int c = 0; c < numClasses; c++) {
        final score = ((channelsFirst[4 + c] as List)[i] as num).toDouble();
        if (score > maxClassScore) {
          maxClassScore = score;
          bestClassId = c;
        }
      }

      if (maxClassScore < confThreshold) continue;

      final cx = (rowCx[i] as num).toDouble();
      final cy = (rowCy[i] as num).toDouble();
      final w = (rowW[i] as num).toDouble();
      final h = (rowH[i] as num).toDouble();

      final rect = _unletterboxToNormalizedRect(cx, cy, w, h, preprocessed);
      if (rect == null) continue;

      candidates.add({
        'rect': rect,
        'classId': bestClassId,
        'className': classNames[bestClassId],
        'confidence': maxClassScore,
      });
    }

    return _applyNmsAndMapCatalog(candidates, iouThreshold);
  }

  /// Mantido para compatibilidade com testes unitários que passam tensor achatado YOLOv5 [N * 11]
  List<DetectionResult> parseYoloOutput({
    required List<double> rawOutput,
    required PreprocessedImage preprocessed,
    double confThreshold = defaultConfThreshold,
    double iouThreshold = defaultIouThreshold,
  }) {
    const numAttributes = 5 + numClasses; // 11
    final numPredictions = rawOutput.length ~/ numAttributes;
    if (numPredictions <= 0) return [];

    final List<Map<String, dynamic>> candidates = [];
    for (int i = 0; i < numPredictions; i++) {
      final offset = i * numAttributes;
      final objConf = rawOutput[offset + 4];
      if (objConf < confThreshold) continue;

      int bestClassId = 0;
      double maxClassScore = 0.0;
      for (int c = 0; c < numClasses; c++) {
        final classScore = rawOutput[offset + 5 + c];
        if (classScore > maxClassScore) {
          maxClassScore = classScore;
          bestClassId = c;
        }
      }

      final confidence = objConf * maxClassScore;
      if (confidence < confThreshold) continue;

      final rect = _unletterboxToNormalizedRect(
        rawOutput[offset + 0],
        rawOutput[offset + 1],
        rawOutput[offset + 2],
        rawOutput[offset + 3],
        preprocessed,
      );
      if (rect == null) continue;

      candidates.add({
        'rect': rect,
        'classId': bestClassId,
        'className': classNames[bestClassId],
        'confidence': confidence,
      });
    }

    return _applyNmsAndMapCatalog(candidates, iouThreshold);
  }

  Rect? _unletterboxToNormalizedRect(
    double cx,
    double cy,
    double w,
    double h,
    PreprocessedImage preprocessed,
  ) {
    if (w <= 0 || h <= 0) return null;

    final left = cx - w / 2.0;
    final top = cy - h / 2.0;
    final right = cx + w / 2.0;
    final bottom = cy + h / 2.0;

    final denomW = preprocessed.originalWidth * preprocessed.scale;
    final denomH = preprocessed.originalHeight * preprocessed.scale;
    if (denomW <= 0 || denomH <= 0) return null;

    final normLeft = ((left - preprocessed.padX) / denomW).clamp(0.0, 1.0);
    final normTop = ((top - preprocessed.padY) / denomH).clamp(0.0, 1.0);
    final normRight = ((right - preprocessed.padX) / denomW).clamp(0.0, 1.0);
    final normBottom = ((bottom - preprocessed.padY) / denomH).clamp(0.0, 1.0);

    final normW = normRight - normLeft;
    final normH = normBottom - normTop;
    if (normW < 0.005 || normH < 0.005) return null;

    return Rect.fromLTWH(normLeft, normTop, normW, normH);
  }

  List<DetectionResult> _applyNmsAndMapCatalog(
    List<Map<String, dynamic>> candidates,
    double iouThreshold,
  ) {
    if (candidates.isEmpty) return [];

    // Ordenar decrescente por confiança
    candidates.sort(
      (a, b) => (b['confidence'] as double).compareTo(a['confidence'] as double),
    );

    // Non-Maximum Suppression (NMS) com supressão de duplicidades e fundos
    final List<Map<String, dynamic>> selected = [];
    for (final candidate in candidates) {
      final rectA = candidate['rect'] as Rect;

      // Filtro de fundo/área excessiva: resíduos recicláveis não ocupam > 70% da tela inteira
      final area = rectA.width * rectA.height;
      if (area > 0.70) continue;

      bool keep = true;
      for (final prev in selected) {
        final rectB = prev['rect'] as Rect;
        final iou = calculateIoU(rectA, rectB);

        // Se for da mesma classe e sobrepuser acima do limiar -> elimina duplicata
        if (candidate['classId'] == prev['classId']) {
          if (iou > iouThreshold) {
            keep = false;
            break;
          }
        } else if (iou > 0.55) {
          // Se classes diferentes marcarem exatamente a mesma caixa (IoU > 0.55),
          // mantém apenas a predição vencedora (maior confiança)
          keep = false;
          break;
        }
      }

      if (keep) {
        selected.add(candidate);
      }
    }

    return selected.map((item) {
      final classId = item['classId'] as int;
      final className = item['className'] as String;
      final confidence = item['confidence'] as double;
      final rect = item['rect'] as Rect;
      final materialInfo = _catalog.getMaterialById(classId);

      return DetectionResult(
        boundingBox: rect,
        classId: classId,
        className: className,
        confidence: confidence,
        materialInfo: materialInfo,
      );
    }).toList();
  }

  double calculateIoU(Rect a, Rect b) {
    final intersection = a.intersect(b);
    if (intersection.width <= 0 || intersection.height <= 0) return 0.0;

    final intersectionArea = intersection.width * intersection.height;
    final unionArea =
        (a.width * a.height) + (b.width * b.height) - intersectionArea;

    if (unionArea <= 0) return 0.0;
    return intersectionArea / unionArea;
  }

  void dispose() {
    _session?.release();
    _session = null;
    _isInitialized = false;
    _initFuture = null;
    OrtEnv.instance.release();
  }
}
