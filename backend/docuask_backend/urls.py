import mimetypes
from pathlib import Path
from django.contrib import admin
from django.urls import path, re_path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponse, FileResponse

DIST_DIR = (Path(settings.BASE_DIR).parent / 'frontend' / 'dist').resolve()

# Ensure JS/CSS/SVG MIME types resolve consistently on Windows
EXPLICIT_MIME_TYPES = {
    '.js': 'application/javascript; charset=utf-8',
    '.mjs': 'application/javascript; charset=utf-8',
    '.css': 'text/css; charset=utf-8',
    '.svg': 'image/svg+xml',
    '.json': 'application/json',
    '.png': 'image/png',
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.ico': 'image/x-icon',
    '.html': 'text/html; charset=utf-8',
}


def _serve_dist_file(target_path: Path):
    try:
        resolved = target_path.resolve()
        resolved.relative_to(DIST_DIR)
    except Exception:
        return HttpResponse("Forbidden", status=403)

    if not resolved.is_file():
        return HttpResponse("Asset not found", status=404)

    ext = resolved.suffix.lower()
    content_type = EXPLICIT_MIME_TYPES.get(ext) or mimetypes.guess_type(str(resolved))[0] or 'application/octet-stream'
    return FileResponse(open(resolved, 'rb'), content_type=content_type)


def serve_react(request):
    index_file = DIST_DIR / 'index.html'
    if index_file.is_file():
        return HttpResponse(index_file.read_text(encoding='utf-8'), content_type='text/html; charset=utf-8')
    return HttpResponse("Frontend build not found. Run 'npm run build' in the frontend directory.", status=503)


def serve_assets(request, file_path):
    return _serve_dist_file(DIST_DIR / 'assets' / file_path)


def serve_root_static(request, file_name):
    return _serve_dist_file(DIST_DIR / file_name)


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('docuask_api.urls')),
    re_path(r'^assets/(?P<file_path>.+)$', serve_assets),
    re_path(r'^(?P<file_name>favicon\.svg|icons\.svg|robots\.txt)$', serve_root_static),
    re_path(r'^(?!api|admin|media|static).*$', serve_react),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
