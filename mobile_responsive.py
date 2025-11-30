"""
PowerPy Phase 4 - Mobile Responsive & PWA System
Progressive Web App features with mobile-first responsive design
"""

import json
import base64
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
import hashlib
from pathlib import Path

# Service Worker and PWA
import asyncio
from urllib.parse import urlparse

# Web Framework for PWA
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse, FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

# CSS Framework (Bootstrap-like styling)
from jinja2 import Template

# Mobile detection and responsive utilities
import httpx

# Configure logging
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class MobileDevice:
    """Mobile device information"""
    user_agent: str
    device_type: str  # mobile, tablet, desktop
    os: str
    browser: str
    screen_width: Optional[int] = None
    screen_height: Optional[int] = None
    viewport_width: Optional[int] = None
    viewport_height: Optional[int] = None
    pixel_ratio: Optional[float] = None
    touch_support: bool = False
    is_pwa_installable: bool = False

@dataclass
class PWAConfig:
    """PWA configuration"""
    app_name: str = "PowerPy"
    short_name: str = "PowerPy"
    description: str = "Enterprise Business Intelligence Platform"
    theme_color: str = "#007bff"
    background_color: str = "#ffffff"
    display: str = "standalone"  # standalone, fullscreen, minimal-ui
    orientation: str = "any"  # portrait, landscape, any
    start_url: str = "/"
    scope: str = "/"
    lang: str = "en"
    icons: List[Dict[str, str]] = field(default_factory=list)
    shortcuts: List[Dict[str, str]] = field(default_factory=list)
    categories: List[str] = field(default_factory=lambda: ["productivity", "business"])
    screenshots: List[Dict[str, str]] = field(default_factory=list)

@dataclass
class ResponsiveBreakpoint:
    """CSS breakpoint configuration"""
    name: str
    min_width: int
    max_width: Optional[int] = None
    description: str = ""

@dataclass
class ComponentVisibility:
    """Component visibility rules for different devices"""
    component_id: str
    visible_on_mobile: bool = True
    visible_on_tablet: bool = True
    visible_on_desktop: bool = True
    hide_on_small: bool = False
    show_on_large: bool = False

class MobileDeviceDetector:
    """Detect and classify mobile devices"""
    
    # Common user agents for detection
    MOBILE_UA_PATTERNS = [
        'Mobile', 'Android', 'iPhone', 'iPad', 'iPod', 'BlackBerry', 
        'IEMobile', 'Opera Mini', 'Windows Phone', 'webOS'
    ]
    
    TABLET_UA_PATTERNS = [
        'iPad', 'Android.*Tablet', 'Tablet', 'Kindle'
    ]
    
    BROWSER_PATTERNS = {
        'Chrome': ['Chrome', 'CriOS'],
        'Firefox': ['Firefox', 'FxiOS'],
        'Safari': ['Safari'],
        'Edge': ['Edg'],
        'Opera': ['Opera', 'OPR'],
        'Samsung': ['SamsungBrowser']
    }
    
    OS_PATTERNS = {
        'iOS': ['iPhone', 'iPad', 'iPod'],
        'Android': ['Android'],
        'Windows': ['Windows'],
        'macOS': ['Macintosh', 'Mac OS X'],
        'Linux': ['Linux']
    }
    
    @classmethod
    def detect_device(cls, user_agent: str) -> MobileDevice:
        """Detect device type and properties from user agent"""
        try:
            user_agent = user_agent.lower()
            
            # Detect device type
            device_type = "desktop"
            if any(pattern.lower() in user_agent for pattern in cls.TABLET_UA_PATTERNS):
                device_type = "tablet"
            elif any(pattern.lower() in user_agent for pattern in cls.MOBILE_UA_PATTERNS):
                device_type = "mobile"
            
            # Detect operating system
            os = "unknown"
            for os_name, patterns in cls.OS_PATTERNS.items():
                if any(pattern.lower() in user_agent for pattern in patterns):
                    os = os_name
                    break
            
            # Detect browser
            browser = "unknown"
            for browser_name, patterns in cls.BROWSER_PATTERNS.items():
                if any(pattern.lower() in user_agent for pattern in patterns):
                    browser = browser_name
                    break
            
            # Check PWA installability
            is_pwa_installable = device_type in ["mobile", "tablet"]
            
            return MobileDevice(
                user_agent=user_agent,
                device_type=device_type,
                os=os,
                browser=browser,
                is_pwa_installable=is_pwa_installable
            )
            
        except Exception as e:
            logger.error(f"Device detection failed: {e}")
            return MobileDevice(
                user_agent=user_agent,
                device_type="desktop",
                os="unknown",
                browser="unknown"
            )

class ResponsiveCSSGenerator:
    """Generate responsive CSS for different screen sizes"""
    
    BREAKPOINTS = {
        'xs': ResponsiveBreakpoint(name='xs', min_width=0, max_width=575, description='Extra small devices'),
        'sm': ResponsiveBreakpoint(name='sm', min_width=576, max_width=767, description='Small devices'),
        'md': ResponsiveBreakpoint(name='md', min_width=768, max_width=991, description='Medium devices'),
        'lg': ResponsiveBreakpoint(name='lg', min_width=992, max_width=1199, description='Large devices'),
        'xl': ResponsiveBreakpoint(name='xl', min_width=1200, max_width=1399, description='Extra large devices'),
        'xxl': ResponsiveBreakpoint(name='xxl', min_width=1400, description='Extra extra large devices')
    }
    
    @classmethod
    def generate_base_css(cls) -> str:
        """Generate base responsive CSS"""
        return """
        /* PowerPy Mobile Responsive Base Styles */
        
        :root {
            --primary-color: #007bff;
            --secondary-color: #6c757d;
            --success-color: #28a745;
            --danger-color: #dc3545;
            --warning-color: #ffc107;
            --info-color: #17a2b8;
            --light-color: #f8f9fa;
            --dark-color: #343a40;
            --white: #ffffff;
            --black: #000000;
            
            /* Breakpoint variables */
            --bs-breakpoint-xs: 0;
            --bs-breakpoint-sm: 576px;
            --bs-breakpoint-md: 768px;
            --bs-breakpoint-lg: 992px;
            --bs-breakpoint-xl: 1200px;
            --bs-breakpoint-xxl: 1400px;
            
            /* Spacing */
            --bs-spacer: 1rem;
            --bs-border-radius: 0.375rem;
            --bs-border-radius-sm: 0.25rem;
            --bs-border-radius-lg: 0.5rem;
            --bs-border-radius-xl: 1rem;
            --bs-border-radius-2xl: 2rem;
            
            /* Shadows */
            --bs-box-shadow-sm: 0 0.125rem 0.25rem rgba(0, 0, 0, 0.075);
            --bs-box-shadow: 0 0.5rem 1rem rgba(0, 0, 0, 0.15);
            --bs-box-shadow-lg: 0 1rem 3rem rgba(0, 0, 0, 0.175);
            
            /* Transitions */
            --bs-transition: all 0.15s ease-in-out;
        }
        
        /* Reset and base styles */
        * {
            box-sizing: border-box;
        }
        
        html {
            font-size: 14px;
            scroll-behavior: smooth;
        }
        
        body {
            margin: 0;
            padding: 0;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            line-height: 1.6;
            color: var(--dark-color);
            background-color: var(--white);
            overflow-x: hidden;
        }
        
        /* Container system */
        .container {
            width: 100%;
            padding-right: 0.75rem;
            padding-left: 0.75rem;
            margin-right: auto;
            margin-left: auto;
        }
        
        .container-fluid {
            width: 100%;
            padding-right: 0.75rem;
            padding-left: 0.75rem;
            margin-right: auto;
            margin-left: auto;
        }
        
        /* Row and column system */
        .row {
            --bs-gutter-x: 1.5rem;
            --bs-gutter-y: 0;
            display: flex;
            flex-wrap: wrap;
            margin-top: calc(-1 * var(--bs-gutter-y));
            margin-right: calc(-0.5 * var(--bs-gutter-x));
            margin-left: calc(-0.5 * var(--bs-gutter-x));
        }
        
        .row > * {
            flex-shrink: 0;
            width: 100%;
            max-width: 100%;
            padding-right: calc(var(--bs-gutter-x) * 0.5);
            padding-left: calc(var(--bs-gutter-x) * 0.5);
            margin-top: var(--bs-gutter-y);
        }
        
        /* Flex utilities */
        .d-flex { display: flex !important; }
        .d-inline-flex { display: inline-flex !important; }
        .flex-row { flex-direction: row !important; }
        .flex-column { flex-direction: column !important; }
        .flex-wrap { flex-wrap: wrap !important; }
        .flex-nowrap { flex-wrap: nowrap !important; }
        .justify-content-start { justify-content: flex-start !important; }
        .justify-content-end { justify-content: flex-end !important; }
        .justify-content-center { justify-content: center !important; }
        .justify-content-between { justify-content: space-between !important; }
        .justify-content-around { justify-content: space-around !important; }
        .align-items-start { align-items: flex-start !important; }
        .align-items-end { align-items: flex-end !important; }
        .align-items-center { align-items: center !important; }
        .align-items-baseline { align-items: baseline !important; }
        .align-items-stretch { align-items: stretch !important; }
        
        /* Spacing utilities */
        .m-0 { margin: 0 !important; }
        .m-1 { margin: 0.25rem !important; }
        .m-2 { margin: 0.5rem !important; }
        .m-3 { margin: 1rem !important; }
        .m-4 { margin: 1.5rem !important; }
        .m-5 { margin: 3rem !important; }
        
        .p-0 { padding: 0 !important; }
        .p-1 { padding: 0.25rem !important; }
        .p-2 { padding: 0.5rem !important; }
        .p-3 { padding: 1rem !important; }
        .p-4 { padding: 1.5rem !important; }
        .p-5 { padding: 3rem !important; }
        
        /* Text utilities */
        .text-center { text-align: center !important; }
        .text-left { text-align: left !important; }
        .text-right { text-align: right !important; }
        .text-nowrap { white-space: nowrap !important; }
        .text-truncate {
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }
        
        /* Display utilities */
        .d-none { display: none !important; }
        .d-inline { display: inline !important; }
        .d-inline-block { display: inline-block !important; }
        .d-block { display: block !important; }
        
        /* Card component */
        .card {
            position: relative;
            display: flex;
            flex-direction: column;
            min-width: 0;
            word-wrap: break-word;
            background-color: var(--white);
            background-clip: border-box;
            border: 1px solid rgba(0, 0, 0, 0.125);
            border-radius: var(--bs-border-radius);
            box-shadow: var(--bs-box-shadow-sm);
        }
        
        .card-body {
            flex: 1 1 auto;
            padding: 1rem 1rem;
        }
        
        .card-header {
            padding: 0.5rem 1rem;
            margin-bottom: 0;
            background-color: rgba(0, 0, 0, 0.03);
            border-bottom: 1px solid rgba(0, 0, 0, 0.125);
        }
        
        .card-footer {
            padding: 0.5rem 1rem;
            background-color: rgba(0, 0, 0, 0.03);
            border-top: 1px solid rgba(0, 0, 0, 0.125);
        }
        
        /* Button styles */
        .btn {
            display: inline-block;
            font-weight: 400;
            line-height: 1.5;
            color: var(--dark-color);
            text-align: center;
            text-decoration: none;
            vertical-align: middle;
            cursor: pointer;
            user-select: none;
            background-color: transparent;
            border: 1px solid transparent;
            padding: 0.375rem 0.75rem;
            font-size: 1rem;
            border-radius: var(--bs-border-radius);
            transition: var(--bs-transition);
        }
        
        .btn:hover {
            color: var(--dark-color);
            text-decoration: none;
        }
        
        .btn:focus {
            outline: 0;
            box-shadow: 0 0 0 0.25rem rgba(0, 123, 255, 0.25);
        }
        
        .btn-primary {
            color: var(--white);
            background-color: var(--primary-color);
            border-color: var(--primary-color);
        }
        
        .btn-primary:hover {
            background-color: #0056b3;
            border-color: #0056b3;
        }
        
        .btn-secondary {
            color: var(--white);
            background-color: var(--secondary-color);
            border-color: var(--secondary-color);
        }
        
        .btn-success {
            color: var(--white);
            background-color: var(--success-color);
            border-color: var(--success-color);
        }
        
        .btn-danger {
            color: var(--white);
            background-color: var(--danger-color);
            border-color: var(--danger-color);
        }
        
        /* Form controls */
        .form-control {
            display: block;
            width: 100%;
            padding: 0.375rem 0.75rem;
            font-size: 1rem;
            font-weight: 400;
            line-height: 1.5;
            color: var(--dark-color);
            background-color: var(--white);
            background-clip: padding-box;
            border: 1px solid #ced4da;
            border-radius: var(--bs-border-radius);
            transition: border-color 0.15s ease-in-out, box-shadow 0.15s ease-in-out;
        }
        
        .form-control:focus {
            color: var(--dark-color);
            background-color: var(--white);
            border-color: #80bdff;
            outline: 0;
            box-shadow: 0 0 0 0.25rem rgba(0, 123, 255, 0.25);
        }
        
        /* Navigation */
        .navbar {
            position: relative;
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            padding-top: 0.5rem;
            padding-bottom: 0.5rem;
            background-color: var(--white);
            box-shadow: var(--bs-box-shadow-sm);
        }
        
        .navbar-brand {
            padding-top: 0.3125rem;
            padding-bottom: 0.3125rem;
            margin-right: 1rem;
            font-size: 1.25rem;
            text-decoration: none;
            white-space: nowrap;
            color: var(--primary-color);
            font-weight: bold;
        }
        
        .navbar-nav {
            display: flex;
            flex-direction: column;
            padding-left: 0;
            margin-bottom: 0;
            list-style: none;
        }
        
        .nav-link {
            display: block;
            padding: 0.5rem 1rem;
            color: var(--dark-color);
            text-decoration: none;
            transition: color 0.15s ease-in-out, background-color 0.15s ease-in-out;
        }
        
        .nav-link:hover {
            color: var(--primary-color);
        }
        
        /* Responsive adjustments for mobile */
        @media (max-width: 767.98px) {
            html {
                font-size: 13px;
            }
            
            .container {
                padding-right: 0.5rem;
                padding-left: 0.5rem;
            }
            
            .card-body {
                padding: 0.75rem;
            }
            
            .btn {
                padding: 0.5rem 1rem;
                font-size: 0.875rem;
            }
            
            .navbar {
                padding: 0.25rem 0.5rem;
            }
            
            .navbar-brand {
                font-size: 1.125rem;
            }
            
            /* Stack cards on mobile */
            .row > .col,
            .row > [class*="col-"] {
                margin-bottom: 1rem;
            }
            
            /* Full width buttons on mobile */
            .btn {
                width: 100%;
                margin-bottom: 0.5rem;
            }
            
            .btn:last-child {
                margin-bottom: 0;
            }
        }
        """
    
    @classmethod
    def generate_responsive_breakpoint_css(cls) -> str:
        """Generate CSS for responsive breakpoints"""
        css = ""
        
        for breakpoint_name, breakpoint in cls.BREAKPOINTS.items():
            if breakpoint_name == 'xs':
                continue  # xs is base styles
            
            min_width = breakpoint.min_width
            
            if breakpoint.max_width:
                max_width = breakpoint.max_width + 0.02
                css += f"""
        /* {breakpoint.description} ({min_width}px to {breakpoint.max_width}px) */
        @media (min-width: {min_width}px) and (max-width: {max_width}px) {{
            .container {{
                max-width: {breakpoint.max_width - 30}px;
            }}
            
            /* Column classes */
            .col-{breakpoint_name} {{ flex: 0 0 auto; width: auto; }}
            .col-{breakpoint_name}-1 {{ flex: 0 0 auto; width: 8.33333333%; }}
            .col-{breakpoint_name}-2 {{ flex: 0 0 auto; width: 16.66666667%; }}
            .col-{breakpoint_name}-3 {{ flex: 0 0 auto; width: 25%; }}
            .col-{breakpoint_name}-4 {{ flex: 0 0 auto; width: 33.33333333%; }}
            .col-{breakpoint_name}-5 {{ flex: 0 0 auto; width: 41.66666667%; }}
            .col-{breakpoint_name}-6 {{ flex: 0 0 auto; width: 50%; }}
            .col-{breakpoint_name}-7 {{ flex: 0 0 auto; width: 58.33333333%; }}
            .col-{breakpoint_name}-8 {{ flex: 0 0 auto; width: 66.66666667%; }}
            .col-{breakpoint_name}-9 {{ flex: 0 0 auto; width: 75%; }}
            .col-{breakpoint_name}-10 {{ flex: 0 0 auto; width: 83.33333333%; }}
            .col-{breakpoint_name}-11 {{ flex: 0 0 auto; width: 91.66666667%; }}
            .col-{breakpoint_name}-12 {{ flex: 0 0 auto; width: 100%; }}
            
            /* Display utilities */
            .d-{breakpoint_name}-none {{ display: none !important; }}
            .d-{breakpoint_name}-inline {{ display: inline !important; }}
            .d-{breakpoint_name}-inline-block {{ display: inline-block !important; }}
            .d-{breakpoint_name}-block {{ display: block !important; }}
            .d-{breakpoint_name}-flex {{ display: flex !important; }}
            .d-{breakpoint_name}-inline-flex {{ display: inline-flex !important; }}
            
            /* Text alignment */
            .text-{breakpoint_name}-start {{ text-align: left !important; }}
            .text-{breakpoint_name}-end {{ text-align: right !important; }}
            .text-{breakpoint_name}-center {{ text-align: center !important; }}
        }}
        """
            else:
                css += f"""
        /* {breakpoint.description} (≥{min_width}px) */
        @media (min-width: {min_width}px) {{
            .container {{
                max-width: {min_width - 30}px;
            }}
            
            /* Column classes */
            .col-{breakpoint_name} {{ flex: 0 0 auto; width: auto; }}
            .col-{breakpoint_name}-1 {{ flex: 0 0 auto; width: 8.33333333%; }}
            .col-{breakpoint_name}-2 {{ flex: 0 0 auto; width: 16.66666667%; }}
            .col-{breakpoint_name}-3 {{ flex: 0 0 auto; width: 25%; }}
            .col-{breakpoint_name}-4 {{ flex: 0 0 auto; width: 33.33333333%; }}
            .col-{breakpoint_name}-5 {{ flex: 0 0 auto; width: 41.66666667%; }}
            .col-{breakpoint_name}-6 {{ flex: 0 0 auto; width: 50%; }}
            .col-{breakpoint_name}-7 {{ flex: 0 0 auto; width: 58.33333333%; }}
            .col-{breakpoint_name}-8 {{ flex: 0 0 auto; width: 66.66666667%; }}
            .col-{breakpoint_name}-9 {{ flex: 0 0 auto; width: 75%; }}
            .col-{breakpoint_name}-10 {{ flex: 0 0 auto; width: 83.33333333%; }}
            .col-{breakpoint_name}-11 {{ flex: 0 0 auto; width: 91.66666667%; }}
            .col-{breakpoint_name}-12 {{ flex: 0 0 auto; width: 100%; }}
            
            /* Display utilities */
            .d-{breakpoint_name}-none {{ display: none !important; }}
            .d-{breakpoint_name}-inline {{ display: inline !important; }}
            .d-{breakpoint_name}-inline-block {{ display: inline-block !important; }}
            .d-{breakpoint_name}-block {{ display: block !important; }}
            .d-{breakpoint_name}-flex {{ display: flex !important; }}
            .d-{breakpoint_name}-inline-flex {{ display: inline-flex !important; }}
            
            /* Text alignment */
            .text-{breakpoint_name}-start {{ text-align: left !important; }}
            .text-{breakpoint_name}-end {{ text-align: right !important; }}
            .text-{breakpoint_name}-center {{ text-align: center !important; }}
        }}
        """
        
        return css

class PWAHelper:
    """Progressive Web App helper functions"""
    
    @classmethod
    def generate_manifest_json(cls, config: PWAConfig) -> str:
        """Generate PWA manifest.json"""
        manifest = {
            "name": config.app_name,
            "short_name": config.short_name,
            "description": config.description,
            "theme_color": config.theme_color,
            "background_color": config.background_color,
            "display": config.display,
            "orientation": config.orientation,
            "scope": config.scope,
            "start_url": config.start_url,
            "lang": config.lang,
            "categories": config.categories,
            "icons": config.icons,
            "shortcuts": config.shortcuts,
            "screenshots": config.screenshots
        }
        
        return json.dumps(manifest, indent=2)
    
    @classmethod
    def generate_service_worker(cls) -> str:
        """Generate service worker for PWA"""
        return """
        // PowerPy Service Worker
        const CACHE_NAME = 'powerpy-v1';
        const urlsToCache = [
            '/',
            '/static/css/mobile-responsive.css',
            '/static/js/app.js',
            '/static/icons/icon-192x192.png',
            '/static/icons/icon-512x512.png'
        ];
        
        // Install event
        self.addEventListener('install', (event) => {
            event.waitUntil(
                caches.open(CACHE_NAME)
                    .then((cache) => {
                        console.log('Opened cache');
                        return cache.addAll(urlsToCache);
                    })
            );
        });
        
        // Fetch event
        self.addEventListener('fetch', (event) => {
            event.respondWith(
                caches.match(event.request)
                    .then((response) => {
                        // Return cached version or fetch from network
                        if (response) {
                            return response;
                        }
                        
                        return fetch(event.request).then((response) => {
                            // Check if valid response
                            if (!response || response.status !== 200 || response.type !== 'basic') {
                                return response;
                            }
                            
                            // Clone the response
                            const responseToCache = response.clone();
                            
                            caches.open(CACHE_NAME)
                                .then((cache) => {
                                    cache.put(event.request, responseToCache);
                                });
                            
                            return response;
                        });
                    })
            );
        });
        
        // Activate event
        self.addEventListener('activate', (event) => {
            event.waitUntil(
                caches.keys().then((cacheNames) => {
                    return Promise.all(
                        cacheNames.map((cacheName) => {
                            if (cacheName !== CACHE_NAME) {
                                return caches.delete(cacheName);
                            }
                        })
                    );
                })
            );
        });
        
        // Background sync
        self.addEventListener('sync', (event) => {
            if (event.tag === 'background-sync') {
                event.waitUntil(
                    // Perform background synchronization
                    doBackgroundSync()
                );
            }
        });
        
        // Push notifications
        self.addEventListener('push', (event) => {
            const options = {
                body: event.data ? event.data.text() : 'New PowerPy update available',
                icon: '/static/icons/icon-192x192.png',
                badge: '/static/icons/badge-72x72.png',
                vibrate: [100, 50, 100],
                data: {
                    dateOfArrival: Date.now(),
                    primaryKey: 1
                },
                actions: [
                    {
                        action: 'explore',
                        title: 'View Details',
                        icon: '/static/icons/checkmark.png'
                    },
                    {
                        action: 'close',
                        title: 'Close',
                        icon: '/static/icons/xmark.png'
                    }
                ]
            };
            
            event.waitUntil(
                self.registration.showNotification('PowerPy', options)
            );
        });
        
        // Notification click
        self.addEventListener('notificationclick', (event) => {
            event.notification.close();
            
            if (event.action === 'explore') {
                event.waitUntil(
                    clients.openWindow('/')
                );
            }
        });
        
        // Background sync function
        function doBackgroundSync() {
            return new Promise((resolve) => {
                // Implement background synchronization logic
                console.log('Background sync performed');
                resolve();
            });
        }
        """
    
    @classmethod
    def generate_app_shell_html(cls, config: PWAConfig) -> str:
        """Generate app shell HTML for PWA"""
        return f"""
        <!DOCTYPE html>
        <html lang="{config.lang}">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <meta name="theme-color" content="{config.theme_color}">
            <meta name="description" content="{config.description}">
            
            <!-- PWA Manifest -->
            <link rel="manifest" href="/manifest.json">
            
            <!-- Icons -->
            <link rel="icon" type="image/png" sizes="32x32" href="/static/icons/favicon-32x32.png">
            <link rel="icon" type="image/png" sizes="16x16" href="/static/icons/favicon-16x16.png">
            <link rel="apple-touch-icon" href="/static/icons/apple-touch-icon.png">
            <link rel="mask-icon" href="/static/icons/safari-pinned-tab.svg" color="{config.theme_color}">
            
            <!-- Mobile optimizations -->
            <meta name="mobile-web-app-capable" content="yes">
            <meta name="apple-mobile-web-app-capable" content="yes">
            <meta name="apple-mobile-web-app-status-bar-style" content="default">
            <meta name="apple-mobile-web-app-title" content="{config.app_name}">
            
            <!-- Preload critical resources -->
            <link rel="preload" href="/static/css/mobile-responsive.css" as="style">
            <link rel="preload" href="/static/js/app.js" as="script">
            
            <!-- Stylesheets -->
            <link rel="stylesheet" href="/static/css/mobile-responsive.css">
            
            <title>{config.app_name}</title>
            
            <!-- Loading spinner -->
            <style>
                #loading-spinner {{
                    position: fixed;
                    top: 0;
                    left: 0;
                    width: 100%;
                    height: 100%;
                    background: {config.background_color};
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    z-index: 9999;
                }}
                
                .spinner {{
                    width: 50px;
                    height: 50px;
                    border: 3px solid #f3f3f3;
                    border-top: 3px solid {config.theme_color};
                    border-radius: 50%;
                    animation: spin 1s linear infinite;
                }}
                
                @keyframes spin {{
                    0% {{ transform: rotate(0deg); }}
                    100% {{ transform: rotate(360deg); }}
                }}
            </style>
        </head>
        <body>
            <div id="loading-spinner">
                <div class="spinner"></div>
            </div>
            
            <!-- Main app content -->
            <div id="app" style="display: none;">
                <!-- Navigation -->
                <nav class="navbar">
                    <div class="container">
                        <a class="navbar-brand" href="/">{config.app_name}</a>
                        
                        <!-- Mobile menu toggle -->
                        <button class="btn btn-outline-primary d-md-none" id="mobile-menu-toggle">
                            Menu
                        </button>
                        
                        <!-- Desktop navigation -->
                        <div class="navbar-nav d-none d-md-flex flex-row">
                            <a class="nav-link" href="/dashboard">Dashboard</a>
                            <a class="nav-link" href="/datasets">Datasets</a>
                            <a class="nav-link" href="/analytics">Analytics</a>
                            <a class="nav-link" href="/collaboration">Collaboration</a>
                        </div>
                    </div>
                </nav>
                
                <!-- Main content area -->
                <main class="container mt-3">
                    <div id="content">
                        <!-- Content will be loaded here -->
                    </div>
                </main>
                
                <!-- Bottom navigation for mobile -->
                <nav class="navbar fixed-bottom d-md-none">
                    <div class="container">
                        <a class="nav-link" href="/dashboard">Dashboard</a>
                        <a class="nav-link" href="/datasets">Data</a>
                        <a class="nav-link" href="/analytics">Analytics</a>
                        <a class="nav-link" href="/profile">Profile</a>
                    </div>
                </nav>
            </div>
            
            <!-- Service Worker registration -->
            <script>
                if ('serviceWorker' in navigator) {{
                    window.addEventListener('load', () => {{
                        navigator.serviceWorker.register('/sw.js')
                            .then((registration) => {{
                                console.log('SW registered: ', registration);
                            }})
                            .catch((registrationError) => {{
                                console.log('SW registration failed: ', registrationError);
                            }});
                    }});
                }}
                
                // PWA install prompt
                let deferredPrompt;
                window.addEventListener('beforeinstallprompt', (e) => {{
                    e.preventDefault();
                    deferredPrompt = e;
                    
                    // Show install button
                    const installBtn = document.getElementById('install-btn');
                    if (installBtn) {{
                        installBtn.style.display = 'block';
                        installBtn.addEventListener('click', () => {{
                            deferredPrompt.prompt();
                            deferredPrompt.userChoice.then((choiceResult) => {{
                                deferredPrompt = null;
                                installBtn.style.display = 'none';
                            }});
                        }});
                    }}
                }});
                
                // Hide loading spinner and show app
                window.addEventListener('load', () => {{
                    setTimeout(() => {{
                        document.getElementById('loading-spinner').style.display = 'none';
                        document.getElementById('app').style.display = 'block';
                    }}, 1000);
                }});
                
                // Mobile menu toggle
                document.addEventListener('DOMContentLoaded', () => {{
                    const mobileMenuToggle = document.getElementById('mobile-menu-toggle');
                    const navbarNav = document.querySelector('.navbar-nav');
                    
                    if (mobileMenuToggle) {{
                        mobileMenuToggle.addEventListener('click', () => {{
                            navbarNav.classList.toggle('d-none');
                        }});
                    }}
                }});
            </script>
        </body>
        </html>
        """

class MobileOptimizedStreamlit:
    """Mobile-optimized Streamlit wrapper"""
    
    @staticmethod
    def generate_mobile_styles() -> str:
        """Generate mobile-optimized CSS for Streamlit"""
        return """
        /* Mobile-optimized Streamlit styles */
        
        /* Override Streamlit's default styles for mobile */
        .main .block-container {
            padding-top: 1rem !important;
            padding-bottom: 1rem !important;
            padding-left: 0.5rem !important;
            padding-right: 0.5rem !important;
        }
        
        /* Mobile-friendly input elements */
        .stTextInput > div > div > input,
        .stTextArea > div > div > textarea,
        .stSelectbox > div > div > div,
        .stMultiselect > div > div > div {
            font-size: 16px !important; /* Prevent zoom on iOS */
            padding: 0.5rem !important;
            border-radius: 0.375rem !important;
        }
        
        /* Mobile-friendly buttons */
        .stButton > button {
            font-size: 16px !important;
            padding: 0.5rem 1rem !important;
            border-radius: 0.375rem !important;
            width: 100% !important;
            margin-bottom: 0.5rem !important;
        }
        
        /* Responsive charts */
        .deck-gl {
            width: 100% !important;
            height: 300px !important;
        }
        
        .plotly-graph-div {
            width: 100% !important;
            overflow-x: auto !important;
        }
        
        /* Mobile-friendly data tables */
        .dataframe {
            font-size: 14px !important;
            overflow-x: auto !important;
            display: block !important;
        }
        
        .dataframe thead,
        .dataframe tbody,
        .dataframe th,
        .dataframe td,
        .dataframe tr {
            display: block !important;
        }
        
        .dataframe thead tr {
            position: absolute !important;
            top: -9999px !important;
            left: -9999px !important;
        }
        
        .dataframe tr {
            border: 1px solid #ccc !important;
            margin-bottom: 10px !important;
            padding: 10px !important;
            border-radius: 5px !important;
        }
        
        .dataframe td {
            border: none !important;
            position: relative !important;
            padding-left: 50% !important;
            padding: 5px 5px 5px 50% !important;
        }
        
        .dataframe td:before {
            content: attr(data-th) ": " !important;
            position: absolute !important;
            left: 6px !important;
            width: 45% !important;
            font-weight: bold !important;
        }
        
        /* Mobile navigation */
        .stTabs {
            display: flex !important;
            overflow-x: auto !important;
        }
        
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px !important;
        }
        
        .stTabs [data-baseweb="tab"] {
            min-width: max-content !important;
            padding: 0.5rem 1rem !important;
        }
        
        /* Hide elements on mobile */
        @media (max-width: 767px) {
            .stSidebar {
                position: relative !important;
                transform: translateX(-100%);
                transition: transform 0.3s ease !important;
                z-index: 999 !important;
            }
            
            .stSidebar.show {
                transform: translateX(0) !important;
            }
            
            .mobile-sidebar-toggle {
                display: block !important;
                position: fixed !important;
                top: 10px !important;
                right: 10px !important;
                z-index: 1000 !important;
            }
        }
        
        /* Loading states */
        .stSpinner > div {
            width: 40px !important;
            height: 40px !important;
        }
        
        /* Error messages */
        .stException {
            background-color: #f8d7da !important;
            border: 1px solid #f5c6cb !important;
            color: #721c24 !important;
            padding: 1rem !important;
            border-radius: 0.375rem !important;
            margin: 1rem 0 !important;
        }
        
        /* Success messages */
        .stSuccess {
            background-color: #d4edda !important;
            border: 1px solid #c3e6cb !important;
            color: #155724 !important;
            padding: 1rem !important;
            border-radius: 0.375rem !important;
            margin: 1rem 0 !important;
        }
        """
    
    @staticmethod
    def generate_mobile_javascript() -> str:
        """Generate mobile-optimized JavaScript for Streamlit"""
        return """
        // Mobile optimization JavaScript
        
        // Prevent zoom on input focus (iOS)
        document.addEventListener('touchstart', function(event) {
            if (event.touches.length > 1) {
                event.preventDefault();
            }
        });
        
        let lastTouchEnd = 0;
        document.addEventListener('touchend', function(event) {
            const now = (new Date()).getTime();
            if (now - lastTouchEnd <= 300) {
                event.preventDefault();
            }
            lastTouchEnd = now;
        }, false);
        
        // Add viewport meta tag for iOS
        const viewport = document.querySelector('meta[name="viewport"]');
        if (viewport) {
            viewport.setAttribute('content', 
                'width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no');
        }
        
        // Responsive table handling
        function makeTablesResponsive() {
            const tables = document.querySelectorAll('.dataframe');
            tables.forEach(table => {
                const headers = Array.from(table.querySelectorAll('th')).map(th => th.textContent.trim());
                const rows = table.querySelectorAll('tbody tr');
                
                rows.forEach(row => {
                    const cells = row.querySelectorAll('td');
                    cells.forEach((cell, index) => {
                        if (headers[index]) {
                            cell.setAttribute('data-th', headers[index]);
                        }
                    });
                });
            });
        }
        
        // Initialize responsive tables when DOM is ready
        document.addEventListener('DOMContentLoaded', makeTablesResponsive);
        
        // Re-initialize when Streamlit content changes
        const observer = new MutationObserver(makeTablesResponsive);
        observer.observe(document.body, {
            childList: true,
            subtree: true
        });
        
        // Mobile sidebar toggle
        function toggleMobileSidebar() {
            const sidebar = document.querySelector('.stSidebar');
            if (sidebar) {
                sidebar.classList.toggle('show');
            }
        }
        
        // Add mobile sidebar toggle button
        function addMobileSidebarToggle() {
            if (window.innerWidth <= 767) {
                let toggleBtn = document.querySelector('.mobile-sidebar-toggle');
                if (!toggleBtn) {
                    toggleBtn = document.createElement('button');
                    toggleBtn.className = 'mobile-sidebar-toggle btn btn-primary';
                    toggleBtn.innerHTML = '☰ Menu';
                    toggleBtn.onclick = toggleMobileSidebar;
                    document.body.appendChild(toggleBtn);
                }
            }
        }
        
        // Initialize mobile toggle button
        document.addEventListener('DOMContentLoaded', addMobileSidebarToggle);
        window.addEventListener('resize', addMobileSidebarToggle);
        
        // Touch gestures for navigation
        let touchStartX = 0;
        let touchEndX = 0;
        
        document.addEventListener('touchstart', function(event) {
            touchStartX = event.changedTouches[0].screenX;
        });
        
        document.addEventListener('touchend', function(event) {
            touchEndX = event.changedTouches[0].screenX;
            handleSwipe();
        });
        
        function handleSwipe() {
            const swipeThreshold = 50;
            const diff = touchStartX - touchEndX;
            
            if (Math.abs(diff) > swipeThreshold) {
                if (diff > 0) {
                    // Swipe left - could navigate to next page
                    console.log('Swipe left detected');
                } else {
                    // Swipe right - could navigate to previous page
                    console.log('Swipe right detected');
                }
            }
        }
        
        // Offline detection
        window.addEventListener('online', function() {
            console.log('App is online');
            // Could show success message or sync data
        });
        
        window.addEventListener('offline', function() {
            console.log('App is offline');
            // Could show offline message or cache data
        });
        
        // Performance monitoring
        if ('performance' in window) {
            window.addEventListener('load', function() {
                setTimeout(function() {
                    const perfData = performance.getEntriesByType('navigation')[0];
                    if (perfData) {
                        console.log('Page load time:', perfData.loadEventEnd - perfData.loadEventStart, 'ms');
                    }
                }, 0);
            });
        }
        """

# Main Mobile and PWA Manager
class MobilePWAManager:
    """Main manager for mobile and PWA features"""
    
    def __init__(self):
        self.device_detector = MobileDeviceDetector()
        self.css_generator = ResponsiveCSSGenerator()
        self.pwa_helper = PWAHelper()
        self.streamlit_mobile = MobileOptimizedStreamlit()
    
    def generate_complete_mobile_css(self) -> str:
        """Generate complete mobile-responsive CSS"""
        base_css = self.css_generator.generate_base_css()
        breakpoint_css = self.css_generator.generate_responsive_breakpoint_css()
        streamlit_css = self.streamlit_mobile.generate_mobile_styles()
        
        return f"{base_css}\n\n{breakpoint_css}\n\n{streamlit_css}"
    
    def create_pwa_configuration(self, custom_config: Dict[str, Any] = None) -> PWAConfig:
        """Create PWA configuration"""
        config = PWAConfig()
        
        if custom_config:
            for key, value in custom_config.items():
                if hasattr(config, key):
                    setattr(config, key, value)
        
        # Add default icons if not specified
        if not config.icons:
            config.icons = [
                {
                    "src": "/static/icons/icon-72x72.png",
                    "sizes": "72x72",
                    "type": "image/png"
                },
                {
                    "src": "/static/icons/icon-96x96.png", 
                    "sizes": "96x96",
                    "type": "image/png"
                },
                {
                    "src": "/static/icons/icon-128x128.png",
                    "sizes": "128x128", 
                    "type": "image/png"
                },
                {
                    "src": "/static/icons/icon-144x144.png",
                    "sizes": "144x144",
                    "type": "image/png"
                },
                {
                    "src": "/static/icons/icon-152x152.png",
                    "sizes": "152x152",
                    "type": "image/png"
                },
                {
                    "src": "/static/icons/icon-192x192.png",
                    "sizes": "192x192",
                    "type": "image/png"
                },
                {
                    "src": "/static/icons/icon-384x384.png",
                    "sizes": "384x384", 
                    "type": "image/png"
                },
                {
                    "src": "/static/icons/icon-512x512.png",
                    "sizes": "512x512",
                    "type": "image/png"
                }
            ]
        
        return config
    
    def detect_mobile_features(self, request: Request) -> Dict[str, Any]:
        """Detect mobile features and capabilities"""
        user_agent = request.headers.get("user-agent", "")
        device = self.device_detector.detect_device(user_agent)
        
        features = {
            "device_type": device.device_type,
            "os": device.os,
            "browser": device.browser,
            "is_mobile": device.device_type == "mobile",
            "is_tablet": device.device_type == "tablet",
            "is_desktop": device.device_type == "desktop",
            "supports_pwa": device.is_pwa_installable,
            "touch_support": device.touch_support,
            "user_agent": user_agent
        }
        
        return features
    
    def generate_mobile_app_shell(self, config: PWAConfig) -> str:
        """Generate complete mobile app shell"""
        return self.pwa_helper.generate_app_shell_html(config)
    
    def create_mobile_optimized_html(self, content: str, request: Request, config: PWAConfig = None) -> str:
        """Create mobile-optimized HTML page"""
        if config is None:
            config = self.create_pwa_configuration()
        
        # Detect device features
        features = self.detect_mobile_features(request)
        
        # Generate mobile CSS
        mobile_css = self.generate_complete_mobile_css()
        
        # Generate JavaScript
        mobile_js = self.streamlit_mobile.generate_mobile_javascript()
        
        return f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
            <meta name="theme-color" content="{config.theme_color}">
            <meta name="description" content="{config.description}">
            <meta name="mobile-web-app-capable" content="yes">
            <meta name="apple-mobile-web-app-capable" content="yes">
            <meta name="apple-mobile-web-app-status-bar-style" content="default">
            <meta name="apple-mobile-web-app-title" content="{config.app_name}">
            
            <!-- PWA Manifest -->
            <link rel="manifest" href="/manifest.json">
            
            <title>{config.app_name}</title>
            
            <style>
                {mobile_css}
                
                /* Device-specific styles */
                {f'''
                @media (max-width: 767px) {{
                    .desktop-only {{ display: none !important; }}
                    .mobile-optimized {{ padding: 0.5rem !important; }}
                }}
                ''' if features['is_mobile'] else ''}
                
                {f'''
                @media (min-width: 768px) and (max-width: 1023px) {{
                    .mobile-only {{ display: none !important; }}
                    .tablet-optimized {{ padding: 1rem !important; }}
                }}
                ''' if features['is_tablet'] else ''}
                
                {f'''
                @media (min-width: 1024px) {{
                    .mobile-only {{ display: none !important; }}
                    .desktop-only {{ display: block !important; }}
                }}
                ''' if features['is_desktop'] else ''}
            </style>
        </head>
        <body>
            <div class="container-fluid p-0">
                {content}
            </div>
            
            <script>
                // Device detection and feature detection
                window.deviceFeatures = {json.dumps(features)};
                
                // Mobile optimizations
                {mobile_js}
                
                // Service worker registration for PWA
                if ('serviceWorker' in navigator && window.deviceFeatures.supports_pwa) {{
                    window.addEventListener('load', () => {{
                        navigator.serviceWorker.register('/sw.js')
                            .then((registration) => {{
                                console.log('PWA Service Worker registered');
                            }})
                            .catch((error) => {{
                                console.log('Service Worker registration failed:', error);
                            }});
                    }});
                }}
            </script>
        </body>
        </html>
        """

# Export main classes
__all__ = [
    'MobilePWAManager',
    'MobileDeviceDetector',
    'ResponsiveCSSGenerator',
    'PWAHelper',
    'MobileOptimizedStreamlit',
    'PWAConfig',
    'MobileDevice',
    'ResponsiveBreakpoint'
]