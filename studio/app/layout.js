import './styles.css';

export const metadata = {
  title: { default: 'Data Engineering Studio', template: '%s | Data Engineering Studio' },
  description: 'Worked data engineering projects for the ten-week course and additional practice labs.',
};

export default function Layout({ children }) {
  return (
    <html lang="en">
      <body>
        <a className="skip-link" href="#main">Skip to content</a>
        <header className="site-header">
          <div className="shell site-header-inner">
            <a className="wordmark" href="/">Data Engineering Studio</a>
          </div>
        </header>
        <main className="shell" id="main" tabIndex={-1}>{children}</main>
      </body>
    </html>
  );
}
