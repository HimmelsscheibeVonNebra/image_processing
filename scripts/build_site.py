"""Render the Markdown course sources into a static site."""
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree.ElementTree import Element

import markdown
from markdown.treeprocessors import Treeprocessor

ROOT = Path(__file__).resolve().parents[1]
FOUNDATIONS = ROOT / "chapters/foundations"
YOLO = ROOT / "chapters/yolo"
FFMPEG = ROOT / "chapters/ffmpeg"
VIDEO = ROOT / "chapters/video"
IMAGE_START = "chapters/foundations/index.html"
BEGINNER = "chapters/foundations/00-start.html"
VIDEO_START = "chapters/video/index.html"
FFMPEG_START = "chapters/ffmpeg/index.html"
YOLO_START = "chapters/yolo/index.html"
PROJECT = "project.html"
LABS = {
    FOUNDATIONS / "01-pixels.md": ("pixels.py", "RGB와 회색조를 비교합니다. 도형의 채널 값을 바꾼 뒤 다시 실행해 보세요."),
    FOUNDATIONS / "02-filtering.md": ("filter.py", "블러 반경을 바꾸고 잡음과 에지의 변화를 비교해 보세요."),
    FOUNDATIONS / "05-frequency.md": ("frequency.py", "통과 반경을 8, 16, 32로 바꿔 줄무늬와 물체 경계를 비교해 보세요."),
    FFMPEG / "01-container.md": ("", "예제 영상이나 내 동영상에서 프레임을 추출합니다. 시작 시간과 초당 추출 수를 바꿔 보세요."),
}



def page_for(source):
    return source.with_name("index.html") if source.name == "README.md" else source.with_suffix(".html")


class CourseLinks(Treeprocessor):
    def run(self, root):
        for link in root.iter("a"):
            href = link.get("href", "")
            url = urlsplit(href)
            if not url.scheme and not url.netloc and url.path.endswith(".md"):
                page = page_for(Path(url.path)).as_posix()
                link.set("href", page + href[len(url.path):])
        for table in list(root.findall("table")):
            wrapper = Element("div", {"class": "table-wrap", "tabindex": "0"})
            position = list(root).index(table)
            root.remove(table)
            wrapper.append(table)
            root.insert(position, wrapper)


def title_of(path):
    return path.read_text(encoding="utf-8").splitlines()[0].removeprefix("# ")


def layout(title, body, prefix):
    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} · 영상처리 실습</title>
  <link rel="stylesheet" href="{prefix}web/site.css">
</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="brand" href="{prefix}index.html"><span class="mark" aria-hidden="true">&gt;_</span>영상처리 실습</a>
    <nav aria-label="학습 경로">
      <a href="{prefix}{IMAGE_START}">이미지 처리 기초</a>
      <a href="{prefix}{VIDEO_START}">동영상 처리 기초</a>
      <a href="{prefix}{YOLO_START}">YOLO</a>
      <a href="{prefix}{FFMPEG_START}">FFmpeg</a>
      <a href="{prefix}{PROJECT}">종합 과제</a>
    </nav>
  </div>
</header>
{body}
<footer class="wrap">이미지·동영상 처리 실습</footer>
</body>
</html>
"""


def write(path, html):
    path.write_text(html, encoding="utf-8")


def chapter_list(sources):
    items = "\n".join(
        f'<li class="chapter"><a href="{page_for(source).name}">'
        f'<span>{escape(title_of(source))}</span><span aria-hidden="true">→</span></a></li>'
        for source in sources
    )
    return f'<ul class="chapter-list">{items}</ul>'


def home():
    return f"""<main class="wrap">
<section class="hero" aria-labelledby="title">
  <div>
    <h1 id="title">영상처리 실습</h1>
    <p class="lead">정지 이미지는 픽셀과 색부터, 동영상은 프레임과 시간부터 시작합니다. 기초를 익힌 뒤 YOLO와 FFmpeg로 이어서 실습합니다.</p>
    <div class="actions">
      <a class="button primary" href="{IMAGE_START}">이미지 처리 기초</a>
      <a class="button" href="{VIDEO_START}">동영상 처리 기초</a>
      <a class="button" href="#discussion">토론</a>
    </div>
  </div>
  <div class="terminal">
    <div class="term-bar">저장소 루트에서 실행</div>
    <pre><code><span class="prompt">$</span> python examples/image_lab.py
Saved five images in out/image

<span class="prompt">$</span> sh examples/ffmpeg_lab.sh
80×60 · 5 fps · 10 frames</code></pre>
  </div>
</section>
<section id="tracks" aria-labelledby="basics-title">
  <h2 id="basics-title">기초 과정</h2>
  <div class="grid">
    <article class="track">
      <h3>이미지 처리 기초</h3>
      <p>픽셀·RGB·밝기를 직접 조작한 뒤 필터, 기하 변환, 분할, 주파수 영역을 익힙니다.</p>
      <div class="actions"><a class="button primary" href="{IMAGE_START}">이미지 챕터 보기</a>
        <a class="button" href="{BEGINNER}#pixel-playground">픽셀 실험실</a></div>
    </article>
    <article class="track">
      <h3>동영상 처리 기초</h3>
      <p>프레임을 한 장씩 넘기며 FPS, 해상도, 재생 시간, 프레임 추출의 관계를 확인합니다.</p>
      <div class="actions"><a class="button primary" href="{VIDEO_START}">동영상 챕터 보기</a>
        <a class="button" href="{VIDEO_START}#video-basics-lab">프레임 실험실</a></div>
    </article>
  </div>
</section>
<section class="advanced-tracks" aria-labelledby="advanced-title">
  <h2 id="advanced-title">응용과 소스 분석</h2>
  <div class="grid">
    <article class="track">
      <h3>YOLO 객체 검출</h3>
      <p>검출 박스와 신뢰도를 해석하고 YOLO 버전별 아키텍처를 비교합니다.</p>
      <div class="actions"><a class="button" href="{YOLO_START}">YOLO 챕터 보기</a>
        <a class="button" href="chapters/ffmpeg/01-container.html?sample=objects#browser-lab">객체 검출 실습</a></div>
    </article>
    <article class="track">
      <h3>FFmpeg 소스 분석</h3>
      <p>컨테이너와 타임스탬프부터 디코더, 필터, 인코더의 소스 경로까지 추적합니다.</p>
      <div class="actions"><a class="button" href="{FFMPEG_START}">FFmpeg 챕터 보기</a>
        <a class="button" href="chapters/ffmpeg/01-container.html#browser-lab">프레임 추출 실습</a></div>
    </article>
  </div>
</section>
<section class="project">
  <h2>동영상 객체 검출 프로젝트</h2>
  <p>FFmpeg로 추출한 동일 프레임에서 YOLO 두 버전의 정확도와 지연 시간을 비교합니다.</p>
  <a href="{PROJECT}">과제 안내 →</a>
</section>
<section class="project" id="discussion" aria-labelledby="discussion-title">
  <h2 id="discussion-title">프로젝트 토론</h2>
  <p><a href="https://github.com/HimmelsscheibeVonNebra/image-processing/discussions">GitHub에서 토론 보기</a></p>
  <script src="https://giscus.app/client.js"
          data-repo="HimmelsscheibeVonNebra/image-processing" data-repo-id="R_kgDOWRkL-w"
          data-category="Announcements" data-category-id="DIC_kwDOWRkL-84DNjU1"
          data-mapping="specific" data-term="Project discussion" data-strict="1"
          data-theme="light" data-lang="ko" data-loading="lazy"
          crossorigin="anonymous" async></script>
</section>
</main>"""


def browser_lab(source, prefix):
    if source == VIDEO / "README.md":
        return f"""<section id="video-basics-lab" class="browser-lab">
      <h2>프레임 실험실</h2>
      <canvas width="320" height="180" aria-label="프레임에 따라 오른쪽으로 이동하는 사각형"></canvas>
      <p id="basics-summary"></p>
      <p id="basics-status"></p>
      <div class="lab-options">
        <label>영상 FPS<select id="basics-fps"><option>2</option><option selected>4</option><option>8</option></select></label>
        <label>초당 추출 수<select id="basics-sample"><option>1</option><option selected>2</option></select></label>
      </div>
      <div class="actions">
        <button type="button" class="button primary" id="basics-play">재생</button>
        <button type="button" class="button" id="basics-prev">이전 프레임</button>
        <button type="button" class="button" id="basics-next">다음 프레임</button>
      </div>
      <label for="basics-seek">프레임 위치</label>
      <input type="range" id="basics-seek" min="0" max="7" value="0">
      <p>배경색이 있는 번호가 추출할 프레임입니다. 번호를 눌러 해당 시점으로 이동할 수 있습니다.</p>
      <div id="basics-track" aria-label="영상의 프레임 목록" role="group"></div>
    </section>
    <script type="module" src="{prefix}web/labs/video-basics.js"></script>"""
    if source == FOUNDATIONS / "00-start.md":
        return f"""<section id="pixel-playground" class="browser-lab">
      <h2>픽셀 실험실</h2>
      <p>칸을 누르거나 방향키로 이동해 좌표와 RGB를 확인하세요.</p>
      <div class="pixel-grid" role="group" aria-label="가로 8칸 세로 6칸 픽셀 이미지"></div>
      <p id="pixel-readout" role="status"></p>
      <div class="pixel-controls">
        <label for="pixel-brightness">밝기 <output id="pixel-level" for="pixel-brightness">0</output></label>
        <input type="range" id="pixel-brightness" min="-100" max="100" value="0">
        <label><input type="checkbox" id="pixel-gray"> 회색조</label>
        <button type="button" class="button" id="pixel-reset">원래 색으로</button>
      </div>
    </section>
    <script type="module" src="{prefix}web/labs/pixel-grid.js"></script>"""
    if source not in LABS:
        return ""
    filename, prompt = LABS[source]
    detector = ""
    if filename:
        code = escape((ROOT / "web/labs" / filename).read_text(encoding="utf-8"))
        kind = "python"
        controls = f"""<label for="lab-code">Python 코드</label>
          <textarea id="lab-code" rows="13" spellcheck="false" autocomplete="off">{code}</textarea>"""
        reset = '<button class="button" type="button" id="lab-reset">원래 코드</button>'
    else:
        kind = "ffmpeg"
        reset = ""
        controls = f"""<div class="lab-file">
            <label for="lab-video-file">내 동영상 파일</label>
            <input id="lab-video-file" type="file" accept="video/*,.mkv,.mov,.avi,.m4v,.ts,.mpg" aria-describedby="lab-file-hint">
            <button class="button" type="button" id="lab-use-example" disabled>예제 영상으로 돌아가기</button>
            <p id="lab-file-hint">파일당 최대 64 MiB. 영상은 브라우저 안에서 처리합니다. 추출 이미지는 긴 변을 최대 1,280픽셀로 제한합니다.</p>
          </div>
          <video class="lab-video" controls preload="metadata" src="{prefix}web/labs/sample.webm"></video>
          <p id="lab-preview-status" role="status"></p>
          <div class="lab-options">
            <label>예제 영상<select id="lab-sample"><option value="sample.webm">테스트 패턴</option><option value="objects.webm">NASA 우주비행사</option></select></label>
            <label>시작 시간(초)<input id="lab-start" type="number" min="0" step="0.1" value="0" required></label>
            <label>초당 추출 수<select id="lab-fps"><option>1</option><option selected>2</option><option>5</option><option>10</option></select></label>
            <label>최대 프레임 수<select id="lab-limit"><option>1</option><option selected>4</option><option>8</option><option>12</option></select></label>
          </div>
          <pre><code id="lab-command">ffmpeg -i sample.webm -map 0:v:0 -vf "fps=2" -frames:v 4 frame-%02d.png</code></pre>"""
        detector = """<section id="yolo-lab" class="browser-lab">
          <h2>YOLOv8n 객체 검출</h2>
          <p>내 동영상이나 예제에서 프레임을 추출한 뒤, 한 장을 검출하거나 추출한 프레임 전체로 결과 영상을 만들 수 있습니다. 첫 검출 시 모델과 실행 환경을 내려받습니다.</p>
          <div class="lab-options">
            <label>추출한 프레임<select id="detect-frame" disabled></select></label>
            <label>최소 신뢰도<select id="detect-confidence"><option value="0.15">15%</option><option value="0.25" selected>25%</option><option value="0.5">50%</option><option value="0.75">75%</option><option value="0.9">90%</option></select></label>
          </div>
          <div class="actions">
            <button type="button" class="button primary" id="detect-all" disabled>전체 프레임 검출 · 영상 만들기</button>
            <button type="button" class="button" id="detect-run" disabled>객체 검출</button>
            <button type="button" class="button" id="detect-stop" disabled>중지</button>
          </div>
          <p id="detect-status" role="status">먼저 FFmpeg로 프레임을 추출하세요.</p>
          <canvas id="detect-canvas" aria-label="검출 박스가 그려진 영상 프레임" hidden></canvas>
          <ul id="detect-results"></ul>
          <div id="detect-video-output" hidden>
            <video class="lab-video detect-video" controls preload="metadata" aria-label="검출 박스와 신뢰도를 표시한 결과 영상"></video>
            <p><a class="button" download="yolo-result.mp4">결과 영상 다운로드</a></p>
            <p>추출한 프레임을 지정한 FPS로 재생합니다. 원본에 소리가 있으면 같은 구간의 오디오도 포함합니다.</p>
          </div>
        </section>"""
    return f"""<section id="browser-lab" class="browser-lab" data-lab="{kind}">
      <h2>브라우저 실습</h2>
      <p>{prompt} 첫 실행에는 실행 환경을 내려받습니다.</p>
      {controls}
      <div class="actions">
        <button class="button primary" type="button" id="lab-run">실행</button>
        <button class="button" type="button" id="lab-stop" disabled>중지</button>
{reset}
      </div>
      <p id="lab-status" role="status">실행을 누르면 결과가 표시됩니다.</p>
      <div id="lab-gallery" class="lab-gallery"></div>
      <details><summary>실행 로그</summary><pre id="lab-log" tabindex="0"></pre></details>
{detector}
    </section>
    <script type="module" src="{prefix}web/labs/ui.js?v=5"></script>"""


def render(source, *, chapters=(), sequence=(), track=""):
    output = page_for(source)
    relative = output.relative_to(ROOT)
    prefix = "../" * (len(relative.parts) - 1)
    parser = markdown.Markdown(extensions=["fenced_code", "tables"])
    parser.treeprocessors.register(CourseLinks(parser), "course_links", 1)
    content = parser.convert(source.read_text(encoding="utf-8"))
    if chapters:
        content += "<h2>챕터</h2>" + chapter_list(chapters)
    lab = browser_lab(source, prefix)
    nav = []
    if sequence:
        position = sequence.index(source)
        for index, label in [(position - 1, "← 이전"), (position + 1, "다음 →")]:
            if 0 <= index < len(sequence):
                target = sequence[index]
                nav.append(f'<a class="button" href="{page_for(target).name}">{label} · {escape(title_of(target))}</a>')
    breadcrumb = f'<a href="{prefix}index.html">목차</a>'
    if track and source.name != "README.md":
        breadcrumb += f' / <a href="index.html">{escape(track)}</a>'
    previous_next = f'<nav class="sequence" aria-label="챕터 이동">{"".join(nav)}</nav>'
    body = f'<main class="wrap"><nav class="breadcrumb" aria-label="현재 위치">{breadcrumb}</nav><article class="lesson">{content}{lab}</article>{previous_next}</main>'
    write(output, layout(title_of(source), body, prefix))


def main():
    foundations = sorted(FOUNDATIONS.glob("[0-9]*.md"), key=lambda p: (p.name.startswith("04-"), p.name))
    yolo = sorted(YOLO.glob("[0-9]*.md"))
    ffmpeg = sorted(FFMPEG.glob("[0-9]*.md"))
    video = sorted(VIDEO.glob("[0-9]*.md"))
    write(ROOT / "index.html", layout("학습 목차", home(), ""))
    render(FOUNDATIONS / "README.md", chapters=foundations)
    render(VIDEO / "README.md", chapters=video)
    old_video = FFMPEG / "00-video-basics.html"
    write(old_video, """<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="refresh" content="0; url=../video/index.html">
  <title>동영상 처리 기초</title>
</head>
<body><p><a href="../video/index.html">동영상 처리 기초로 이동</a></p></body>
</html>
""")
    render(YOLO / "README.md")
    render(FFMPEG / "README.md")
    render(ROOT / "project.md")
    for sequence, track in [(foundations, "이미지 처리 기초"), (video, "동영상 처리 기초"), (yolo, "YOLO 버전별 목차"), (ffmpeg, "FFmpeg 소스 분석")]:
        for source in sequence:
            render(source, sequence=sequence, track=track)


if __name__ == "__main__":
    main()
