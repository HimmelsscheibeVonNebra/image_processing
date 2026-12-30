# 영상 자르기, 프레임 추출, 다시 저장하기

![영상의 일부를 선택해 프레임이나 짧은 영상으로 만드는 흐름](../../web/figures/03-video-operations.png)

구간 자르기는 시간축을, 크기 조절은 공간축을 바꿉니다. 0.5초부터 1초를 자르면 원본 0.5초부터 1.5초 직전이 대상입니다. 2 FPS로 추출하는 단순 모델에서 0.5초와 1.0초에 해당하는 두 장을 얻습니다. 실제 결과는 프레임 시각과 반올림에 영향을 받으므로 출력 개수를 확인합니다.

두 장을 2 FPS로 재생하면 1초입니다. 똑같은 두 장을 4 FPS로 재생하면 0.5초입니다. 오디오를 유지하려면 원본 소리의 구간과 영상이 재생되는 시간축을 함께 맞춥니다.

![같은 두 프레임을 2 FPS로 재생하면 1초, 4 FPS로 재생하면 0.5초가 되는 비교](../../web/figures/03-video-operations-2.png)

잘라 낸 클립의 시간은 0초부터 다시 시작하며, 영상과 오디오를 같은 만큼 옮깁니다.

![원본 0.5초부터 1.5초까지의 영상과 오디오가 클립의 0초부터 1초로 옮겨지는 모습](../../web/figures/03-video-operations-3.png)

## 기술이 시작된 이야기

**벨라르가 시작한 FFmpeg로 같은 구간을 두 방식으로 저장하기**

파브리스 벨라르는 2000년 FFmpeg를 시작해 몇 년 동안 이끌었습니다. 오늘 사용하는 명령은 그 프로젝트에서 출발한 여러 기능을 조합합니다. 같은 구간을 PNG 여러 장과 MP4 클립으로 각각 저장하고, 어느 결과에 재생 시간과 오디오를 담을 수 있는지 비교해 보세요.

[벨라르의 FFmpeg 프로젝트 기록](https://bellard.org/index.html)

## 실습

같은 구간을 한 장씩 비교할 PNG와 재생할 MP4로 각각 저장합니다.

```sh
mkdir -p out/video-basics
ffmpeg -hide_banner -loglevel error -y -ss 0.5 -i web/labs/sample.webm \
  -t 1 -vf fps=2 -threads 1 'out/video-basics/frame-%02d.png'
ffmpeg -hide_banner -loglevel error -y -ss 0.5 -i web/labs/sample.webm \
  -t 1 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -threads 1 out/video-basics/clip.mp4
ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=nb_read_frames,r_frame_rate,duration -of json out/video-basics/clip.mp4
```

같은 설정을 [브라우저 FFmpeg 실습](../ffmpeg/01-container.md#browser-lab)에서도 비교할 수 있습니다.

**확인 문제.** 추출한 6장을 3 FPS로 다시 재생하면 몇 초인가요?

<details><summary>풀이</summary>

6 ÷ 3 = 2초입니다. 재생 시간은 출력 프레임 수와 출력 FPS로 정해집니다.

</details>
