class CorsMiddleware:
    """Allow the vanilla JS frontend to call the API from another origin in development."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method == "OPTIONS":
            from django.http import HttpResponse

            response = HttpResponse()
            self._set_headers(response)
            return response

        response = self.get_response(request)
        self._set_headers(response)
        return response

    @staticmethod
    def _set_headers(response):
        response["Access-Control-Allow-Origin"] = "*"
        response["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        response["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
