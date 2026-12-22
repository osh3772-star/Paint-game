# 캐릭터·무기 메시 제작 명세서

2026-12-22 · 제작 도구 TRELLIS.2 권장 · 총 29개 메시

## 먼저 해 주실 일

**1차만 먼저 뽑아 주세요. 그림 4장, 메시 3개입니다.** 포포 한 명을 게임에 넣어 움직이는 모습까지 확인한 뒤 나머지를 진행합니다.

1. `CON_Popo` 프롬프트로 전신 그림을 여러 장 뽑고 마음에 드는 한 장을 고릅니다. 여기서 호감이 안 가면 3D로 가지 않습니다.
2. 고른 그림을 참고 이미지로 넣고 `CHR_Popo_Body`, `CRS_Popo`, `TOP_Hoodie` 그림을 한 장씩 만듭니다.
3. 그림마다 TRELLIS.2를 시드 3개로 돌립니다.
4. 아래 폴더에 넣고 알려 주시면 제가 고르고 이어서 작업합니다.

```text
JellyDrift/IncomingCrew/<ID>/ref.png
JellyDrift/IncomingCrew/<ID>/seed1.glb  seed2.glb  seed3.glb
```

## 나누는 일

| 생성 도구 | 제가 하는 일 |
|---|---|
| 형태와 기본 질감 | 폴리곤 줄이고 정리, UV와 텍스처 다시 굽기 |
| 몸·볏·옷·무기를 각각 따로 | 크기 맞추기, 서로 끼워 맞추기 |
| | 뼈 32개 리깅, 손 쥐기와 표정, 볏 흔들림 |
| | 눈·입 그리기, 팀 색 셰이더, 게임 연결과 성능 확인 |

## TRELLIS.2 설정

- 해상도는 1024 이상, 가능하면 1536.
- `decimation_target` 500,000 이상, `texture_size` 4096. **줄이지 않은 원본 GLB**로 주세요. 폴리곤은 제가 줄입니다.
- 입력 그림은 1024 × 1024 이상, 흰 배경 또는 투명 배경.

훈위안 3D 2.1은 쓰지 않는 쪽을 권합니다. [공식 라이선스](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1/blob/main/LICENSE)가 유럽연합·영국·**대한민국**을 사용 지역에서 빼고, 그 지역에서는 결과물을 쓰거나 보여 주는 것도 허락하지 않습니다. TRELLIS.2 모델은 MIT 라이선스입니다.

## 공통 규칙

지난 트렐리스 캐릭터는 팔이 가슴과 무기에 붙어 나와서 리깅 때 어깨가 벌어졌습니다. 아래는 그걸 막는 조건입니다.

- **한 그림에 한 물건.** 몸, 볏, 옷, 무기를 합치지 않습니다.
- **A 자세.** 팔은 몸에서 45도, 다리 사이는 벌리고, 손은 비웁니다. 팔과 몸통 사이로 흰 배경이 보여야 합니다.
- **몸의 얼굴은 비웁니다.** 눈과 입이 새겨지면 표정을 움직일 수 없습니다.
- **볏은 흰색**, 옷과 무기의 **팀 색 부분은 자홍색 `#FF00FF`** 로 칠합니다. 게임에서 이 자리에 팀 색이 들어갑니다.
- 얇은 천이나 머리카락 가닥 대신 두껍고 둥근 덩어리로 만듭니다.
- 기존 게임 캐릭터나 무기 그림은 참고 이미지로 넣지 않습니다. 오징어·문어, 눈 주변 검은 띠, 뾰족한 귀가 나오면 버리고 다시 뽑습니다.

## 받으면 확인할 것

- 팔과 몸통, 손가락 사이, 두 다리가 떨어져 있는가
- 볏과 옷의 안쪽이 비어 있는가 (막혀 있어도 겉모양이 좋으면 제가 파낼 수 있습니다)
- 뒷면이 뭉개지지 않았는가
- 앞모습이 고른 그림과 같은 인상인가

치수는 제가 맞추므로 비율만 맞으면 됩니다. 몸·옷·무기의 값은 현재 게임 모델을 잰 크기이고, 볏의 값은 목표 크기입니다.

## 1차 · 포포 시험 제작

| ID | 무엇 | 폭 × 깊이 × 높이 (m) | 게임용 삼각형 | 꼭 지킬 것 |
|---|---|---|---:|---|
| CON_Popo | 포포 전신 시안 (그림만, 3D 변환 안 함) | - | - | 이 그림이 마음에 들어야 다음으로 갑니다. 얼굴 그림체의 기준도 됩니다. |
| CHR_Popo_Body | 포포 몸 (머리카락 없음, 얼굴 비움) | 1.17 × 0.42 × 1.56 | 16,000 | 얼굴에 눈·입이 없어야 합니다. 표정은 제가 게임에서 그립니다. |
| CRS_Popo | 포포 볏 (머리에 쓰는 부분만) | 0.72 × 0.70 × 0.62 | 12,000 | 속이 빈 헬멧처럼 나와야 머리에 씌울 수 있습니다. 흰색으로 뽑으면 게임이 팀 색을 입힙니다. |
| TOP_Hoodie | 후드 상의 (옷만) | 0.94 × 0.39 × 0.47 | 7,000 | 사람 없이 옷만, 소매 구멍과 목 구멍이 뚫려 있어야 합니다. |

## 2차 · 두루, 미루, 잠수 폼, 동행

| ID | 무엇 | 폭 × 깊이 × 높이 (m) | 게임용 삼각형 | 꼭 지킬 것 |
|---|---|---|---:|---|
| CHR_Duru_Body | 두루 몸 | 1.17 × 0.42 × 1.56 | 16,000 | 포포 몸과 같은 조건. 조금 더 단단한 체형. |
| CRS_Duru | 두루 볏 | 0.76 × 0.72 × 0.66 | 12,000 | 포포 볏과 같은 조건. |
| CHR_Miru_Body | 미루 몸 | 1.17 × 0.42 × 1.56 | 16,000 | 포포 몸과 같은 조건. 가늘고 긴 체형. |
| CRS_Miru | 미루 볏 | 0.98 × 0.66 × 0.86 | 13,000 | 포포 볏과 같은 조건. 양옆 자락이 몸에 닿지 않게. |
| FRM_Slug | 잠수 폼 (갯민숭달팽이) | 0.70 × 1.10 × 0.42 | 5,000 | 머리가 왼쪽. 오징어 모양이 나오면 버리고 다시. |
| BUD_Tori | 동행 친구 또리 | 0.62 × 0.64 × 0.50 | 6,000 | 좌우 지느러미가 몸에 붙지 않게. |

## 3차 · 무기

| ID | 무엇 | 폭 × 깊이 × 높이 (m) | 게임용 삼각형 | 꼭 지킬 것 |
|---|---|---|---:|---|
| WPN_CoralPop | 코랄 팝 (연사총) | 0.23 × 0.91 × 0.60 | 6,500 | 공통 규칙만 |
| WPN_PicnicWheel | 피크닉 휠 (롤러) | 0.95 × 1.23 × 0.60 | 6,500 | 굴러가는 원통이 틀에 붙지 않게. |
| WPN_PrismPen | 프리즘 펜 (저격) | 0.18 × 1.32 × 0.44 | 6,500 | 공통 규칙만 |
| WPN_BubblePot | 버블 포트 (뿌리기) | 0.56 × 0.48 × 0.57 | 6,000 | 공통 규칙만 |
| WPN_RhythmTurbine | 리듬 터빈 (개틀링) | 0.42 × 0.94 × 0.70 | 6,500 | 총열 다발이 몸통과 구분되게. |
| WPN_FanfareBow | 팡파레 활 | 0.15 × 0.44 × 1.03 | 6,000 | 정면이 아니라 옆모습. 활시위는 빼도 됩니다. |
| WPN_FanfareShade | 팡파레 우산 | 0.82 × 1.03 × 0.86 | 6,000 | 우산은 활짝 편 상태. |
| WPN_CitrusPop | 시트러스 팝 (쌍권총 한 자루) | 0.22 × 0.54 × 0.39 | 4,000 | 한 자루만. 다른 손은 제가 뒤집어 만듭니다. |
| WPN_MiniBrush | 미니 휠 붓 | 0.61 × 1.15 × 0.35 | 6,000 | 공통 규칙만 |
| WPN_MiniBlade | 미니 휠 검 | 0.45 × 1.12 × 0.41 | 6,000 | 공통 규칙만 |

## 4차 · 나머지 옷과 공용 볏

| ID | 무엇 | 폭 × 깊이 × 높이 (m) | 게임용 삼각형 | 꼭 지킬 것 |
|---|---|---|---:|---|
| TOP_Coral | 산호 티셔츠 | 0.60~0.94 × 0.30~0.39 × 0.40~0.47 | 7,000 | 후드와 같은 조건. |
| TOP_Reef | 리프 수영 상의 | 0.60~0.94 × 0.30~0.39 × 0.40~0.47 | 7,000 | 후드와 같은 조건. |
| TOP_Dune | 모래 랩 셔츠 | 0.60~0.94 × 0.30~0.39 × 0.40~0.47 | 7,000 | 후드와 같은 조건. |
| TOP_Jacket | 푸퍼 재킷 | 0.60~0.94 × 0.30~0.39 × 0.40~0.47 | 7,000 | 후드와 같은 조건. |
| TOP_Sailor | 세일러 상의 | 0.60~0.94 × 0.30~0.39 × 0.40~0.47 | 7,000 | 후드와 같은 조건. |
| TOP_Sport | 경기 유니폼 | 0.60~0.94 × 0.30~0.39 × 0.40~0.47 | 7,000 | 후드와 같은 조건. |
| CRS_Bell | 해파리 단발 볏 | 0.76 × 0.66 × 0.58 | 12,000 | 포포 볏과 같은 조건. |
| CRS_Veil | 긴 베일 볏 | 0.80 × 0.66 × 0.82 | 12,000 | 포포 볏과 같은 조건. |
| CRS_Coral | 산호 가지 볏 | 0.78 × 0.62 × 0.72 | 12,000 | 포포 볏과 같은 조건. |
| CRS_Gill | 겉아가미 볏 | 1.00 × 0.60 × 0.66 | 12,000 | 포포 볏과 같은 조건. |

모자, 안경, 헤드폰, 신발은 지금 있는 모델을 다시 씁니다.

## 1차 프롬프트

2~4차까지 전부는 `IncomingCrew/_order/prompts.json`에 ID별로 있습니다.

**CON_Popo** · 포포 전신 시안 (그림만, 3D 변환 안 함)

```text
Full-body character concept of Popo, a cheerful kid from a sea-slug people of the tropics: soft pastel skin, a ruffled mantle that sits on the head where hair would be, and two short plump ringed feelers. About 3.7 heads tall: big round head, soft full cheeks, small body, slim limbs that widen into chunky high-top sneakers and slightly oversized hands with three fingers and a thumb. Warm cream skin with peach cheeks. Very large glossy amber eyes set low and wide on the face, thick clean upper lash line, tiny friendly mouth, small rounded eyebrows. The mantle reads as a fluffy short bob made of thick soft petals with a scalloped fringe over the forehead, one bold curl above the brow shaped like a breaking wave, and a wavy ruffled hem at the nape. Mantle and feelers are vivid coral orange fading to cream at the tips. Outfit: roomy cropped cream hoodie with coral sleeves, navy sports shorts, white and coral high-top sneakers. Bright, confident, instantly lovable expression. Strict symmetrical A-pose, seen straight from the front at chest height: standing upright, legs straight and slightly apart with a clear gap between them, both arms straight and held 45 degrees away from the body with a clear gap to the torso, palms facing the thighs, fingers slightly spread and fully visible, empty hands. High-end stylized 3D character art for a colorful arcade sports game, like a premium designer vinyl figure: confident simple shapes, one clear silhouette, soft rounded bevels, a few large details instead of many small ones, satin materials, saturated clean color blocking. Completely original design, not based on any existing game or cartoon character. Not a squid, not an octopus, no tentacle hair, no suction cups, no dark mask around the eyes, no pointed ears, no fangs. Exactly one subject, whole subject visible, centered, filling 85% of a square canvas, pure white seamless background, soft even studio light, very faint ambient occlusion, near-orthographic lens. No cast shadow, no floor, no text, no logo, no watermark, no extra objects, no second view.
```

**CHR_Popo_Body** · 포포 몸 (머리카락 없음, 얼굴 비움)

```text
Unpainted base body of Popo for a dress-up character, same proportions as the reference image: about 3.7 heads tall, big round head with soft full cheeks, short neck, small body, slim limbs, slightly oversized hands with three fingers and a thumb, plain rounded bare feet. The head is completely bald and smooth like a mannequin: no hair, no mantle, no feelers, no ears. The face is a smooth blank surface with only a tiny nose bump: no eyes, no eyebrows, no mouth. Warm cream skin. Wearing only a plain tight navy sleeveless undershirt and plain tight navy sports shorts, flat color, no folds. Strict symmetrical A-pose, seen straight from the front at chest height: standing upright, legs straight and slightly apart with a clear gap between them, both arms straight and held 45 degrees away from the body with a clear gap to the torso, palms facing the thighs, fingers slightly spread and fully visible, empty hands. High-end stylized 3D character art for a colorful arcade sports game, like a premium designer vinyl figure: confident simple shapes, one clear silhouette, soft rounded bevels, a few large details instead of many small ones, satin materials, saturated clean color blocking. Completely original design, not based on any existing game or cartoon character. Not a squid, not an octopus, no tentacle hair, no suction cups, no dark mask around the eyes, no pointed ears, no fangs. Exactly one subject, whole subject visible, centered, filling 85% of a square canvas, pure white seamless background, soft even studio light, very faint ambient occlusion, near-orthographic lens. No cast shadow, no floor, no text, no logo, no watermark, no extra objects, no second view.
```

**CRS_Popo** · 포포 볏 (머리에 쓰는 부분만)

```text
A single wearable headpiece with nobody inside it, like a wig on an invisible head, open and hollow underneath, seen from the front and slightly from the side. It is the ruffled mantle of a sea-slug kid and reads as a fluffy short bob made of thick soft petals, with a scalloped fringe across the forehead, a clear face opening, one bold curl above the brow shaped like a breaking wave, a wavy ruffled hem around the nape, and two short plump ringed feelers standing in a V on top. Monochrome warm white with slightly darker creases and pure white petal tips. Thick soft rubbery petals with rounded edges, no thin sheets, no hair strands. High-end stylized 3D character art for a colorful arcade sports game, like a premium designer vinyl figure: confident simple shapes, one clear silhouette, soft rounded bevels, a few large details instead of many small ones, satin materials, saturated clean color blocking. Completely original design, not based on any existing game or cartoon character. Not a squid, not an octopus, no tentacle hair, no suction cups, no dark mask around the eyes, no pointed ears, no fangs. Exactly one subject, whole subject visible, centered, filling 85% of a square canvas, pure white seamless background, soft even studio light, very faint ambient occlusion, near-orthographic lens. No cast shadow, no floor, no text, no logo, no watermark, no extra objects, no second view.
```

**TOP_Hoodie** · 후드 상의 (옷만)

```text
A single empty garment as if worn by an invisible person, no body, no head, no hands: a roomy cropped hoodie for a big-headed cartoon kid with a short torso. Both sleeves held straight, 45 degrees away from the torso, with a clear gap. Neck, sleeve and waist openings are open and hollow. Hood lies folded down behind the neck, kangaroo pocket, two thick drawstrings, chunky ribbed cuffs and hem, a few large soft folds. Cream body. Sleeves, hood and hem in flat pure magenta #FF00FF. Navy pocket edge. Front view. High-end stylized 3D character art for a colorful arcade sports game, like a premium designer vinyl figure: confident simple shapes, one clear silhouette, soft rounded bevels, a few large details instead of many small ones, satin materials, saturated clean color blocking. Exactly one subject, whole subject visible, centered, filling 85% of a square canvas, pure white seamless background, soft even studio light, very faint ambient occlusion, near-orthographic lens. No cast shadow, no floor, no text, no logo, no watermark, no extra objects, no second view.
```
