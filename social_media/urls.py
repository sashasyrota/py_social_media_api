from rest_framework import routers

from social_media.views import (
    ProfileViewSet,
    PostViewSet,
    CommentViewSet,
    HashtagViewSet,
    ImagePostViewSet,
)


app_name = "social_media"

router = routers.DefaultRouter()

router.register("profiles", ProfileViewSet)
router.register("posts", PostViewSet)
router.register("comments", CommentViewSet)
router.register("image_posts", ImagePostViewSet)
router.register("hashtags", HashtagViewSet)

urlpatterns = router.urls
