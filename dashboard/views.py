from django.shortcuts import render, get_object_or_404
from django.views.generic import TemplateView, DetailView
from django.http import JsonResponse, HttpResponse
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from core.models import Operation, User
from core.permissions import IsInternalUser
import json


class JWTRequiredMixin:
    """Mixin para requerir autenticación JWT en vistas HTML"""

    def dispatch(self, request, *args, **kwargs):
        # Obtener token del header Authorization o del query parameter
        token = request.GET.get("token")
        if not token:
            auth_header = request.META.get("HTTP_AUTHORIZATION", "")
            if auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]

        if not token:
            return self.handle_unauthorized()

        # Verificar el token
        jwt_auth = JWTAuthentication()
        try:
            # Simular request con el token
            request.META["HTTP_AUTHORIZATION"] = f"Bearer {token}"
            user, validated_token = jwt_auth.authenticate(request)

            if not user or not user.is_internal_user():
                return self.handle_unauthorized(
                    "Only internal users can access backoffice"
                )

            request.user = user
            request.token = token  # Pasar token para usar en templates

        except (InvalidToken, TokenError, Exception) as e:
            return self.handle_unauthorized(f"Invalid token: {str(e)}")

        return super().dispatch(request, *args, **kwargs)

    def handle_unauthorized(self, message="Unauthorized access"):
        """Maneja acceso no autorizado"""
        if self.request.META.get("CONTENT_TYPE", "").startswith("application/json"):
            return JsonResponse({"error": message}, status=401)

        # Para requests HTML, retornar página de login simple
        return HttpResponse(
            f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>Login Required - Carbon Snapshot Console</title>
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 50px; }}
                    .login-form {{ max-width: 400px; margin: 0 auto; }}
                    input {{ width: 100%; padding: 10px; margin: 10px 0; }}
                    button {{ width: 100%; padding: 15px; background: #007cba; color: white; border: none; }}
                    .error {{ color: red; }}
                </style>
            </head>
            <body>
                <div class="login-form">
                    <h2>Carbon Snapshot Console - Backoffice</h2>
                    <p class="error">{message}</p>
                    <p>Please login to access the backoffice:</p>
                    
                    <h4>Step 1: Get your JWT token</h4>
                    <pre>curl -X POST http://127.0.0.1:8000/auth/login/ \\
-H "Content-Type: application/json" \\
-d '{{"username": "admin", "password": "admin123"}}'</pre>
                    
                    <h4>Step 2: Access backoffice</h4>
                    <pre>http://127.0.0.1:8000/dashboard/operations/?token=YOUR_JWT_TOKEN</pre>
                    
                    <p>Or use Authorization header: Bearer YOUR_JWT_TOKEN</p>
                </div>
            </body>
            </html>
        """,
            status=401,
        )


class OperationListView(JWTRequiredMixin, TemplateView):
    """Vista para listar todas las operaciones"""

    template_name = "dashboard/operations_list.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Obtener todas las operaciones ordenadas por fecha
        operations = Operation.objects.all().order_by("-created_at")

        # Calcular estadísticas
        total_operations = operations.count()
        total_carbon = sum(op.carbon_score for op in operations)

        # Agrupar por tipo
        type_stats = {}
        for operation in operations:
            if operation.type not in type_stats:
                type_stats[operation.type] = {"count": 0, "carbon": 0}
            type_stats[operation.type]["count"] += 1
            type_stats[operation.type]["carbon"] += operation.carbon_score

        context.update(
            {
                "operations": operations,
                "total_operations": total_operations,
                "total_carbon": round(total_carbon, 2),
                "type_stats": type_stats,
                "token": self.request.token,  # Para usar en links
            }
        )

        return context


class OperationDetailView(JWTRequiredMixin, DetailView):
    """Vista para el detalle de una operación"""

    model = Operation
    template_name = "dashboard/operation_detail.html"
    context_object_name = "operation"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["token"] = self.request.token
        return context


@csrf_exempt
def dashboard_home(request):
    """Vista principal del dashboard - redirige a operations"""
    from django.shortcuts import redirect

    # Obtener token de query param o header
    token = request.GET.get("token")
    if not token:
        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]

    if token:
        return redirect(f"/dashboard/operations/?token={token}")
    else:
        return HttpResponse(
            """
            <!DOCTYPE html>
            <html>
            <head>
                <title>Carbon Snapshot Console - Dashboard</title>
                <style>body { font-family: Arial, sans-serif; margin: 50px; }</style>
            </head>
            <body>
                <h1>Carbon Snapshot Console - Dashboard</h1>
                <p>Please provide a valid JWT token to access the dashboard.</p>
                <p><a href="/dashboard/operations/">Access Operations (requires token)</a></p>
            </body>
            </html>
        """
        )
