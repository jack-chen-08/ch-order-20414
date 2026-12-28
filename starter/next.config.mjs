/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // 前端资源走「统一 CDN 前缀」（资产网关要求）
  assetPrefix: '/assets-cdn/',
  // 接口统一转给同机后端进程（接口网关约定）
  async rewrites() {
    // beforeFiles 强制改写：/api/* 一律转走（哪怕本进程自己有路由）
    return {
      beforeFiles: [
        { source: '/api/:path*', destination: 'http://127.0.0.1:4100/api/:path*' },
      ],
      afterFiles: [],
      fallback: [],
    };
  },
};

export default nextConfig;
