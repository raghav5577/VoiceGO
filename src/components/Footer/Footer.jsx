import { Link } from 'react-router-dom'
import { Mic, Github, Twitter, Linkedin, Mail, ArrowUpRight } from 'lucide-react'
import './Footer.css'

const Footer = () => {
  const currentYear = new Date().getFullYear()

  const footerLinks = {
    product: [
      { label: 'Features', path: '/features' },
      { label: 'How It Works', path: '/how-it-works' },
      { label: 'Pricing', path: '/pricing' },
      { label: 'Dashboard', path: '/dashboard' },
    ],
    company: [
      { label: 'About Us', path: '/about' },
      { label: 'Contact', path: '/contact' },
      { label: 'Careers', path: '#' },
      { label: 'Blog', path: '#' },
    ],
    resources: [
      { label: 'Documentation', path: '#' },
      { label: 'API Reference', path: '#' },
      { label: 'Status', path: '#' },
      { label: 'Changelog', path: '#' },
    ],
    legal: [
      { label: 'Privacy Policy', path: '#' },
      { label: 'Terms of Service', path: '#' },
      { label: 'Cookie Policy', path: '#' },
    ],
  }

  return (
    <footer className="footer" id="main-footer">
      <div className="footer__glow" aria-hidden="true" />
      <div className="container">
        <div className="footer__top">
          {/* Brand */}
          <div className="footer__brand">
            <Link to="/" className="footer__logo">
              <div className="footer__logo-icon">
                <Mic size={18} />
              </div>
              <span>Voice<span className="gradient-text">GO</span></span>
            </Link>
            <p className="footer__tagline">
              Agentic AI-powered voice assistance that understands, resolves, and delights your customers — autonomously.
            </p>
            <div className="footer__socials">
              <a href="#" className="footer__social" aria-label="Twitter" id="footer-social-twitter">
                <Twitter size={18} />
              </a>
              <a href="#" className="footer__social" aria-label="GitHub" id="footer-social-github">
                <Github size={18} />
              </a>
              <a href="#" className="footer__social" aria-label="LinkedIn" id="footer-social-linkedin">
                <Linkedin size={18} />
              </a>
              <a href="#" className="footer__social" aria-label="Email" id="footer-social-email">
                <Mail size={18} />
              </a>
            </div>
          </div>

          {/* Links */}
          <div className="footer__links-grid">
            {Object.entries(footerLinks).map(([category, links]) => (
              <div className="footer__link-group" key={category}>
                <h4 className="footer__link-title">{category}</h4>
                <ul className="footer__link-list">
                  {links.map((link) => (
                    <li key={link.label}>
                      <Link to={link.path} className="footer__link">
                        {link.label}
                        <ArrowUpRight size={12} className="footer__link-arrow" />
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>

        {/* Bottom */}
        <div className="footer__bottom">
          <p className="footer__copyright">
            © {currentYear} VoiceGO. All rights reserved.
          </p>
          <p className="footer__made-with">
            Built by <span className="gradient-text">Raghav</span>
          </p>
        </div>
      </div>
    </footer>
  )
}

export default Footer
