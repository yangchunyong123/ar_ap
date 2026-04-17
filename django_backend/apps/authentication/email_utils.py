# -*- coding: utf-8 -*-
"""
邮箱验证码工具模块
"""

import random
import string
from django.core.mail import send_mail
from django.conf import settings
from django.core.cache import cache
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import logging

logger = logging.getLogger(__name__)


class EmailVerificationService:
    """邮箱验证服务"""
    
    @staticmethod
    def generate_verification_code(length=6):
        """生成验证码"""
        return ''.join(random.choices(string.digits, k=length))
    
    @staticmethod
    def send_verification_email(email, purpose='register'):
        """
        发送验证码邮件
        
        Args:
            email: 邮箱地址
            purpose: 用途 (register, reset_password, change_email)
        
        Returns:
            dict: 发送结果
        """
        try:
            # 生成验证码
            code = EmailVerificationService.generate_verification_code()
            
            # 设置缓存key和过期时间
            cache_key = f"email_verification_{email.lower()}"
            expire_time = 300  # 5分钟
            
            # 检查发送频率限制
            rate_limit_key = f"email_rate_limit_{email.lower()}"
            if cache.get(rate_limit_key):
                return {
                    'success': False,
                    'message': '发送过于频繁，请稍后再试',
                    'code': 'RATE_LIMITED'
                }
            
            # 根据用途设置邮件内容
            subject_map = {
                'register': '注册验证码',
                'reset_password': '密码重置验证码',
                'change_email': '邮箱变更验证码'
            }
            
            template_map = {
                'register': 'emails/register_verification.html',
                'reset_password': 'emails/reset_password_verification.html',
                'change_email': 'emails/change_email_verification.html'
            }
            
            subject = subject_map.get(purpose, '验证码')
            template_name = template_map.get(purpose, 'emails/verification.html')
            
            # 渲染邮件内容
            context = {
                'code': code,
                'email': email,
                'expire_minutes': expire_time // 60,
                'purpose': purpose
            }
            
            try:
                html_message = render_to_string(template_name, context)
                plain_message = strip_tags(html_message)
            except Exception:
                # 如果模板不存在，使用默认内容
                plain_message = f"您的验证码是：{code}，有效期{expire_time // 60}分钟，请勿泄露给他人。"
                html_message = None
            
            # 发送邮件
            send_mail(
                subject=f"[{getattr(settings, 'SITE_NAME', '系统')}] {subject}",
                message=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                html_message=html_message,
                fail_silently=False
            )
            
            # 存储验证码到缓存
            cache.set(cache_key, code, expire_time)
            
            # 设置发送频率限制（60秒内不能重复发送）
            cache.set(rate_limit_key, True, 60)
            
            logger.info(f"验证码邮件发送成功: {email}, 用途: {purpose}")
            
            return {
                'success': True,
                'message': '验证码已发送，请查收邮件',
                'expire_time': expire_time
            }
            
        except Exception as e:
            logger.error(f"发送验证码邮件失败: {email}, 错误: {str(e)}")
            return {
                'success': False,
                'message': '邮件发送失败，请稍后重试',
                'error': str(e)
            }
    
    @staticmethod
    def verify_code(email, code):
        """
        验证验证码
        
        Args:
            email: 邮箱地址
            code: 验证码
        
        Returns:
            bool: 验证结果
        """
        cache_key = f"email_verification_{email.lower()}"
        cached_code = cache.get(cache_key)
        
        if not cached_code:
            return False
        
        if cached_code == code:
            # 验证成功后删除缓存
            cache.delete(cache_key)
            return True
        
        return False
    
    @staticmethod
    def clear_verification_code(email):
        """清除验证码缓存"""
        cache_key = f"email_verification_{email.lower()}"
        cache.delete(cache_key)
    
    @staticmethod
    def get_remaining_time(email):
        """获取验证码剩余有效时间"""
        cache_key = f"email_verification_{email.lower()}"
        return cache.ttl(cache_key) if hasattr(cache, 'ttl') else None


def send_welcome_email(user):
    """
    发送欢迎邮件
    
    Args:
        user: 用户对象
    """
    try:
        context = {
            'user': user,
            'site_name': getattr(settings, 'SITE_NAME', '系统'),
            'site_url': getattr(settings, 'SITE_URL', '')
        }
        
        try:
            html_message = render_to_string('emails/welcome.html', context)
            plain_message = strip_tags(html_message)
        except Exception:
            plain_message = f"欢迎注册{getattr(settings, 'SITE_NAME', '系统')}！"
            html_message = None
        
        send_mail(
            subject=f"[{getattr(settings, 'SITE_NAME', '系统')}] 欢迎注册",
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=True
        )
        
        logger.info(f"欢迎邮件发送成功: {user.email}")
        
    except Exception as e:
        logger.error(f"发送欢迎邮件失败: {user.email}, 错误: {str(e)}")