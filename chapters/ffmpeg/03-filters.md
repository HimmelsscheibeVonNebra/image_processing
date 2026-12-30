# 필터 그래프와 다시 쓰기

![디코딩된 프레임을 크기와 시간 변환한 뒤 인코딩하고 먹싱하는 과정](../../web/figures/03-filters.png)

## 핵심 이론

`scale`은 공간 표본을 바꾸고 `fps`는 시간축 표본을 바꿉니다. 2초짜리 10fps 예제에 5fps 필터를 적용하면 출력은 10프레임입니다. 사용자 지정 PTS나 불규칙 간격이 있는 영상에서는 출력 프레임의 타임스탬프로 그 결과를 확인합니다.

![10fps 입력 프레임 20장 가운데 짝수 번호 10장이 fps=5 출력의 PTS 0부터 9까지로 남는 모습](../../web/figures/03-filters-3.png)

필터는 디코딩된 프레임을 소비하고 새 프레임을 냅니다. 예제의 `scale,fps`는 크기를 바꾼 뒤 일정한 프레임률로 출력합니다. 인코더는 필터 출력을 패킷으로 압축하고 먹서는 출력 컨테이너에 기록합니다.

![160×120, 10fps, 20프레임 입력이 scale 뒤에 80×60으로, fps 뒤에 5fps 10프레임으로 바뀌는 예제 필터 그래프](../../web/figures/03-filters-2.png)

## 소스 읽기

| 단계 | 읽을 파일 | 확인할 것 |
|---|---|---|
| CLI 필터 연결 | `fftools/ffmpeg_filter.c` | 입력·출력 링크와 필터 그래프 설정 |
| 프레임률 변환 | `libavfilter/vf_fps.c` | 출력 타임스탬프와 프레임 생략·복제 |
| 픽셀 재표본화 | `libavfilter/vf_scale.c`, `libswscale/` | 해상도, 픽셀 포맷과 크기 변환 |
| 출력 | `libavcodec/encode.c`, `libavformat/mux.c` | 인코더 프레임 입력, 압축 패킷과 타임스탬프 |

## 예제 확장

[브라우저 프레임 추출 실습](01-container.md#browser-lab)에서 초당 추출 수를 바꿔 출력 개수를 먼저 비교합니다.

`examples/ffmpeg_lab.sh`에서 축소 크기를 바꾸고 출력 너비, 높이와 프레임 수를 `ffprobe`로 검증합니다. 프레임 수가 달라진 이유를 결과와 함께 적습니다. `scale` 앞에 `crop`을 넣고 동일 프레임의 검출 박스 좌표를 원본으로 복원해 봅니다. 그 다음 `-c:v ffv1` 부분을 다른 설치된 인코더로 바꿔 컨테이너에 기록된 코덱 정보를 비교합니다.

[FFmpeg 필터 문서](https://ffmpeg.org/ffmpeg-filters.html) · [FFmpeg 소스](https://github.com/FFmpeg/FFmpeg)
