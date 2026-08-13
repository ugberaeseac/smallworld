import sentry_sdk
from celery import shared_task


@shared_task(bind=True, max_retries=3)
def process_video(self, video_id):
    try:
        video = PostVideo.objects.get(id=video_id)
        result = run_ffmpeg(video.file_path)
        video.status = 'done'
        video.save()
    except PostVideo.DoesNotExist:
        return
    except Exception as e:
        if self.request.retries >= max_retries:
            sentry_sdk.capture_exception(e)
            raise
        raise self.retry(exc=e, countdown=30)
