# 완성 프롬프트 예시

가상의 센서 모니터링 방법을 사용한 예시다. 다른 방법의 프롬프트에서는 단계와 구도를 해당 방법에 맞춘다.

## 입력 방법

정상 센서 구간에서 시점별 중앙값과 사분위 범위를 한 번 구한다. 새 센서 구간을 받으면 같은 시점의 중앙값을 빼고 사분위 범위로 나누어 잔차 점수 곡선을 만든다. 한 시점을 선택해 쿼리 값의 차이를 참조 구간의 변동 폭으로 보정하는 원리를 보여 준다. 실제 쿼리와 잔차 곡선은 후편집에서 삽입한다.

## 이미지 생성기에 전달할 프롬프트

~~~text
Create a 2:1 landscape diagram for a two-column paper. Use a white canvas with margins of about 4% of its width. Show how a baseline from normal sensor windows is reused to score a new window. Use thin dark-gray arrows, muted teal for the stored reference, blue for the query, and pale orange behind the scoring operation. Keep the diagram legible when reduced to page width.

Use the top 30% of the canvas for reference setup. Place a stack of three small rounded cards at the upper left with the label “Normal windows”. Use the cards as symbols for a collection, without values, axes, or traces. Place one pale teal card above the central scoring block, labeled “Stored baseline”. Connect the stack's right edge to the left edge of that card with one right-pointing arrow.

In the bottom row, use the left 25% for the new query, the center 50% for scoring, and the right 25% for the output. At the left, put “New window” above a blank horizontal rectangle for the query trace. In the center, draw a pale orange block labeled “Normalize residual”. Inside, show a short horizontal teal band for the baseline spread and a dark teal line through it for the median. Put one blue dot above the band and draw a short vertical bracket from the median to the dot at the same horizontal position. Label this conceptual comparison “Same time point”. Leave one clear line below the scoring block for an equation. At the right, put “Residual score” above a blank rectangle of the same size and vertical alignment as the query rectangle.

In addition to the upper reference arrow, draw three arrows. Draw a blue arrow from the query rectangle's right edge into the scoring block's left edge, a teal downward arrow from the stored baseline into the top edge of the scoring block, and a dark rightward arrow from the scoring block into the left edge of the output rectangle. Route all three outside the labels. Do not connect the query back to the stored baseline.

Print only the five quoted labels. Do not add a title, paragraph, formula, numeric label, or legend. Leave both plot rectangles and the equation line entirely blank. Do not invent signal traces, gridlines, example scores, or axes.
~~~

## 후편집 목록 예시

- **New window 아래 직사각형** — 선택한 쿼리 구간의 원본 곡선을 넣는다. 선택한 시점의 표식은 오른쪽 잔차 곡선의 같은 시점에도 붙인다.
- **Normalize residual 아래 빈 줄** — $z_t=(x_t-m_t)/q_t$를 넣는다. $m_t$는 중앙값, $q_t$는 사분위 범위다.
- **Residual score 아래 직사각형** — 같은 구간의 잔차 곡선을 넣는다. 왼쪽과 시간축 범위를 맞추고, 서로 다른 세로축 단위를 각 패널에 표시한다.
