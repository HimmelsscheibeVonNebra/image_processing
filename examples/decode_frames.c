#include <errno.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>

#include <libavcodec/avcodec.h>
#include <libavformat/avformat.h>
#include <libavutil/error.h>
#include <libavutil/pixdesc.h>

static int receive_frames(AVCodecContext *decoder, AVFrame *frame, int64_t *count)
{
    int result;
    while ((result = avcodec_receive_frame(decoder, frame)) >= 0) {
        const char *format = av_get_pix_fmt_name(frame->format);
        ++*count;
        printf("frame=%" PRId64 " size=%dx%d pixel_format=%s timestamp=%" PRId64 "\n",
               *count, frame->width, frame->height,
               format ? format : "unknown", frame->best_effort_timestamp);
        av_frame_unref(frame);
    }
    return result;
}

int main(int argc, char **argv)
{
    if (argc != 2) {
        fprintf(stderr, "Usage: %s VIDEO\n", argv[0]);
        return EXIT_FAILURE;
    }

    AVFormatContext *input = NULL;
    AVCodecContext *decoder = NULL;
    const AVCodec *codec = NULL;
    AVPacket *packet = NULL;
    AVFrame *frame = NULL;
    int64_t count = 0;
    int result = avformat_open_input(&input, argv[1], NULL, NULL);
    if (result < 0)
        goto cleanup;
    result = avformat_find_stream_info(input, NULL);
    if (result < 0)
        goto cleanup;
    int stream = av_find_best_stream(input, AVMEDIA_TYPE_VIDEO, -1, -1, &codec, 0);
    if (stream < 0) {
        result = stream;
        goto cleanup;
    }

    decoder = avcodec_alloc_context3(codec);
    packet = av_packet_alloc();
    frame = av_frame_alloc();
    if (!decoder || !packet || !frame) {
        result = AVERROR(ENOMEM);
        goto cleanup;
    }
    result = avcodec_parameters_to_context(decoder, input->streams[stream]->codecpar);
    if (result < 0)
        goto cleanup;
    decoder->pkt_timebase = input->streams[stream]->time_base;
    result = avcodec_open2(decoder, codec, NULL);
    if (result < 0)
        goto cleanup;

    while ((result = av_read_frame(input, packet)) >= 0) {
        if (packet->stream_index == stream) {
            result = avcodec_send_packet(decoder, packet);
            if (result < 0)
                goto cleanup;
            result = receive_frames(decoder, frame, &count);
            if (result != AVERROR(EAGAIN))
                goto cleanup;
        }
        av_packet_unref(packet);
    }
    if (result != AVERROR_EOF)
        goto cleanup;

    result = avcodec_send_packet(decoder, NULL);
    if (result < 0)
        goto cleanup;
    result = receive_frames(decoder, frame, &count);
    if (result == AVERROR_EOF) {
        printf("frames=%" PRId64 "\n", count);
        result = 0;
    }

cleanup:
    if (result < 0) {
        char message[AV_ERROR_MAX_STRING_SIZE];
        av_strerror(result, message, sizeof(message));
        fprintf(stderr, "Decode failed: %s\n", message);
    }
    av_frame_free(&frame);
    av_packet_free(&packet);
    avcodec_free_context(&decoder);
    avformat_close_input(&input);
    return result < 0 ? EXIT_FAILURE : EXIT_SUCCESS;
}
