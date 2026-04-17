from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.utils.deprecation import MiddlewareMixin
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import json
import logging

logger = logging.getLogger(__name__)


class CSRFTokenMiddleware(MiddlewareMixin):
    """
    CSRF Token中间件
    为前端提供CSRF token获取接口
    """
    
    def process_request(self, request):
        """
        处理请求，为特定路径提供CSRF token
        """
        if request.path == '/api/csrf-token/' and request.method == 'GET':
            csrf_token = get_token(request)
            return JsonResponse({
                'code': 200,
                'message': 'CSRF token获取成功',
                'data': {
                    'csrf_token': csrf_token
                }
            })
        return None


class SecurityHeadersMiddleware(MiddlewareMixin):
    """
    安全头中间件
    为响应添加安全相关的HTTP头
    """
    
    def process_response(self, request, response):
        """
        为响应添加安全头
        """
        # 防止点击劫持
        if not response.get('X-Frame-Options'):
            response['X-Frame-Options'] = 'SAMEORIGIN'
        
        # 防止MIME类型嗅探
        response['X-Content-Type-Options'] = 'nosniff'
        
        # XSS防护
        response['X-XSS-Protection'] = '1; mode=block'
        
        # 推荐安全策略
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # 权限策略
        response['Permissions-Policy'] = (
            'geolocation=(), '
            'microphone=(), '
            'camera=(), '
            'payment=(), '
            'usb=()'
        )
        
        return response


class RequestLoggingMiddleware(MiddlewareMixin):
    """
    请求日志中间件
    记录API请求的详细信息
    """
    
    def process_request(self, request):
        """
        记录请求开始时间
        """
        import time
        request._start_time = time.time()
        
        # 记录敏感操作
        sensitive_paths = ['/api/auth/login', '/api/auth/register', '/api/auth/change-password']
        if any(request.path.startswith(path) for path in sensitive_paths):
            logger.info(f"敏感操作请求: {request.method} {request.path} from {self.get_client_ip(request)}")
    
    def process_response(self, request, response):
        """
        记录请求完成信息
        """
        if hasattr(request, '_start_time'):
            import time
            duration = time.time() - request._start_time
            
            # 记录慢请求
            if duration > 2.0:  # 超过2秒的请求
                logger.warning(
                    f"慢请求: {request.method} {request.path} "
                    f"耗时: {duration:.2f}s "
                    f"状态码: {response.status_code} "
                    f"来源: {self.get_client_ip(request)}"
                )
            
            # 记录错误请求
            if response.status_code >= 400:
                logger.error(
                    f"错误请求: {request.method} {request.path} "
                    f"状态码: {response.status_code} "
                    f"来源: {self.get_client_ip(request)}"
                )
        
        return response
    
    def get_client_ip(self, request):
        """
        获取客户端真实IP地址
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class APIResponseMiddleware(MiddlewareMixin):
    """
    API响应格式化中间件
    统一API响应格式
    """
    
    def process_response(self, request, response):
        """
        处理API响应格式
        """
        # 只处理API请求
        if not request.path.startswith('/api/'):
            return response
        
        # 只处理JSON响应
        if response.get('Content-Type', '').startswith('application/json'):
            try:
                # 解析响应内容
                if hasattr(response, 'data'):
                    # DRF响应
                    pass
                elif response.content:
                    # 普通Django响应
                    content = json.loads(response.content.decode('utf-8'))
                    
                    # 如果响应格式不符合标准，进行格式化
                    if not isinstance(content, dict) or 'code' not in content:
                        formatted_content = {
                            'code': response.status_code,
                            'message': self.get_status_message(response.status_code),
                            'data': content if content else None
                        }
                        response.content = json.dumps(formatted_content, ensure_ascii=False)
                        response['Content-Length'] = len(response.content)
            except (json.JSONDecodeError, UnicodeDecodeError):
                # 如果不是有效的JSON，跳过处理
                pass
        
        return response
    
    def get_status_message(self, status_code):
        """
        根据状态码获取默认消息
        """
        status_messages = {
            200: '请求成功',
            201: '创建成功',
            204: '删除成功',
            400: '请求参数错误',
            401: '未授权访问',
            403: '权限不足',
            404: '资源不存在',
            405: '请求方法不允许',
            422: '数据验证失败',
            429: '请求过于频繁',
            500: '服务器内部错误',
        }
        return status_messages.get(status_code, '未知状态')