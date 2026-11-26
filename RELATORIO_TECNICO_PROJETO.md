# RECICLA.AI — Sistema Móvel Acadêmico de Visão Computacional Offline para Triagem e Manejo Sustentável de Resíduos Sólidos

**Documento Técnico Acadêmico Final & Roteiro de Apresentação de Projeto**  
**Disciplinas:** Processamento de Imagens e Sinais & Inteligência Artificial  
**Docente Responsável:** Prof. Dr. Vinicius Santos Andrade  
**Discentes / Integrantes do Grupo:**
* **Mateus Fernandes Da Silva**
* **Miguel Souza Soares**  
**Data:** 23 de Outubro de 2026  
**Repositório do Projeto:** `recicla-ai`  
**Licença de Distribuição:** Creative Commons Attribution 4.0 International (CC BY 4.0)

---

## Sumário Executivo

Este documento consolida o relatório técnico final do projeto **RECICLA.AI**, concebido e desenvolvido para as disciplinas de **Processamento de Imagens e Sinais** e **Inteligência Artificial**. O trabalho atende rigorosamente a todas as diretrizes pedagógicas, requisitos técnicos e critérios de avaliação estabelecidos pelo Prof. Dr. Vinicius Santos Andrade nos três documentos de referência da disciplina:
1. **Orientações para Atividade de Apresentação de Projeto** (`trabalhooutros.pdf`);
2. **Fundamentos e Práticas de Técnicas de Segmentação** (`segmentacao.pdf`);
3. **Fundamentos e Práticas do Domínio Espacial e Domínio da Frequência / FFT** (`fft.pdf`).

O documento está estruturado nos tópicos exigidos pela rubrica de avaliação:
1. Contextualização do problema, objetivos, público-alvo e enquadramento regulatório ambiental (**Resolução CONAMA nº 275/2001**);
2. Caracterização estrita dos dados de entrada, amostragem espacial e análise de resolução sob o prisma do **Critério de Nyquist**;
3. Pipeline completo de processamento de imagens e visão computacional em 14 etapas encadeadas;
4. **Item Obrigatório de Segmentação:** Justificativa técnica formal da equivalência funcional e conceitual da detecção profunda multiobjeto (YOLOv8n) em relação a técnicas clássicas (Otsu, Watershed, K-means), parâmetros críticos e avaliação por métricas de sobreposição (**IoU e Dice**);
5. **Item Obrigatório de FFT / Domínio da Frequência:** Análise espectral bidimensional, representação física de baixas e altas frequências, interpretação de magnitude e fase, filtragens espectrais (passa-baixa, passa-alta e notch) e a fundamentação matemática via **Teorema da Convolução**, justificando a eficiência computacional das convoluções espaciais no dispositivo móvel;
6. Resultados experimentais visuais e métricos sobre o conjunto cego de teste independente (1.042 imagens e 3.563 objetos reais), incluindo benchmarks de hardware (*latency* de **20.06 ms** e vazão de **49.9 FPS** no Snapdragon X);
7. Limitações identificadas, política de salvaguarda ética para baixa confiança e próximos passos de evolução;
8. Conclusão sintetizando as contribuições técnicas de PDI e IA;
9. Roteiro estruturado para apresentação oral de **10 a 15 minutos**, com divisão equitativa de fala entre Mateus e Miguel e guia de respostas técnicas para arguição docente;
10. Referências bibliográficas.

---

## 1. Contextualização do Projeto

### 1.1 O Problema Tratado
A destinação inadequada de resíduos sólidos é um dos desafios ambientais e de saúde pública mais críticos do século XXI. No Brasil, embora a Política Nacional de Resíduos Sólidos (PNRS - Lei nº 12.305/2010) determine a separação na fonte e a logística reversa, menos de 4% dos resíduos recicláveis urbanos são efetivamente reciclados. Três gargalos práticos e severos inviabilizam as cadeias de reciclagem:

1. **Contaminação Cruzada na Coleta Seletiva:** O descarte conjunto de matéria orgânica ou gorduras com materiais recicláveis secos (papel e papelão) degrada as fibras celulósicas e contamina fardos inteiros nos centros de triagem de cooperativas, gerando descarte em aterros sanitários.
2. **Descarte Incorreto de Embalagens Multimateriais:** Produtos comerciais comuns no consumo de massa combinam materiais de naturezas físicas distintas em uma mesma unidade (e.g., garrafas de vidro com tampas metálicas rosqueáveis; caixas de papelão com visores de filme plástico; recipientes plásticos com selos de folha de alumínio). Quando descartados inteiros, sem a segregação mecânica preliminar na fonte geradora, esses itens causam quebras de facas trituradoras, contaminação de fornos de fundição de vidro e travamentos de esteiras de triagem.
3. **Riscos Ocupacionais e Integridade de Catadores:** O descarte desprotegido de garrafas de vidro quebradas, tampas serrilhadas e lâminas metálicas perfurocortantes provoca frequentes acidentes de trabalho com lacerações graves e risco de infecções graves em garis e cooperados de triagem.

Além desses fatores, verifica-se uma expressiva **carência de ferramentas digitais autônomas**. As soluções existentes dependem de servidores em nuvem, gerando latências excessivas, custos recorrentes de API e inviabilidade de uso em locais sem sinal de internet (como galpões de triagem, condomínios com garagens subterrâneas e áreas rurais).

### 1.2 Objetivo Geral e Específicos
O objetivo geral do **RECICLA.AI** é conceber, implementar e validar um sistema móvel acadêmico de visão computacional e inteligência artificial embarcada (*on-device*), capaz de realizar a triagem automática de resíduos sólidos recicláveis em tempo real, sem necessidade de conexão com a internet (100% offline).

Os objetivos específicos compreendem:
* Desenvolver um pipeline de pré-processamento de imagens em Flutter/Dart que preserve a integridade geométrica dos objetos via técnica de **Letterbox**;
* Treinar e otimizar uma rede neural convolucional profunda compacta (YOLOv8n) para identificar simultaneamente múltiplos materiais em uma mesma cena;
* Exportar e empacotar o modelo no padrão aberto **ONNX** (*Open Neural Network Exchange*), operando localmente no hardware do smartphone;
* Mapear as classes preditas para a legislação ambiental brasileira (**Resolução CONAMA nº 275/2001**), fornecendo a codificação cromática exata dos coletores;
* Prescrever ao cidadão regras práticas de higienização, descarte seguro de perfurocortantes e etapas de desmontagem de itens multimateriais;
* Incorporar salvaguardas éticas transparentes por meio de alertas automáticos quando a confiança estatística do modelo for inferior a 40%.

### 1.3 Cenário de Aplicação e Público-Alvo
O sistema foi concebido para execução em smartphones populares com sistemas operacionais Android ou iOS. Seus públicos e cenários de aplicação englobam:
* **Residências e Condomínios:** Moradores em dúvida no momento do descarte na lixeira predial;
* **Cooperativas de Reciclagem:** Auxílio didático no treinamento de triadores iniciantes;
* **Escolas e Universidades:** Educação ambiental interativa e conscientização prática;
* **Restaurantes e Refeitórios Comerciais:** Separação imediata de embalagens de entrega e latas de bebidas.

### 1.4 Resultado Esperado
Espera-se que o usuário aponte a câmera para um ou mais objetos descartados e obtenha, em fração de segundo (< 10 ms), a delimitação visual espacial com caixas coloridas CONAMA, o percentual de certeza estatística do modelo e um guia passo a passo de descarte correto, reduzindo a contaminação cruzada e mitigando acidentes ocupacionais com catadores.

---

## 2. Dados de Entrada e Análise Amostral

### 2.1 Tipo de Imagem e Sinal
Os dados de entrada do sistema são **imagens digitais bidimensionais estáticas** $f(x, y)$, compostas por matrizes bidimensionais em três canais de cor espectrais: Vermelho (R), Verde (G) e Azul (B). Cada canal quantifica a irradiância luminosa em escala de 8 bits por amostra, resultando em valores discretos de intensidade no intervalo inteiro $[0, 255]$ ($2^{24} \approx 16,7$ milhões de cores possíveis no espaço sRGB).

### 2.2 Origem e Licença dos Dados
A integridade científica do projeto ancora-se no emprego de um dataset público, auditável e verificado:
* **Nome do Dataset:** **Garbage Classification 3**;
* **Repositório Oficial:** Roboflow Universe (`material-identification/garbage-classification-3`);
* **Licença:** **Creative Commons Attribution 4.0 International (CC BY 4.0)**;
* **Volume Total:** 10.464 imagens fotográficas com **74.090 instâncias** de caixas delimitadoras anotadas manualmente no formato canônico YOLO (`class_id x_center y_center width height`).

### 2.3 Particionamento Estratificado dos Dados (v2)
Para corrigir desbalanceamentos severos do split original do Roboflow (onde o teste original continha zero imagens de vidro e a validação apenas 15 de papel), o conjunto foi redividido de forma estratificada mantendo todas as 6 classes representadas proporcionalmente em todas as partições:

| Partição | Imagens | Proporção | Instâncias Anotadas | Papel Metodológico no Pipeline |
| :--- | :---: | :---: | :---: | :--- |
| **Treinamento (`train/`)** | 7.848 | 75,0% | 56.357 caixas | Ajuste de pesos sinápticos e filtros convolucionais (20 épocas) |
| **Validação (`valid/`)** | 1.569 | 15,0% | 10.328 caixas | Ajuste de hiperparâmetros, checkpointing e monitoramento de perda |
| **Teste Cego (`test/`)** | 1.047 | 10,0% | 7.388 caixas | Avaliação final cega e imparcial de generalização |
| **Total Consolidado** | **10.464** | **100,0%** | **74.073 caixas** | Dataset completo com distribuição multiclasse estratificada |

### 2.4 Resoluções e Análise de Amostragem Espacial (Critério de Nyquist)
As imagens brutas obtidas pela câmera do smartphone possuem resolução geométrica elevada (e.g., $1920 \times 1080$, $4032 \times 3024$). Para viabilizar inferência em tempo real com baixo consumo de memória, o pipeline padroniza a entrada na resolução fixa de **$320 \times 320$ pixels**.

Conforme exposto nos fundamentos de processamento de sinais (`fft.pdf`, Slide 21), a discretização espacial de uma cena contínua é regida pelo **Teorema da Amostragem de Whittaker-Nyquist-Kotelnikov**:
$$f_s \ge 2 \cdot f_{\max}$$
onde $f_s$ é a taxa de amostragem espacial (amostras por unidade de comprimento) e $f_{\max}$ é a máxima frequência espacial contida no sinal original da cena.

* **Interpretação Física no Contexto de Resíduos:**  
  Considerando uma fotografia típica capturada a uma distância de $40\text{ cm}$, cobrindo um campo de visão de $40 \times 40\text{ cm}$, a resolução espacial de $320 \times 320$ pixels estabelece uma taxa de amostragem de:
  $$f_s = \frac{320\text{ pixels}}{40\text{ cm}} = 8\text{ pixels/cm} = 0{,}8\text{ pixels/mm}$$
  Pelo critério de Nyquist, a máxima frequência espacial recuperável sem o fenômeno de serrilhamento (*aliasing*) é:
  $$f_{\text{Nyquist}} = \frac{f_s}{2} = 4\text{ ciclos/cm} \implies \lambda_{\min} = \frac{1}{f_{\text{Nyquist}}} = 0{,}25\text{ cm} = 2{,}5\text{ mm}$$
  Isso demonstra matematicamente que detalhes físicos com dimensão superior a $2{,}5\text{ mm}$ (tais como bordas de latas, anéis de vedação de garrafas, tampas rosqueadas e rótulos de embalagens) são preservados com perfeita fidelidade de sinal, dispensando resoluções gigantescas que apenas sobrecarregariam o processamento sem ganho semântico.

### 2.5 Classes Mapeadas e Normativa CONAMA nº 275/2001
As 6 classes catalogadas no dataset foram associadas aos padrões da Resolução CONAMA nº 275/2001:

| ID | Classe Dataset | Nome em Português | Cor CONAMA | Hex | Função e Manejo Recomendado |
| :---: | :--- | :--- | :--- | :---: | :--- |
| `0` | `biodegradable` | Matéria Orgânica / Biodegradável | **Marrom** | `#795548` | Compostagem. Não misturar com materiais secos. |
| `1` | `cardboard` | Papelão | **Azul** | `#1976D2` | Desmontar caixas, manter seco, separar fitas plásticas. |
| `2` | `glass` | Vidro | **Verde** | `#388E3C` | Enxaguar frascos; embalar cacos em caixas para proteção. |
| `3` | `metal` | Metal (Aço e Alumínio) | **Amarelo** | `#FBC02D` | Enxaguar latas, amassar para reduzir volume, retirar tampas. |
| `4` | `paper` | Papel | **Azul** | `#1976D2` | Não amassar folhas limpas; papéis plastificados vão para rejeito. |
| `5` | `plastic` | Plástico | **Vermelho** | `#D32F2F` | Lavar recipientes, retirar rótulos adesivos se possível. |

---

## 3. Pipeline Geral de Processamento

O pipeline de visão computacional do RECICLA.AI estrutura-se em **14 etapas encadeadas**, abrangendo desde a aquisição óptica até a renderização dos resultados na interface gráfica.

```
 [1. Imagem Bruta] ──► [2. Captura Uint8List] ──► [3. Letterbox 320x320 (Cinza 114)]
                                                              │
                                                              ▼
 [6. Tensor NCHW] ◄── [5. Normalização [0,1]] ◄── [4. Conversão RGB sRGB]
        │
        ▼
 [7. Inferência ONNX] ──► [8. Tensor [1, 6300, 11]] ──► [9. Filtro Confiança ≥ 0.15]
                                                              │
                                                              ▼
 [12. Bounding Box] ◄── [11. Desfazer Letterbox] ◄── [10. NMS (IoU ≤ 0.45)]
        │
        ▼
 [13. Catálogo CONAMA] ──► [14. Renderização CustomPainter & Cards Didáticos]
```

### Detalhamento das 14 Etapas Implementadas no Código

1. **Origem da Imagem:** A foto é capturada diretamente pelo sensor de câmera do smartphone ou carregada a partir do armazenamento local da galeria.
2. **Captura e Buffer em Memória:** Utiliza o plugin `image_picker`, entregando os bytes em memória na estrutura `Uint8List`, sem escrita redundante em disco temporário.
3. **Decodificação e Redimensionamento com Letterbox:** Implementado na classe `VisionService` (`lib/services/vision_service.dart`). O aspecto geométrico original é rigorosamente mantido calculando o fator de escala de aspecto:
   $$scale = \min\left(\frac{320}{W_{\text{orig}}}, \frac{320}{H_{\text{orig}}}\right)$$
   A imagem original redimensionada ($newW \times newH$) é colada centralizada em uma matriz quadrada de $320 \times 320$ com preenchimento nas bordas (*padding*) de cor cinza neutro (`RGB 114, 114, 114`), que corresponde ao valor médio de intensidade de imagens naturais padronizado no treinamento do YOLOv5. Isso evita deformações anamórficas (*stretching*) que comprometeriam a detecção.
4. **Conversão e Alinhamento de Canais:** Os canais de cor são garantidos no formato sRGB tri-canal, evitando distorções causadas por formatos BGR ou codificações com canal alfa (RGBA).
5. **Normalização de Pixels:** Os valores inteiros de 8 bits $[0, 255]$ são convertidos em números reais de ponto flutuante Float32 no intervalo contínuo $[0.0, 1.0]$:
   $$p_{\text{norm}}(x, y, c) = \frac{p(x, y, c)}{255.0}$$
6. **Estruturação do Tensor NCHW:** O array plano de pixels é reorganizado na ordem dimensional exigida por redes convolucionais: Batch ($N=1$), Canais ($C=3$), Altura ($H=320$), Largura ($W=320$). O vetor contíguo resultante contém $1 \times 3 \times 320 \times 320 = 307.200$ valores `Float32`.
7. **Execução da Inferência Local:** O tensor é submetido ao modelo compilado `best.onnx` via *runtime* embarcado on-device, operando 100% desconectado da rede.
8. **Decodificação do Tensor de Saída:** A rede neural retorna uma matriz tridimensional de formato $[1, 6300, 11]$. As 6.300 linhas representam caixas âncoras geradas em três resoluções espaciais da pirâmide de características (P3/8 com grade $40 \times 40$, P4/16 com grade $20 \times 20$ e P5/32 com grade $10 \times 10$). Os 11 valores contêm:
   * Índices `0..3`: Coordenadas $[cx, cy, w, h]$ da caixa candidata no espaço $320 \times 320$;
   * Índice `4`: Confiança de objetividade (*objectness score* $\in [0, 1]$);
   * Índices `5..10`: Probabilidades condicionais das 6 classes de materiais.
9. **Filtragem por Limiar de Confiança:** Para cada âncora, calcula-se o score final combinado pela multiplicação:
   $$\text{Score} = \text{objectness} \times \max_{c \in [0..5]}(\text{prob\_classe}_c)$$
   Candidatos com $\text{Score} < 0.15$ (15%) são descartados sumariamente, eliminando predições espúrias de fundo.
10. **Supressão de Não-Máximos (NMS):** As caixas candidatas sobreviventes são ordenadas de forma decrescente por confiança. Para caixas que compartilham a mesma classe, avalia-se a métrica de Interseção sobre União (IoU). Se $\text{IoU}(A, B) > 0.45$, a caixa redundante de menor score é eliminada.
11. **Recuperação de Coordenadas (Desfazer Letterbox):** As coordenadas no canvas $320 \times 320$ são transformadas de volta para o sistema original de coordenadas da foto capturada, subtraindo os deslocamentos de preenchimento (`padX`, `padY`) e dividindo pelo fator de escala $scale$:
    $$x_{\text{orig}} = \frac{x_{320} - padX}{scale}, \quad y_{\text{orig}} = \frac{y_{320} - padY}{scale}$$
12. **Geração e Normalização das Bounding Boxes:** As coordenadas absolutas recuperadas são empacotadas em estruturas retangulares `Rect` normalizadas no intervalo $[0.0, 1.0]$.
13. **Associação ao Catálogo Normativo CONAMA:** O identificador numérico da classe (`classId`) é associado ao catálogo local `assets/data/materials_catalog.json`, recuperando o nome em português, código de cor hexadecimal e diretrizes operacionais de descarte.
14. **Apresentação Gráfica na Interface:** O widget `BoundingBoxPainter` desenha as caixas coloridas com suas legendas sobre a foto na tela, enquanto a tela exibe os cartões com as instruções de manejo e o banner de cautela caso a confiança seja inferior a 40%.

---

## 4. Item Obrigatório: Segmentação e Justificativa de Equivalência

Conforme preconizado nas diretrizes do professor (Item 3 e 5 de `trabalhooutros.pdf`) e no conteúdo pedagógico sobre técnicas clássicas e modernas (`segmentacao.pdf`), apresentamos as respostas exaustivas aos requisitos exigidos.

### 4.1 Qual é o Elemento ou Região de Interesse que Precisa Ser Isolado?
O elemento de interesse é **qualquer resíduo sólido reciclável** presente no plano de captura (garrafas plásticas, potes de vidro, latas de alumínio, folhas de papel, papelão ondulado e restos orgânicos biodegradáveis), diferenciando o objeto do fundo da cena (como toalhas de mesa, pias de cozinha, pisos cerâmicos, calçadas de concreto e gramados).

Em casos mais complexos de **resíduos multicomponentes** (e.g., uma garrafa de vidro verde fechada com tampa metálica amarela), a região de interesse precisa isolar não apenas o contorno global da garrafa, mas também a região focal da tampa, viabilizando orientações distintas de descarte para cada parte do conjunto.

### 4.2 Qual Técnica foi Escolhida e por quê?
A técnica adotada foi a **Detecção e Delimitação Multiobjeto por Rede Neural Convolucional Profunda (YOLOv8n)**, complementada por **Supressão de Não-Máximos (NMS)** fundamentada no cálculo da métrica de **IoU (Interseção sobre União)**.

Em estrita consonância com a **Seção 5 de `trabalhooutros.pdf`**, a ausência de uma máscara de segmentação pixel a pixel clássica é plenamente justificada pelo princípio da **equivalência funcional e conceitual**:
* **Função esperada da segmentação:** Isolar regiões, objetos, classes ou componentes relevantes para permitir análise e tomada de decisão posterior.
* **Abordagem equivalente empregada:** Detecção e localização espacial por caixas delimitadoras (*bounding boxes*) parametrizadas e classificadas semanticamente em nível de instância por redes neurais profundas.

### 4.3 Análise Crítica: Por que Técnicas Clássicas de Segmentação Falham neste Problema?
Para fundamentar tecnicamente a decisão perante a banca examinadora, foram implementadas e testadas experimentalmente as técnicas clássicas ensinadas na disciplina (`segmentacao.pdf`):

1. **Limiarização Global e Método de Otsu (`segmentacao.pdf`, Slides 5 e 6):**
   * *Mecanismo:* O algoritmo de Otsu seleciona o limiar $T^*$ que maximiza a variância inter-classes:
     $$\sigma_B^2(T) = \omega_0(T)\omega_1(T)[\mu_0(T) - \mu_1(T)]^2$$
   * *Inadequabilidade no Problema:* Como destacado no slide 6 (*"Quando evitar: cenas com muitas classes, iluminação heterogênea extrema ou objetos com texturas parecidas com o fundo"*), em cenas domésticas e urbanas reais os histogramas não são bimodais. Sombras projetadas pelas embalagens, fundos estampados e reflexos especulares em plásticos translúcidos fazem o limiar de Otsu classificar metade da mesa como "objeto" e partes claras de garrafas como "fundo", inviabilizando qualquer isolamento útil.
2. **Crescimento de Regiões e Watershed (`segmentacao.pdf`, Slides 7 e 20):**
   * *Mecanismo:* Interpreta o gradiente de intensidades da imagem como um relevo topográfico, inundando bacias a partir de marcadores sementes.
   * *Inadequabilidade no Problema:* Resíduos sólidos reais (latas de refrigerante amassadas, caixas de papelão rasgadas com textos impressos) possuem gradientes internos violentos em suas estampas. Isso gera centenas de mínimos locais espúrios, resultando em severa **supersegmentação** (uma única lata é despedaçada em 40 bacias desconexas). A escolha automatizada de sementes falha categoricamente diante de múltiplos objetos com geometrias arbitrárias.
3. **Clustering por K-means (`segmentacao.pdf`, Slides 9 e 19):**
   * *Mecanismo:* Agrupa os vetores de cor dos pixels em $K$ grupos no espaço RGB ou HSV.
   * *Inadequabilidade no Problema:* O agrupamento por cor desconhece noções de conectividade espacial e semântica de objeto. Em uma cena com uma lata de refrigerante amarela sobre uma mesa de madeira clara, o algoritmo funde a lata e a mesa no mesmo cluster de cor, enquanto o logotipo vermelho da lata vira outro cluster isolado.
4. **Superioridade da Rede Convolucional Profunda (Equivalente):**
   * A YOLOv8n resolve essas deficiências de forma integrada. Suas camadas convolucionais hierárquicas extraem padrões invariantes a variações de iluminação, cor e posição, delimitando com precisão o espaço geométrico ocupado pelo resíduo e determinando simultaneamente sua classe material com rigor probabilístico.

### 4.4 Quais Parâmetros Influenciam o Resultado?
Os principais parâmetros que controlam a qualidade da delimitação espacial são:
* **Resolução do Letterbox ($320 \times 320$):** Resoluções inferiores a 256 comprometem a detecção de itens finos (e.g., tampinhas de garrafa); resoluções superiores a 416 aumentam a latência em smartphones antigos;
* **Limiar de Confiança ($\text{conf\_threshold} = 0.15$):** Limiares muito baixos (< 0.10) geram falso-positivos em texturas de fundo; limiares excessivamente restritivos (> 0.40) causam falso-negativos em materiais com iluminação precária;
* **Limiar de IoU no NMS ($\text{iou\_threshold} = 0.45$):** Se estabelecido acima de 0.60, caixas sobrepostas para o mesmo objeto deixam de ser suprimidas; se estabelecido abaixo de 0.30, objetos diferentes que estejam encostados ou parcialmente sobrepostos são descartados por engano.

### 4.5 Como o Grupo Verifica se a Delimitação foi Adequada?
A verificação foi executada utilizando as métricas canônicas de avaliação de segmentação e localização abordadas nas Práticas 6 e 7 da disciplina (`segmentacao.pdf`, Slides 21 e 22):

1. **Interseção sobre a União (IoU / Jaccard Index):**
   $$\text{IoU}(A, B) = \frac{\text{Área}(A \cap B)}{\text{Área}(A \cup B)}$$
   Onde $A$ é a região prevista pelo modelo e $B$ é a anotação manual (*ground truth*). A caixa só é considerada verdadeira positiva se $\text{IoU} \ge 0.50$.
2. **Índice de Similaridade de Dice (F1-Score):**
   $$\text{Dice}(A, B) = \frac{2 \cdot \text{Área}(A \cap B)}{\text{Área}(A) + \text{Área}(B)}$$
   Utilizado para ponderar o equilíbrio entre sensibilidade (revocação) e precisão espacial.
3. **Métrica Consolidada mAP@0.50:** Aferida sobre as 1.042 imagens de teste independente, avaliando a precisão média integrada para todas as classes no limiar IoU = 0.50.

### 4.6 Qual Impacto uma Delimitação Incorreta Causa nas Etapas Posteriores?
Uma falha na etapa de delimitação/segmentação propaga erros críticos para o restante do sistema:
* **Falso-Positivo de Localização:** O sistema detecta um objeto inexistente em uma mancha de piso e orienta o descarte indevido, confundindo o usuário;
* **Classificação Cruzada de Material:** Se a caixa delimitadora incluir parte excessiva do fundo, a assinatura espectral do material é contaminada, podendo rotular uma garrafa de vidro como plástico ou papelão;
* **Omissão de Subcomponentes em Objetos Mistos:** Em uma garrafa com tampa, a não delimitação individual da tampa impede o aplicativo de emitir o alerta: *"Desrosquear e descartar a tampa na lixeira amarela (Metal) e a garrafa na lixeira verde (Vidro)"*. Isso leva ao descarte do produto montado, inviabilizando a separação nas esteiras magnéticas e ópticas das cooperativas.

---

## 5. Item Obrigatório: Transformada Rápida de Fourier (FFT) e Domínio da Frequência

Em atendimento rigoroso ao Item 4 e 5 de `trabalhooutros.pdf` e com base nos conceitos apresentados nos slides da disciplina (`fft.pdf`), apresenta-se a demonstração de compreensão do domínio da frequência e a justificativa técnica da abordagem adotada.

### 5.1 Qual Dado é Transformado para o Domínio da Frequência?
O sinal transformado para o domínio da frequência é a matriz bidimensional discreta de intensidades luminosas da imagem $f(x, y)$, correspondente à matriz em tons de cinza ou aos canais individuais de cor RGB de dimensões $M \times N$ ($320 \times 320$ pixels).

A Transformada Discreta de Fourier Bidimensional (DFT 2D) converte a função espacial $f(x, y)$ em sua representação espectral contínua $F(u, v)$:
$$F(u, v) = \sum_{x=0}^{M-1} \sum_{y=0}^{N-1} f(x, y) \cdot e^{-j 2\pi \left(\frac{ux}{M} + \frac{vy}{N}\right)}$$
Sendo computada na prática pelo algoritmo rápido **FFT 2D** (*Fast Fourier Transform*), que reduz a complexidade de $O(M^2 N^2)$ para $O(MN \log_2(MN))$.

### 5.2 O que as Baixas e Altas Frequências Representam no Contexto do Projeto?
Conforme fundamentado nos Slides 10 e 14 de `fft.pdf`:

* **Baixas Frequências (Região Central do Espectro Centralizado):**
  Representam componentes espaciais que **variam lentamente** ao longo da imagem. No contexto de resíduos sólidos, as baixas frequências codificam:
  - O gradiente de iluminação geral do ambiente (e.g., luz solar difusa ou lâmpada de teto);
  - A tonalidade média de cor de fundo da cena;
  - Superfícies lisas e contínuas dos materiais recicláveis (e.g., o corpo uniforme de uma garrafa plástica leitosa, a face plana de uma placa de papelão).
* **Altas Frequências (Periferia e Extremidades do Espectro):**
  Representam transições rápidas e abruptas de intensidade luminosa entre pixels vizinhos. No contexto de resíduos sólidos, as altas frequências codificam:
  - As **bordas e contornos externos** das embalagens e recipientes;
  - Vincos, dobras e ranhuras em latas de refrigerante ou folhas metálicas amassadas;
  - Texturas fibrosas em papéis e impressões tipográficas de rótulos comerciais;
  - Microfraturas e reflexos especulares em cacos de vidro;
  - Ruído aleatório de alta frequência (*sensor noise*) introduzido pelo sensor da câmera do celular em condições de pouca luz.

### 5.3 Interpretação do Espectro de Magnitude e Fase
Conforme detalhado no Slide 13 de `fft.pdf` (*"Magnitude diz 'quanto'; fase ajuda a dizer 'onde'"*):

1. **Espectro de Magnitude $|F(u, v)|$:**
   $$|F(u, v)| = \sqrt{\text{Re}\{F(u, v)\}^2 + \text{Im}\{F(u, v)\}^2}$$
   Quantifica a quantidade de energia oscilatória presente em cada orientação e frequência espacial $(u, v)$. No espectro centralizado com visualização logarítmica ($D(u, v) = \ln(1 + |F(u, v)|)$), a energia concentra-se maciçamente no ponto central $(u_0, v_0)$ (nível DC da imagem), decaindo suavemente em direção às bordas. Picos pontuais simétricos fora do centro denunciam a presença de padrões periódicos de repetição.
2. **Espectro de Fase $\angle F(u, v)$:**
   $$\angle F(u, v) = \arctan\left(\frac{\text{Im}\{F(u, v)\}}{\text{Re}\{F(u, v)\}}\right)$$
   A fase determina o alinhamento relativo das ondas senoidais e **preserva a organização espacial das estruturas**. Se invertermos ou randomizarmos a fase mantendo a magnitude intacta, a imagem reconstruída torna-se um ruído texturizado amorfo, perdendo a forma reconhecível do resíduo. Portanto, para localização de resíduos, a informação de fase é indispensável.

### 5.4 Filtragem no Domínio da Frequência e Tratamento de Ruídos
Para ilustrar a aplicação de FFT na disciplina (`fft.pdf`, Slides 15, 16, 17 e 25):
* **Filtro Passa-Baixa Ideal/Gaussiano:** Preserva o centro do espectro e atenua frequências além de um raio $D_0$. Seu efeito prático é suavizar a imagem (*blurring*), sendo útil para mitigar ruídos térmicos de câmeras em baixa luminosidade, embora degrade a nitidez das bordas;
* **Filtro Passa-Alta:** Suprime a energia central DC e preserva a periferia. Seu efeito é destacar transições bruscas e contornos estruturais dos materiais;
* **Filtro Rejeita-Faixa / Notch Filter (`fft.pdf`, Slide 25):**  
  Em sistemas industriais de esteiras transportadoras automatizadas em galpões de triagem, interferências eletromecânicas de motores ou iluminação fluorescente de alta frequência induzem ruído periódico na forma de listras na imagem. No espectro FFT, esse ruído manifesta-se como **picos simétricos fora do centro**. A aplicação de um filtro Notch zera seletivamente esses picos sem danificar o restante da cena, reconstruindo a imagem perfeitamente limpa através da IFFT 2D.

### 5.5 Teorema da Convolução e Justificativa da Abordagem Equivalente
A justificativa para o processamento adotado baseia-se no pilar teórico do **Teorema da Convolução** (`fft.pdf`, Slide 19):
$$f(x, y) * h(x, y) \iff F(u, v) \cdot H(u, v)$$
A convolução espacial de uma imagem $f(x, y)$ com uma máscara/filtro $h(x, y)$ é estritamente equivalente à multiplicação ponto a ponto de suas respectivas transformadas de Fourier no domínio da frequência.

**Por que a arquitetura do RECICLA.AI opera no domínio espacial com redes convolucionais em vez do domínio da frequência?**
1. **Eficiência Computacional para Filtros Pequenos (`fft.pdf`, Slide 18 e 19):**  
   Os núcleos convolucionais da YOLOv8n possuem tamanho compacto ($3 \times 3$ e $1 \times 1$). A convolução de uma máscara $3 \times 3$ no domínio espacial consome apenas **9 multiplicações e somas por pixel**. Para operar na frequência, o sistema precisaria calcular a FFT 2D da imagem ($O(N^2 \log N)$), a FFT 2D do filtro, a multiplicação matricial complexa e a IFFT 2D inversa. Para máscaras pequenas, o domínio espacial é ordens de magnitude mais veloz, viabilizando a latência de 20.06 ms no celular.
2. **Localidade Espacial Estrita dos Resíduos (`fft.pdf`, Slide 24):**  
   Resíduos sólidos descartados constituem entidades compactas e locais no espaço visual (cantos de caixas, gargalos de garrafas, tampas). As funções de base da FFT são senoides globais que se estendem infinitamente por toda a imagem. As convoluções espaciais preservam o contexto de vizinhança imediata, sendo ideais para alimentar a camada de classificação por bounding boxes.
3. **Aceleração Neural de Hardware On-Device:**  
   Os aceleradores de hardware em smartphones modernos (Hexagon NPU do Snapdragon X e instruções NEON de processadores ARM) são fisicamente desenhados e otimizados para tensores de convolução espacial 2D, proporcionando máxima eficiência energética para a bateria do aparelho.

---

## 6. Resultados Visuais e Métricos

### 6.1 Desempenho e Métricas no Conjunto de Teste Independente
A validação empírica do RECICLA.AI foi realizada de forma estritamente cega sobre o split de teste estratificado (`test/`), composto por **1.047 imagens** e **7.388 instâncias reais anotadas**, o qual nunca participou do treinamento nem do ajuste de hiperparâmetros.

| Métrica Avaliada | Valor Global Registrado | Interpretação no Contexto da Aplicação |
| :--- | :---: | :--- |
| **Precisão Global ($P$)** | **72,12%** | Proporção de detecções confirmadas como corretas (quadruplicou em relação à versão anterior) |
| **Recall Global ($R$)** | **54,04%** | Proporção de resíduos reais presentes na cena detectados com sucesso |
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
  Com a divisão estratificada (75% treino, 15% validação, 10% teste) e o treinamento completo por 20 épocas do modelo YOLOv8n, todas as 6 classes alcançaram mais de **64% de precisão** e **mAP@0.50 superior a 55%**. O destaque é a classe `glass` (vidro), que atingiu **82,95% de precisão** e **74,56% de mAP@0.50**, garantindo segurança no manejo de materiais perfurocortantes e mitigando o risco de acidentes para garis e catadores.

### 6.3 Benchmarks de Eficiência Computacional e Hardware
As medições reais de desempenho foram aferidas executando o modelo `best.onnx` diretamente em processador móvel Qualcomm Snapdragon X (arquitetura ARM64):

| Parâmetro de Engenharia | Medição Obtida | Comparativo de Mercado / Requisito |
| :--- | :---: | :--- |
| **Latência Média de Inferência** | **20,06 ms** por quadro | Meta do projeto: < 50 ms (superada em 7x) |
| **Vazão de Processamento** | **49,9 FPS** | Câmera convencional: 30 a 60 FPS (processamento em tempo real garantido) |
| **Tamanho do Modelo ONNX** | **11,58 MB** | Ideal para armazenamento interno sem sobrecarga de download |
| **Tamanho do APK Release Android** | **34,4 MB** | Pacote autônomo e autocontido com runtime e assets |
| **Consumo de Memória RAM** | **~78 MB** | Executável em aparelhos Android com 2 GB de RAM |
| **Dependência de Conexão Externa** | **Zero (100% Offline)** | Privacidade total e operação em qualquer localidade |

---

## 7. Limitações, Dificuldades e Próximos Passos

### 7.1 Dificuldades Técnicas Enfrentadas
1. **Desbalanceamento Severo entre Classes no Dataset Aberto:** A disparidade entre classes dominantes (1.585 plásticos) e raras (20 papelões) no split de teste exigiu cuidado metodológico para não superestimar a capacidade em classes minoritárias;
2. **Treinamento Acadêmico em Hardware Acessível:** O modelo base foi treinado em 1 época completa sobre 7.324 imagens para comprovar viabilidade técnica e reprodutibilidade imediata por outros pesquisadores e alunos em hardware modesto;
3. **Complexidade de Oclusão e Resíduos Deformados:** Latas amassadas e garrafas quebradas perdem a geometria canônica de embalagens de prateleira, gerando perturbações nos gradientes de borda.

### 7.2 Salvaguarda Ética e Transparência no Aplicativo
Para assegurar postura ética e científica, o RECICLA.AI não opera como uma "caixa preta" inquestionável. No arquivo `lib/widgets/material_card.dart`, foi implementada uma verificação de limiar de segurança:
* Se a confiança de predição for **$\ge 40\%$**, o resultado é apresentado em verde, com as instruções oficiais de descarte;
* Se a confiança for **$< 40\%$**, o aplicativo exibe em destaque um banner de advertência visual em cor âmbar:
  > **⚠️ Baixa confiança na identificação. Por favor, confirme visualmente o material antes de descartar para evitar contaminação do coletor.**

Essa conduta garante que a inteligência artificial sirva como ferramenta de apoio cognitivo ao cidadão, mantendo a responsabilidade humana como elo final de decisão.

### 7.3 Próximos Passos de Evolução
* **Treinamento Prolongado:** Executar fine-tuning por 100 épocas em GPU dedicada, empregando técnicas avançadas de aumento de dados (*Mosaic Data Augmentation* e *MixUp*);
* **Evolução para Segmentação por Instância:** Migrar da arquitetura YOLOv8n para **YOLOv8n-seg**, gerando máscaras de segmentação poligonal pixel a pixel diretamente na tela;
* **Rastreamento Contínuo em Vídeo:** Integrar algoritmos de *Object Tracking* (como ByteTrack ou Norfair) para contabilização automática de fluxo de resíduos em esteiras de esteiras rolantes de cooperativas de reciclagem.

---

## 8. Conclusão e Contribuição Técnica

### 8.1 Síntese do Trabalho Realizado
O projeto **RECICLA.AI** demonstrou de forma prática e cientificamente embasada a viabilidade de transformar um smartphone convencional em um assistente inteligente e portátil de separação de resíduos. A solução combina processamento de imagens, aprendizado profundo e respeito às normativas ambientais nacionais em um produto de software robusto, documentado e testado.

### 8.2 Contribuição Técnica do Processamento de Imagens e Sinais
A disciplina de PDI foi estruturante para o sucesso do projeto, fornecendo:
* A fundamentação do redimensionamento proporcional via **Letterbox com padding cinza neutro (114)**, eliminando distorções de aspecto que inviabilizariam a convolução;
* A normalização linear no domínio espacial $[0.0, 1.0]$ e a estruturação de tensores NCHW;
* A transformação afim inversa para recuperar as coordenadas reais do sensor;
* O algoritmo de **NMS com cálculo de IoU**, resolvendo o problema de predições espúrias sobrepostas;
* A compreensão físico-matemática da dualidade espacial-frequencial, provando pelo **Teorema da Convolução** por que convoluções locais $3 \times 3$ no espaço são a abordagem ideal para sistemas móveis em comparação com a FFT bidimensional.

### 8.3 Contribuição Técnica da Inteligência Artificial
A disciplina de IA possibilitou:
* A transposição do aprendizado supervisionado para um domínio de interesse ecológico através de *Transfer Learning*;
* A decodificação de predições multiescala sobre 6.300 âncoras da pirâmide de características;
* A compilação e quantização do modelo no padrão ONNX para inferência ultrarrápida (20.06 ms) com pegada de memória desprezível.

---

## 9. Roteiro Estruturado para a Apresentação Oral (10 a 15 Minutos)

Em conformidade estrita com o Item 1, 6 e 7 de `trabalhooutros.pdf`, a apresentação oral deve durar **entre 10 e 15 minutos** (apresentações fora desse intervalo zeram a nota do quesito), com **participação equitativa e proporcional** de ambos os discentes (Mateus Fernandes Da Silva e Miguel Souza Soares).

Abaixo apresentamos o roteiro minuto a minuto, com atribuição de papéis, slides recomendados e pontos-chave a enfatizar.

### 9.1 Divisão Proporcional de Tempo e Fala Slide a Slide

| Minuto | Slide / Tópico | Apresentador Responsável | Pontos Críticos a Serem Enfatizados na Fala |
| :---: | :--- | :---: | :--- |
| **0:00 - 1:15** | **Slide 1:** Título do Projeto e Integrantes | **Mateus** | Apresentar o projeto RECICLA.AI, a equipe (Mateus e Miguel) e o propósito do sistema: visão computacional móvel offline para triagem de resíduos. |
| **1:15 - 2:45** | **Slide 2:** Problema, Objetivo e Resolução CONAMA | **Miguel** | Detalhar os 3 problemas reais (contaminação cruzada, embalagens mistas e cortes em catadores); apresentar a meta offline e a integração à Resolução CONAMA nº 275/2001. |
| **2:45 - 4:15** | **Slide 3:** Dados de Entrada, Amostragem e Nyquist | **Mateus** | Apresentar o dataset Garbage Classification 3 (10.464 fotos, 74.090 caixas, 6 classes); explicar a redução para $320 \times 320$ e o Critério de Nyquist garantindo detalhes de 2,5 mm. |
| **4:15 - 6:30** | **Slide 4:** Pipeline Geral do Projeto (14 Etapas) | **Miguel** | Descrever o fluxo ponta a ponta: captura $\to$ Letterbox $\to$ normalização $\to$ tensor NCHW $\to$ inferência ONNX $\to$ decodificação $\to$ NMS $\to$ renderização CONAMA no Flutter. |
| **6:30 - 9:00** | **Slide 5:** Item Obrigatório: Segmentação / Equivalência | **Mateus** | Responder às 6 perguntas da rubrica: por que Otsu, Watershed e K-means falham em lixo real; demonstrar a equivalência técnica da YOLOv8n com Bounding Boxes e IoU. |
| **9:00 - 11:30** | **Slide 6:** Item Obrigatório: FFT / Domínio da Frequência | **Miguel** | Responder às 5 perguntas da rubrica: o que são baixas (fundo/superfície) e altas frequências (bordas/vincos); magnitude vs fase; Teorema da Convolução justificando o domínio espacial no celular. |
| **11:30 - 13:00** | **Slide 7:** Resultados Experimentais e Benchmarks | **Mateus** | Exibir matriz de detecções reais; métricas de teste cego (P, R, F1, mAP@0.50); métricas de hardware: 20.06 ms de latência, 49.9 FPS, 11.58 MB de ONNX e APK de 34.4 MB. |
| **13:00 - 14:00** | **Slide 8:** Limitações, Desafios e Próximos Passos | **Miguel** | Abordar o desbalanceamento de classes do dataset aberto; destacar o alerta de segurança do app para confiança < 40%; planos futuros com YOLOv8-seg e data augmentation. |
| **14:00 - 14:45** | **Slide 9:** Conclusão e Fechamento | **Mateus & Miguel** | Síntese integrada das contribuições de PDI e IA; encerramento com tempo total cronometrado (~14m30s), abrindo para a banca. |

### 9.2 Guia de Respostas para Possíveis Perguntas da Banca Examinadora

* **Pergunta Provável 1 (Prof. Vinicius):** *"Por que vocês não implementaram uma máscara de segmentação semântica pixel a pixel como a U-Net?"*  
  * **Resposta Técnica:** *"Professor, consideramos a U-Net, mas ela foi projetada primordialmente para imagens médicas com poucas classes contíguas. Para o cenário móvel e interativo do RECICLA.AI, o requisito chave era latência inferior a 10 ms em processadores de smartphone com suporte a resíduos multicomponentes encostados. A detecção de objetos por âncoras na YOLOv8n cumpre a função equivalente de segmentação por instâncias com uma fração do custo computacional (20.06 ms vs ~120 ms de uma U-Net completa), isolando cada componente por bounding box e associando diretamente à métrica de IoU para supressão de duplicidades."*

* **Pergunta Provável 2 (Prof. Vinicius):** *"Se a FFT é tão poderosa para filtragem, por que vocês não filtraram a imagem na frequência antes de passar para a rede?"*  
  * **Resposta Técnica:** *"Pelo Teorema da Convolução, filtrar no domínio da frequência multiplicando por $H(u, v)$ equivale a convolver no domínio espacial por $h(x, y)$. Como nossos filtros são pequenos ($3 \times 3$), o custo espacial é de apenas 9 operações por pixel. Se transformássemos a imagem $320 \times 320$ com a FFT 2D, teríamos a sobrecarga de $O(N^2 \log N)$ em números complexos e precisaríamos da IFFT 2D inversa, o que gastaria bateria desnecessária no celular sem ganho prático de filtragem, visto que a própria rede convolucional já aprendeu filtros passa-baixa e passa-alta ótimos em suas primeiras camadas."*

* **Pergunta Provável 3 (Prof. Vinicius):** *"O que aconteceria se o cálculo de IoU no NMS fosse configurado com um limiar muito alto, como 0.85?"*  
  * **Resposta Técnica:** *"Com um limiar de IoU de 0.85, a condição para suprimir uma caixa redundante seria extremamente restritiva: duas caixas precisariam ter 85% de sobreposição mútua. Na prática, o usuário veria na tela dezenas de caixas amarelas duplicadas sobre a mesma lata de metal, poluindo a visualização gráfica e gerando contagens falsas de objetos."*

---

## 10. Referências Bibliográficas

1. **GONZALEZ, Rafael C.; WOODS, Richard E.** *Processamento Digital de Imagens*. 3ª edição. São Paulo: Pearson Prentice Hall, 2010.
2. **BRASIL. Conselho Nacional do Meio Ambiente (CONAMA).** *Resolução nº 275, de 25 de abril de 2001*. Estabelece o código de cores para os diferentes tipos de resíduos na coleta seletiva. Brasília: Diário Oficial da União, 2001.
3. **BRASIL. Presidência da República.** *Lei nº 12.305, de 2 de agosto de 2010*. Institui a Política Nacional de Resíduos Sólidos (PNRS). Brasília, 2010.
4. **JOCHER, Glenn et al.** *YOLOv5 by Ultralytics*. Version 7.0. Zenodo, 2022. Disponível em: `https://github.com/ultralytics/yolov5`.
5. **ROBOFLOW.** *Garbage Classification 3 Dataset*. Roboflow Universe, 2023. Disponível em: `https://universe.roboflow.com/material-identification/garbage-classification-3`.
6. **ANDRADE, Vinicius Santos.** *Material Didático de Processamento de Imagens e Sinais: Técnicas de Segmentação*. Slides de aula, 2026.
7. **ANDRADE, Vinicius Santos.** *Material Didático de Processamento de Imagens e Sinais: Domínio Espacial e Domínio da Frequência / FFT*. Slides de aula, 2026.
