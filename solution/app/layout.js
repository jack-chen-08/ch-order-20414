export const metadata = {
  title: 'FieldCheck 设备巡检台',
  description: '车间设备巡检点台账（虚构演示数据）',
};

export default function RootLayout({ children }) {
  return (
    <html lang="zh-CN">
      <head>
        <link rel="icon" href="data:," />
      </head>
      <body>
        <main style={{ maxWidth: 900, margin: '32px auto', fontFamily: 'system-ui, sans-serif' }}>
          {children}
        </main>
      </body>
    </html>
  );
}
