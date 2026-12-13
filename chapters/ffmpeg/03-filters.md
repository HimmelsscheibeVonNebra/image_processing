# 필터 그래프와 다시 쓰기

필터는 디코딩된 프레임을 소비하고 새 프레임을 냅니다. 예제의 `scale,fps`는 크기를 바꾼 뒤 일정한 프레임률로 출력합니다. 인코더는 필터 출력을 패킷으로 압축하고 먹서는 출력 컨테이너에 기록합니다.

## 소스 읽기

| 단계 | 읽을 파일 | 확인할 것 |
|---|---|---|
| CLI 필터 연결 | `fftools/ffmpeg_filter.c` | 입력·출력 링크와 필터 그래프 설정 |
| 프레임률 변환 | `libavfilter/vf_fps.c` | 출력 타임스탬프와 프레임 생략·복제 |
| 픽셀 재표본화 | `libavfilter/vf_scale.c`, `libswscale/` | 해상도, 픽셀 포맷과 크기 변환 |
| 출력 | `libavcodec/encode.c`, `libavformat/mux.c` | 인코더 프레임 입력, 압축 패킷과 타임스탬프 |

## 예제 확장

`examples/ffmpeg_lab.sh`에서 축소 크기를 바꾸고 출력 너비, 높이와 프레임 수를 `ffprobe`로 검증합니다. 프레임 수가 달라진 이유를 결과와 함께 적습니다. `scale` 앞에 `crop`을 넣고 동일 프레임의 검출 박스 좌표를 원본으로 복원해 봅니다. 그 다음 `-c:v ffv1` 부분을 다른 설치된 인코더로 바꿔 컨테이너에 기록된 코덱 정보를 비교합니다.

[FFmpeg 필터 문서](https://ffmpeg.org/ffmpeg-filters.html) · [FFmpeg 소스](https://github.com/FFmpeg/FFmpeg)
