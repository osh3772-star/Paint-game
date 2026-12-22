# 포포(달팽이) 추가 메시 명세서

2026-12-22 · 메시 3개 + 선택 1개

받은 포포 몸·볏·후드티는 품질이 좋아서 그대로 쓰고 있습니다. 아래는 아직 없는 부품입니다.

**기다리지 않고 계속 작업합니다.** 그동안은 제가 만든 임시 모델을 쓰고, 보내 주신 것이 더 좋으면 바꿔 끼웁니다.

## 필요한 것

순서대로 중요합니다. 하나씩 따로 보내셔도 됩니다.

| ID | 무엇 | 폭 × 깊이 × 높이 (m) | 게임용 삼각형 | 꼭 지킬 것 |
|---|---|---|---:|---|
| SHO_Popo | 포포 운동화 한 짝 (왼발) | 0.17 × 0.32 × 0.24 | 4,000 | 한 짝만. 반대쪽은 제가 뒤집어 만듭니다. 발 넣는 구멍이 파여 있어야 합니다. |
| SHL_Popo | 달팽이 껍데기 (등에 메는 잉크 탱크) | 0.34 × 0.26 × 0.36 | 6,000 | 껍데기만. 끈과 몸은 붙이지 않습니다. 소용돌이가 옆에서 또렷해야 합니다. |
| FRM_Snail | 잠수 폼 (작은 달팽이로 변신한 포포) | 0.60 × 0.95 × 0.62 | 6,000 | 머리가 왼쪽을 보는 옆모습. 배는 납작하고 바닥에 닿아야 합니다. 더듬이가 껍데기에 붙지 않게. |
| BUD_Tori | 동행 친구 또리 (선택) | 0.62 × 0.64 × 0.50 | 6,000 | 급하지 않습니다. 지금 떠다니는 친구 모델이 거칠어서 바꾸고 싶은 자리입니다. |

## 뽑는 방법

지난번과 같습니다.

- 그림 1장(1024 × 1024 이상, 흰 배경)을 먼저 고르고, 그 그림으로 시드 3개를 돌립니다.
- `CON_Popo/ref.png`를 참고 이미지로 함께 넣으면 색과 질감이 맞습니다.
- 폴리곤을 줄이지 않은 GLB, 텍스처 4096. 줄이기와 크기 맞추기는 제가 합니다.
- **자홍색 `#FF00FF`** 자리에 게임이 팀 색을 넣습니다. 주황색으로 칠하지 말아 주세요.
- 얼굴의 눈과 입은 비워 둡니다. 표정은 게임에서 그립니다.
- 도구는 TRELLIS.2(MIT 라이선스)를 권합니다. 훈위안 3D 2.1 공식 라이선스는 대한민국을 사용 지역에서 뺍니다.

구글 드라이브에 `IncomingCrew_Snail`로 올리고 알려 주세요. 폴더 안은 이렇게 두면 됩니다.

```text
<ID>/ref.png
<ID>/seed1.glb  seed2.glb  seed3.glb
```

## 프롬프트

**SHO_Popo** · 포포 운동화 한 짝 (왼발)

```text
A single chunky kids sneaker for the left foot, empty, nobody wearing it, seen from the front-left at a three-quarter angle, slightly from above. Short and very rounded cartoon proportions: big bulbous toe cap, thick flared sole, padded round ankle collar with an open hollow foot hole, puffy tongue standing up, thick soft laces tied in one big simple bow. Cream white upper and laces. Toe bumper, eyestay, heel counter and collar lining in flat pure magenta #FF00FF. One bold wave-shaped stripe on the side and the bottom outsole in dark navy. Smooth thick panels with clear steps between them, no stitching, no mesh fabric, no tiny details. High-end stylized 3D character art for a colorful arcade sports game, like a premium designer vinyl figure: confident simple shapes, one clear silhouette, soft rounded bevels, a few large details instead of many small ones, satin materials, saturated clean color blocking. Completely original design, not based on any existing game, brand or cartoon character. Exactly one subject, whole subject visible, centered, filling 85% of a square canvas, pure white seamless background, soft even studio light, very faint ambient occlusion, near-orthographic lens. No cast shadow, no floor, no text, no logo, no watermark, no extra objects, no second view.
```

**SHL_Popo** · 달팽이 껍데기 (등에 메는 잉크 탱크)

```text
A single plump cartoon snail shell, only the shell, no snail, no body, no straps, seen from the front and slightly from the side. One bold clean spiral with two and a half thick rounded whorls, the outer whorl much bigger and round like a glossy candy, a soft raised ridge running along the spiral, a thick rounded lip around a closed smooth opening at the bottom. The big outer whorl surface is flat pure magenta #FF00FF. The raised spiral ridge, the center and the lip are warm cream white. Two small chunky navy round buckles on the lip. Smooth surfaces, no growth lines, no texture noise, no holes. High-end stylized 3D character art for a colorful arcade sports game, like a premium designer vinyl figure: confident simple shapes, one clear silhouette, soft rounded bevels, a few large details instead of many small ones, satin materials, saturated clean color blocking. Completely original design, not based on any existing game, brand or cartoon character. Exactly one subject, whole subject visible, centered, filling 85% of a square canvas, pure white seamless background, soft even studio light, very faint ambient occlusion, near-orthographic lens. No cast shadow, no floor, no text, no logo, no watermark, no extra objects, no second view.
```

**FRM_Snail** · 잠수 폼 (작은 달팽이로 변신한 포포)

```text
A small adorable sea snail creature, full side view facing left, camera slightly above. Low streamlined teardrop body lying flat on its belly, a rounded friendly head at the left with a smooth blank face with no eyes and no mouth, two short plump ringed feelers standing in a V on the head, one small curl above the brow shaped like a breaking wave, a softly ruffled skirt along the lower edge of the body and a short rounded tail at the right. On its back sits one plump round spiral shell with two and a half thick whorls. Body, head and skirt are flat pure magenta #FF00FF. Feeler tips, curl tip, skirt edge and the spiral ridge of the shell are warm cream white. No legs, no arms, no tentacles, no suction cups, not a squid, not an octopus. High-end stylized 3D character art for a colorful arcade sports game, like a premium designer vinyl figure: confident simple shapes, one clear silhouette, soft rounded bevels, a few large details instead of many small ones, satin materials, saturated clean color blocking. Completely original design, not based on any existing game, brand or cartoon character. Exactly one subject, whole subject visible, centered, filling 85% of a square canvas, pure white seamless background, soft even studio light, very faint ambient occlusion, near-orthographic lens. No cast shadow, no floor, no text, no logo, no watermark, no extra objects, no second view.
```

**BUD_Tori** · 동행 친구 또리 (선택)

```text
A tiny round floating buddy creature, a baby sea snail about the size of a melon, front three-quarter view: a chubby ball-shaped body, two little rounded side fins spread wide with a clear gap from the body, a tiny curled shell cap worn like a hat, two stubby feelers, a short tail fin. Smooth blank face with no eyes and no mouth. Body in flat pure magenta #FF00FF, belly and fin tips warm cream white, shell cap navy with a cream spiral. Thick soft rounded shapes only. Not a squid, not an octopus, not a fish skeleton, no teeth. High-end stylized 3D character art for a colorful arcade sports game, like a premium designer vinyl figure: confident simple shapes, one clear silhouette, soft rounded bevels, a few large details instead of many small ones, satin materials, saturated clean color blocking. Completely original design, not based on any existing game, brand or cartoon character. Exactly one subject, whole subject visible, centered, filling 85% of a square canvas, pure white seamless background, soft even studio light, very faint ambient occlusion, near-orthographic lens. No cast shadow, no floor, no text, no logo, no watermark, no extra objects, no second view.
```
