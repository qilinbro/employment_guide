// 就业指南系统 - 主要JavaScript功能

$(document).ready(function() {
    // 初始化工具提示
    initTooltips();
    
    // 初始化警告框自动关闭
    initAlerts();
    
    // 初始化搜索功能
    initSearch();
    
    // 初始化职位申请功能
    initJobApplication();
    
    // 初始化表单验证
    initFormValidation();
    
    // 初始化动画效果
    initAnimations();
});

// 初始化工具提示
function initTooltips() {
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// 初始化警告框自动关闭
function initAlerts() {
    // 3秒后自动关闭成功消息
    $('.alert-success').delay(3000).fadeOut('slow');
    
    // 5秒后自动关闭信息消息
    $('.alert-info').delay(5000).fadeOut('slow');
}

// 初始化搜索功能
function initSearch() {
    // 搜索框自动完成
    $('#search-input').on('input', function() {
        const query = $(this).val();
        if (query.length >= 2) {
            debounce(performSearch, 300)(query);
        }
    });
    
    // 高级搜索切换
    $('#toggle-advanced-search').click(function() {
        $('#advanced-search').slideToggle();
        const icon = $(this).find('i');
        icon.toggleClass('bi-chevron-down bi-chevron-up');
    });
}

// 防抖函数
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// 执行搜索
function performSearch(query) {
    // 这里可以添加AJAX搜索建议功能
    console.log('搜索:', query);
}

// 初始化职位申请功能
function initJobApplication() {
    // 职位申请按钮
    $('.btn-apply-job').click(function(e) {
        e.preventDefault();
        
        const jobId = $(this).data('job-id');
        const button = $(this);
        
        // 显示加载状态
        button.prop('disabled', true);
        button.html('<span class="loading"></span> 申请中...');
        
        // 发送AJAX请求
        $.ajax({
            url: `/jobs/apply/${jobId}`,
            type: 'POST',
            headers: {
                'X-CSRFToken': $('meta[name=csrf-token]').attr('content')
            },
            success: function(response) {
                if (response.success) {
                    button.removeClass('btn-primary').addClass('btn-success');
                    button.html('<i class="bi bi-check"></i> 申请成功');
                    showNotification('申请成功！', 'success');
                } else {
                    button.prop('disabled', false);
                    button.html('<i class="bi bi-send"></i> 申请职位');
                    showNotification(response.message || '申请失败，请重试', 'error');
                }
            },
            error: function() {
                button.prop('disabled', false);
                button.html('<i class="bi bi-send"></i> 申请职位');
                showNotification('网络错误，请重试', 'error');
            }
        });
    });
    
    // 收藏职位功能
    $('.btn-favorite-job').click(function(e) {
        e.preventDefault();
        const button = $(this);
        const icon = button.find('i');
        
        // 切换收藏状态
        if (icon.hasClass('bi-heart')) {
            icon.removeClass('bi-heart').addClass('bi-heart-fill');
            button.removeClass('btn-outline-danger').addClass('btn-danger');
            showNotification('已收藏', 'success');
        } else {
            icon.removeClass('bi-heart-fill').addClass('bi-heart');
            button.removeClass('btn-danger').addClass('btn-outline-danger');
            showNotification('已取消收藏', 'info');
        }
    });
}

// 显示通知
function showNotification(message, type = 'info') {
    const alertClass = type === 'error' ? 'alert-danger' : `alert-${type}`;
    const alertHtml = `
        <div class="alert ${alertClass} alert-dismissible fade show notification-alert" role="alert" style="position: fixed; top: 20px; right: 20px; z-index: 9999; min-width: 300px;">
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    $('body').append(alertHtml);
    
    // 3秒后自动关闭
    setTimeout(function() {
        $('.notification-alert').fadeOut('slow', function() {
            $(this).remove();
        });
    }, 3000);
}

// 初始化表单验证
function initFormValidation() {
    // 实时验证邮箱格式
    $('input[type="email"]').on('blur', function() {
        const email = $(this).val();
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        
        if (email && !emailRegex.test(email)) {
            $(this).addClass('is-invalid');
            if (!$(this).next('.invalid-feedback').length) {
                $(this).after('<div class="invalid-feedback">请输入有效的邮箱地址</div>');
            }
        } else {
            $(this).removeClass('is-invalid');
            $(this).next('.invalid-feedback').remove();
        }
    });
    
    // 实时验证手机号格式
    $('input[name="phone"]').on('blur', function() {
        const phone = $(this).val();
        const phoneRegex = /^1[3-9]\d{9}$/;
        
        if (phone && !phoneRegex.test(phone)) {
            $(this).addClass('is-invalid');
            if (!$(this).next('.invalid-feedback').length) {
                $(this).after('<div class="invalid-feedback">请输入有效的手机号码</div>');
            }
        } else {
            $(this).removeClass('is-invalid');
            $(this).next('.invalid-feedback').remove();
        }
    });
    
    // 密码强度检查
    $('input[type="password"]').on('input', function() {
        const password = $(this).val();
        const strength = checkPasswordStrength(password);
        
        // 移除旧的强度指示器
        $(this).parent().find('.password-strength').remove();
        
        if (password.length > 0) {
            const strengthHtml = `
                <div class="password-strength mt-1">
                    <div class="progress" style="height: 5px;">
                        <div class="progress-bar ${strength.class}" style="width: ${strength.width}%"></div>
                    </div>
                    <small class="text-muted">${strength.text}</small>
                </div>
            `;
            $(this).parent().append(strengthHtml);
        }
    });
}

// 检查密码强度
function checkPasswordStrength(password) {
    if (password.length < 6) {
        return { width: 25, class: 'bg-danger', text: '密码太短' };
    }
    
    let score = 0;
    if (password.length >= 8) score++;
    if (/[a-z]/.test(password)) score++;
    if (/[A-Z]/.test(password)) score++;
    if (/[0-9]/.test(password)) score++;
    if (/[^A-Za-z0-9]/.test(password)) score++;
    
    switch (score) {
        case 0:
        case 1:
            return { width: 25, class: 'bg-danger', text: '弱' };
        case 2:
            return { width: 50, class: 'bg-warning', text: '一般' };
        case 3:
            return { width: 75, class: 'bg-info', text: '良好' };
        case 4:
        case 5:
            return { width: 100, class: 'bg-success', text: '强' };
        default:
            return { width: 25, class: 'bg-danger', text: '弱' };
    }
}

// 初始化动画效果
function initAnimations() {
    // 滚动时添加动画
    $(window).scroll(function() {
        $('.fade-in').each(function() {
            const elementTop = $(this).offset().top;
            const elementBottom = elementTop + $(this).outerHeight();
            const viewportTop = $(window).scrollTop();
            const viewportBottom = viewportTop + $(window).height();
            
            if (elementBottom > viewportTop && elementTop < viewportBottom) {
                $(this).addClass('animated fadeInUp');
            }
        });
    });
    
    // 卡片悬停效果
    $('.card').hover(
        function() {
            $(this).addClass('shadow-lg').removeClass('shadow-sm');
        },
        function() {
            $(this).addClass('shadow-sm').removeClass('shadow-lg');
        }
    );
}

// 图片懒加载
function initLazyLoad() {
    $('img[data-src]').each(function() {
        const img = $(this);
        const observer = new IntersectionObserver(function(entries) {
            entries.forEach(function(entry) {
                if (entry.isIntersecting) {
                    const imgElement = $(entry.target);
                    imgElement.attr('src', imgElement.data('src'));
                    imgElement.removeAttr('data-src');
                    observer.unobserve(entry.target);
                }
            });
        });
        observer.observe(this);
    });
}

// 工具函数
const utils = {
    // 格式化日期
    formatDate: function(dateString) {
        const date = new Date(dateString);
        const now = new Date();
        const diff = now - date;
        const days = Math.floor(diff / (1000 * 60 * 60 * 24));
        
        if (days === 0) {
            return '今天';
        } else if (days === 1) {
            return '昨天';
        } else if (days < 30) {
            return `${days}天前`;
        } else {
            return date.toLocaleDateString('zh-CN');
        }
    },
    
    // 格式化数字
    formatNumber: function(num) {
        return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    },
    
    // 复制到剪贴板
    copyToClipboard: function(text) {
        if (navigator.clipboard) {
            navigator.clipboard.writeText(text).then(() => {
                showNotification('已复制到剪贴板', 'success');
            });
        } else {
            // 兼容旧浏览器
            const textArea = document.createElement('textarea');
            textArea.value = text;
            document.body.appendChild(textArea);
            textArea.select();
            document.execCommand('copy');
            document.body.removeChild(textArea);
            showNotification('已复制到剪贴板', 'success');
        }
    },
    
    // 防抖函数
    debounce: debounce
};

// 暴露工具函数到全局
window.utils = utils;

// 页面加载完成后的回调
$(window).on('load', function() {
    // 初始化懒加载
    initLazyLoad();
    
    // 隐藏加载动画
    $('.loading-overlay').fadeOut();
});

// 管理后台特定功能
if (window.location.pathname.startsWith('/admin')) {
    initAdminFeatures();
}

function initAdminFeatures() {
    // 确认删除对话框
    $('.btn-delete').click(function(e) {
        e.preventDefault();
        const message = $(this).data('confirm') || '确定要删除吗？';
        if (confirm(message)) {
            window.location.href = $(this).attr('href');
        }
    });
    
    // 批量操作
    $('#select-all').change(function() {
        $('.item-checkbox').prop('checked', $(this).prop('checked'));
        updateBatchButtons();
    });
    
    $('.item-checkbox').change(function() {
        updateBatchButtons();
    });
    
    function updateBatchButtons() {
        const checkedCount = $('.item-checkbox:checked').length;
        $('.batch-actions').toggle(checkedCount > 0);
        $('.batch-count').text(checkedCount);
    }
    
    // 状态切换
    $('.status-toggle').click(function() {
        const button = $(this);
        const url = button.data('url');
        
        $.ajax({
            url: url,
            type: 'POST',
            headers: {
                'X-CSRFToken': $('meta[name=csrf-token]').attr('content')
            },
            success: function(response) {
                if (response.success) {
                    // 更新按钮状态
                    if (response.is_active !== undefined) {
                        button.toggleClass('btn-success btn-danger');
                        button.text(response.is_active ? '启用' : '禁用');
                    }
                    showNotification(response.message, 'success');
                } else {
                    showNotification(response.message || '操作失败', 'error');
                }
            },
            error: function() {
                showNotification('网络错误，请重试', 'error');
            }
        });
    });
}

// 导出主要功能
window.employmentGuide = {
    showNotification,
    utils,
    initTooltips,
    initAlerts,
    initSearch,
    initJobApplication,
    initFormValidation,
    initAnimations,
    initLazyLoad
};