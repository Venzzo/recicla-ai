import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:recicla_ai/services/vision_service.dart';

void main() {
  group('VisionService ONNX Output Decoders (YOLOv5 & YOLOv8)', () {
    final vision = VisionService();

    PreprocessedImage makePrep({int inputSize = 320, int w = 640, int h = 480}) {
      final scale = inputSize / w; // w > h
      final newH = (h * scale).round();
      final padY = (inputSize - newH) / 2.0;
      return PreprocessedImage(
        tensorData: Float32List(1),
        previewBytes: Uint8List(0),
        inputSize: inputSize,
        originalWidth: w,
        originalHeight: h,
        scale: scale,
        padX: 0.0,
        padY: padY,
      );
    }

    test('Decodes YOLOv5 [1, N, 11] tensor and applies per-class NMS', () {
      final prep = makePrep(inputSize: 320, w: 640, h: 480);

      // Duas caixas quase iguais da classe metal (id=3) -> NMS deve manter apenas a maior
      // Mais uma caixa distinta da classe plastic (id=5)
      final rows = <List<double>>[
        // cx, cy, w, h, obj, c0, c1, c2, c3(metal), c4, c5(plastic)
        [160.0, 160.0, 100.0, 80.0, 0.90, 0.0, 0.0, 0.0, 0.85, 0.0, 0.0],
        [162.0, 161.0, 100.0, 80.0, 0.80, 0.0, 0.0, 0.0, 0.70, 0.0, 0.0],
        [80.0, 160.0, 60.0, 60.0, 0.85, 0.0, 0.0, 0.0, 0.0, 0.0, 0.90],
      ];

      final results = vision.parseOnnxTensorOutput(
        rawValue: [rows],
        preprocessed: prep,
        confThreshold: 0.15,
        iouThreshold: 0.45,
      );

      expect(results.length, 2);
      expect(results[0].classId, 3); // metal (0.90 * 0.85 = 0.765)
      expect(results[1].classId, 5); // plastic (0.85 * 0.90 = 0.765)
      expect(results[0].boundingBox.left, greaterThan(0.2));
      expect(results[0].boundingBox.right, lessThan(0.8));
    });

    test('Auto-detects and decodes YOLOv8 [1, 10, N] tensor without objectness', () {
      final prep = makePrep(inputSize: 416, w: 832, h: 832);
      const n = 20; // N > 10 para acionar detecção automática YOLOv8 [1, 10, N]

      final channelsFirst = List.generate(10, (_) => List<double>.filled(n, 0.0));

      // Predição #0: glass (id=2 -> canal 4 + 2 = 6), score = 0.88
      channelsFirst[0][0] = 208.0; // cx
      channelsFirst[1][0] = 208.0; // cy
      channelsFirst[2][0] = 208.0; // w
      channelsFirst[3][0] = 208.0; // h
      channelsFirst[6][0] = 0.88;

      // Predição #1: duplicata sobreposta de glass, score = 0.60 (deve ser suprimida por NMS)
      channelsFirst[0][1] = 210.0;
      channelsFirst[1][1] = 209.0;
      channelsFirst[2][1] = 208.0;
      channelsFirst[3][1] = 208.0;
      channelsFirst[6][1] = 0.60;

      // Predição #5: cardboard (id=1 -> canal 4 + 1 = 5), score = 0.72
      channelsFirst[0][5] = 60.0;
      channelsFirst[1][5] = 60.0;
      channelsFirst[2][5] = 80.0;
      channelsFirst[3][5] = 80.0;
      channelsFirst[5][5] = 0.72;

      final results = vision.parseOnnxTensorOutput(
        rawValue: [channelsFirst],
        preprocessed: prep,
        confThreshold: 0.25,
        iouThreshold: 0.45,
      );

      expect(results.length, 2);
      expect(results[0].classId, 2);
      expect(results[0].className, 'glass');
      expect(results[0].confidence, closeTo(0.88, 1e-6));
      // Caixa central de 208x208 em imagem 416x416 sem padding = [0.25, 0.25, 0.5, 0.5]
      expect(results[0].boundingBox.left, closeTo(0.25, 1e-3));
      expect(results[0].boundingBox.top, closeTo(0.25, 1e-3));
      expect(results[0].boundingBox.width, closeTo(0.50, 1e-3));
      expect(results[0].boundingBox.height, closeTo(0.50, 1e-3));

      expect(results[1].classId, 1);
      expect(results[1].className, 'cardboard');
      expect(results[1].confidence, closeTo(0.72, 1e-6));
    });

    test('IoU calculation matches exact analytical geometry', () {
      const a = Rect.fromLTWH(0.0, 0.0, 0.5, 0.5); // area = 0.25
      const b = Rect.fromLTWH(0.25, 0.0, 0.5, 0.5); // area = 0.25, inter = 0.125, union = 0.375
      expect(vision.calculateIoU(a, b), closeTo(1.0 / 3.0, 1e-6));
    });
  });
}
