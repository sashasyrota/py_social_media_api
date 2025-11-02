from rest_framework import routers

from social_media.views import ProfileViewSet, PostViewSet, CommentViewSet, ImagePostViewSet, HashtagViewSet

router = routers.DefaultRouter()

router.register("profiles", ProfileViewSet)
router.register("posts", PostViewSet)
router.register("comments", CommentViewSet)
router.register("imagepost", ImagePostViewSet)
router.register("hashtags", HashtagViewSet)

urlpatterns = router.urls