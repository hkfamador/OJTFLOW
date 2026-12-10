from django.http import JsonResponse, HttpResponseForbidden
from django.shortcuts import redirect


class RoleBasedAccessMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path

        is_public = path == "/" or any(
            path.startswith(p) for p in ("/auth/", "/login/", "/register/", "/logout/", "/static/", "/admin/")
        )

        if not is_public and not request.user.is_authenticated:
            if path.startswith("/api/"):
                return JsonResponse({"error": "Authentication required."}, status=401)
            return redirect("/auth/")

        if request.user.is_authenticated:
            if (path.startswith("/student/") or path.startswith("/api/student/")) and request.user.role != "STUDENT":
                if path.startswith("/api/"):
                    return JsonResponse({"error": "HTTP 403 Forbidden: Student Trainee role required."}, status=403)
                return HttpResponseForbidden("403 Forbidden: Student Trainee access only.")

            if (path.startswith("/faculty/") or path.startswith("/api/faculty/")) and request.user.role != "FACULTY":
                if path.startswith("/api/"):
                    return JsonResponse({"error": "HTTP 403 Forbidden: Faculty Advisor role required."}, status=403)
                return HttpResponseForbidden("403 Forbidden: Faculty Advisor access only.")

        return self.get_response(request)
