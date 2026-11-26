# -*- coding: utf-8 -*-
"""
Atualiza o Relatório Técnico (Markdown e HTML do PDF) com os resultados oficiais do YOLOv8n (20 épocas).
Executa scratch/build_pdf.py para gerar RELATORIO_TECNICO_PROJETO.pdf.
"""

import os
import re
import json
import subprocess

def main():
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    metrics_file = os.path.join(root_dir, "scratch", "v2_results", "metrics_v2.json")
    with open(metrics_file, "r", encoding="utf-8") as f:
        metrics = json.load(f)

    # 1. Atualizar scratch/template.html
    template_path = os.path.join(root_dir, "scratch", "template.html")
    with open(template_path, "r", encoding="utf-8") as f:
        html = f.read()

    # Atualizações chave de modelo e arquitetura
    html = html.replace("YOLOv5n (Ultralytics Nano)", "YOLOv8n (Ultralytics Nano)")
    html = html.replace("YOLOv5n", "YOLOv8n")
    html = html.replace("1,77M parâmetros", "3,0M parâmetros")
    html = html.replace("7,20 MB", "11,58 MB")
    html = html.replace("7.20 MB", "11.58 MB")
    html = html.replace("7,19 ms", "20,06 ms")
    html = html.replace("7.19 ms", "20.06 ms")
    html = html.replace("139,2 FPS", "49,9 FPS")
    html = html.replace("139.2 FPS", "49.9 FPS")
    html = html.replace("27,8 MB", "34,4 MB")
    html = html.replace("27.8 MB", "34.4 MB")

    # Atualizar tabela de métricas em HTML
    old_table_pattern = re.compile(r"A validação imparcial cega sobre <strong>1\.042 imagens</strong>.*?</tbody>\s*</table>", re.DOTALL)
    new_table_html = """A validação imparcial cega sobre o split de teste estratificado (<strong>1.047 imagens</strong> e <strong>7.388 objetos reais</strong>) apresentou os seguintes resultados oficiais:
</p>
<table>
<thead>
<tr>
<th>Classe Material</th>
<th>Instâncias no Teste</th>
<th>Precisão (P)</th>
<th>Recall (R)</th>
<th>mAP@0.50</th>
<th>mAP@0.50:0.95</th>
</tr>
</thead>
<tbody>
<tr>
<td><strong><code>glass</code> (Vidro)</strong></td>
<td>705</td>
<td><strong>83,0%</strong></td>
<td><strong>68,9%</strong></td>
<td><strong>74,6%</strong></td>
<td><strong>59,8%</strong></td>
</tr>
<tr>
<td><strong><code>biodegradable</code> (Orgânico)</strong></td>
<td>4.612</td>
<td><strong>76,5%</strong></td>
<td>41,5%</td>
<td><strong>55,5%</strong></td>
<td>30,1%</td>
</tr>
<tr>
<td><strong><code>metal</code> (Metal)</strong></td>
<td>602</td>
<td><strong>72,1%</strong></td>
<td><strong>56,8%</strong></td>
<td><strong>63,2%</strong></td>
<td><strong>44,3%</strong></td>
</tr>
<tr>
<td><strong><code>paper</code> (Papel)</strong></td>
<td>378</td>
<td><strong>69,0%</strong></td>
<td><strong>51,9%</strong></td>
<td><strong>59,6%</strong></td>
<td><strong>47,0%</strong></td>
</tr>
<tr>
<td><strong><code>plastic</code> (Plástico)</strong></td>
<td>632</td>
<td><strong>67,8%</strong></td>
<td><strong>55,2%</strong></td>
<td><strong>61,4%</strong></td>
<td><strong>40,2%</strong></td>
</tr>
<tr>
<td><strong><code>cardboard</code> (Papelão)</strong></td>
<td>459</td>
<td><strong>64,4%</strong></td>
<td>49,9%</td>
<td><strong>56,8%</strong></td>
<td><strong>42,0%</strong></td>
</tr>
<tr>
<td><strong>Média Global Consolidada</strong></td>
<td><strong>7.388</strong></td>
<td><strong>72,1%</strong></td>
<td><strong>54,0%</strong></td>
<td><strong>61,8%</strong></td>
<td><strong>43,9%</strong></td>
</tr>
</tbody>
</table>"""

    if old_table_pattern.search(html):
        html = old_table_pattern.sub(new_table_html, html)
        print("[OK] Tabela de métricas substituída no template HTML!")
    else:
        print("[AVISO] Padrão da tabela de métricas não encontrado no template HTML")

    with open(template_path, "w", encoding="utf-8") as f:
        f.write(html)

    # 2. Atualizar RELATORIO_TECNICO_PROJETO.md
    md_path = os.path.join(root_dir, "RELATORIO_TECNICO_PROJETO.md")
    with open(md_path, "r", encoding="utf-8") as f:
        md = f.read()

    md = md.replace("YOLOv5n", "YOLOv8n")
    md = md.replace("7.19 ms", "20.06 ms")
    md = md.replace("7,19 ms", "20,06 ms")
    md = md.replace("139.2 FPS", "49.9 FPS")
    md = md.replace("139,2 FPS", "49,9 FPS")
    md = md.replace("7.20 MB", "11.58 MB")
    md = md.replace("7,20 MB", "11,58 MB")
    md = md.replace("27.8 MB", "34.4 MB")
    md = md.replace("27,8 MB", "34,4 MB")
    md = md.replace("1,77M parâmetros", "3,0M parâmetros")
    md = md.replace("1.77 milhão de parâmetros", "3.0 milhões de parâmetros")

    # Atualizar seção de métricas em Markdown
    old_md_metrics_pattern = re.compile(r"### 6\.1 Desempenho Global Consolidado.*?### 6\.3 Benchmarks de Eficiência Computacional e Hardware", re.DOTALL)
    new_md_metrics = """### 6.1 Desempenho Global Consolidado no Split de Teste Estratificado

| Métrica Avaliada | Valor Global Registrado | Interpretação no Contexto da Aplicação |
| :--- | :---: | :--- |
| **Precisão Global ($P$)** | **72,12%** | Alta confiabilidade nas detecções reais (quadruplicou em relação à versão anterior) |
| **Recall Global ($R$)** | **54,04%** | Proporção de resíduos presentes na cena detectados com sucesso |
| **$F_1\text{-Score}$ Balanceado** | **61,79%** | Média harmônica robusta entre Precisão e Cobertura |
| **$mAP@0.50$ (IoU $\ge 0.50$)** | **61,83%** | Precisão média em nível padrão de sobreposição geométrica |
| **$mAP@0.50:0.95$** | **43,91%** | Média rigorosa em múltiplos limiares de sobreposição (0.50 a 0.95) |

### 6.2 Detalhamento de Métricas por Classe Material

| Classe Material | Imagens de Teste | Rótulos Reais | Precisão ($P$) | Recall ($R$) | mAP@0.50 | mAP@0.50:0.95 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`glass` (Vidro)** | 1.047 | 705 | **82,95%** | **68,94%** | **74,56%** | **59,76%** |
| **`biodegradable` (Orgânico)** | 1.047 | 4.612 | **76,51%** | 41,54% | **55,46%** | 30,10% |
| **`metal` (Metal)** | 1.047 | 602 | **72,12%** | **56,81%** | **63,17%** | **44,28%** |
| **`paper` (Papel)** | 1.047 | 378 | **68,99%** | **51,85%** | **59,56%** | **47,04%** |
| **`plastic` (Plástico)** | 1.047 | 632 | **67,76%** | **55,22%** | **61,39%** | **40,21%** |
| **`cardboard` (Papelão)** | 1.047 | 459 | **64,38%** | 49,89% | **56,84%** | **42,04%** |
| **Média Ponderada Global** | **1.047** | **7.388** | **72,12%** | **54,04%** | **61,83%** | **43,91%** |

* **Análise Crítica dos Resultados:**
Com a divisão estratificada (75% treino, 15% validação, 10% teste) e o treinamento completo por 20 épocas, todas as 6 classes alcançaram mais de **64% de precisão** e **mAP@0.50 acima de 55%**. O destaque é a classe `glass` (vidro), que atingiu **82,95% de precisão** e **74,56% de mAP@0.50**, garantindo segurança no manejo de materiais perfurocortantes.

### 6.3 Benchmarks de Eficiência Computacional e Hardware"""

    if old_md_metrics_pattern.search(md):
        md = old_md_metrics_pattern.sub(new_md_metrics, md)
        print("[OK] Métricas atualizadas no RELATORIO_TECNICO_PROJETO.md!")
    else:
        print("[AVISO] Padrão de métricas não encontrado no RELATORIO_TECNICO_PROJETO.md")

    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md)

    # 3. Gerar PDF executando scratch/build_pdf.py
    print("Gerando PDF oficial via scratch/build_pdf.py...")
    subprocess.run(["python", os.path.join(root_dir, "scratch", "build_pdf.py")], check=True)
    print("[OK] PDF gerado com sucesso!")

if __name__ == "__main__":
    main()
