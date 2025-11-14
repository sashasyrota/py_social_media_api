# SOCIAL MEDIA
<img src="photo_2025-11-14_18-08-41.jpg" width="500">

## Installing / Getting started

1) Installing docker
Install Docker from website
https://www.docker.com/get-started

After installing, you can check installed docker version
```shell
docker --version
```

2) Creation and installation images
In this step need to create app image
```shell
docker compose build
```

3Running containers
In this step we run containers from our images
```shell
docker compose up
```

## Developing
To understand how this app works, you can load data to DB
To do this, you need:
1) Exec into the container of app using this command:
`docker exec -it <app_container_name> bash`
2) Inside container load data from .json using this command:
`python manage.py loaddata social_media_data.json`
3) Open in browser page with `http://127.0.0.1:8000/`

## Login
To use functionality you can create own superuser or use this
email: `test@test.test_`
password: `testtest`

## Documentation
You can get a documentation on page:
`http://127.0.0.1:8000/api/schema/swagger-ui/` in browser
`http://127.0.0.1:8000/api/schema/` in yaml

## Features
* JWT authenticated
* Admin panel
* Documentation
* Managing post
* Following/Unfollowing users
* Like/dislike post
* Creation comments to post
* Selection of time creation by celery task
* Filtering profile by email
* Filtering post by tags
* Adding photo to profile
* Adding images to post


User Registration and Authentication:
Users should be able to register with their email and password to create an account.
Users should be able to login with their credentials and receive a token for authentication.
Users should be able to logout and invalidate their token.

User Profile:
+Users should be able to create and update their profile, including profile picture, bio, and other details.
+Users should be able to retrieve their own profile and view profiles of other users.
+Users should be able to search for users by username or other criteria.

Follow/Unfollow:
+Users should be able to follow and unfollow other users.
+Users should be able to view the list of users they are following and the list of users following them.

Post Creation and Retrieval:
+Users should be able to create new posts with text content and optional media attachments (e.g., images). (Adding images is optional task)
+Users should be able to retrieve their own posts and posts of users they are following.
+Users should be able to retrieve posts by hashtags or other criteria.

Likes and Comments (Optional):
+Users should be able to like and unlike posts. Users should be able to view the list of posts they have liked. Users should be able to add comments to posts and view comments on posts.

Schedule Post creation using Celery (Optional):
+Add possibility to schedule Post creation (you can select the time to create the Post before creating of it).

API Permissions:
+Only authenticated users should be able to perform actions such as creating posts, liking posts, and following/unfollowing users.
+Users should only be able to update and delete their own posts and comments.
+Users should only be able to update and delete their own profile.

API Documentation:
The API should be well-documented with clear instructions on how to use each endpoint.
The documentation should include sample API requests and responses for different endpoints.

Technical Requirements:
Use Django and Django REST framework to build the API.
Use token-based authentication for user authentication.
Use appropriate serializers for data validation and representation.
Use appropriate views and viewsets for handling CRUD operations on models.
Use appropriate URL routing for different API endpoints.
Use appropriate permissions and authentication classes to implement API permissions.
Follow best practices for RESTful API design and documentation.