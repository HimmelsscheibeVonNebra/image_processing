# 컨테이너, 스트림과 코덱

![동영상 컨테이너에 영상과 오디오 스트림이 함께 있는 구조](../../web/figures/02-video-streams.png)

| 용어 | 뜻 | 예 |
|---|---|---|
| 컨테이너 | 스트림과 타임스탬프를 담는 파일 형식 | MP4, WebM |
| 스트림 | 영상이나 소리 데이터의 흐름 | 하나의 영상과 여러 오디오 트랙 |
| 코덱 | 영상이나 소리를 압축하고 복원하는 방식 | 영상 H.264·VP9, 오디오 AAC·Opus |

같은 MP4라도 해상도, 코덱, 오디오 트랙의 수가 다를 수 있습니다. 플레이어가 컨테이너를 읽을 수 있어도 스트림의 코덱을 복원할 수 있어야 재생합니다. PNG로 프레임을 꺼낼 때는 영상 데이터를 픽셀로 복원합니다. 호환되는 컨테이너로 압축 데이터를 그대로 옮기는 작업은 **스트림 복사**입니다.

## 기술이 시작된 이야기

**키아릴리오네와 CD에서 시작한 MPEG의 질문**

레오나르도 키아릴리오네가 1988년 시작한 MPEG 작업의 초기 과제는 CD 수준의 읽기 속도로 움직이는 영상을 다루는 것이었습니다. 제한된 공간과 전송량 속에서 이미지와 소리를 함께 다루려면 압축 방식과 데이터 배치를 생각해야 합니다. 실습에서 파일을 열어 영상과 오디오가 몇 개의 스트림으로 나타나는지 읽어 봅니다.

[키아릴리오네가 소개한 MPEG의 출발점](https://www.chiariglione.org/public-life/media/leonardo_ieee/prof.htm)

## 실습

```sh
ffprobe -v error -show_entries format=format_name:stream=index,codec_type,codec_name,width,height \
  -of json web/labs/sample.webm
```

영상 스트림과 오디오 스트림이 각각 몇 개인지 적습니다. [테스트 톤이 든 예제](../../examples/ffmpeg_timing_lab.sh)로 만든 MP4와 비교합니다.

**확인 문제.** WebM의 확장자만 MP4로 바꾸면 H.264 영상이 될까요?

<details><summary>풀이</summary>

파일 이름만 바뀝니다. 코덱을 바꾸려면 압축된 데이터를 복원하고 원하는 코덱으로 부호화해야 합니다.

</details>
