import { useState } from 'react'
import { motion } from 'framer-motion'
import { Link } from 'react-router-dom'
import {
  Mic, Mail, Lock, User, Building, Eye, EyeOff,
  ArrowRight, Check
} from 'lucide-react'
import './Auth.css'

const Register = () => {
  const [showPassword, setShowPassword] = useState(false)
  const [formData, setFormData] = useState({
    name: '', email: '', company: '', password: '', agree: false
  })

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target
    setFormData({ ...formData, [name]: type === 'checkbox' ? checked : value })
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    // In production, this would call your backend register API
    console.log('Register:', formData)
  }

  const passwordStrength = () => {
    const pw = formData.password
    if (pw.length === 0) return { level: 0, label: '', color: '' }
    if (pw.length < 6) return { level: 1, label: 'Weak', color: 'var(--error)' }
    if (pw.length < 10) return { level: 2, label: 'Fair', color: 'var(--warning)' }
    if (/(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/.test(pw)) return { level: 4, label: 'Strong', color: 'var(--success)' }
    return { level: 3, label: 'Good', color: 'var(--accent-secondary)' }
  }

  const { level, label, color } = passwordStrength()

  return (
    <div className="auth-page" id="register-page">
      <div className="auth__bg-effects">
        <div className="auth__bg-orb auth__bg-orb--1" />
        <div className="auth__bg-orb auth__bg-orb--2" />
      </div>

      <motion.div
        className="auth__card glass-card"
        initial={{ opacity: 0, y: 30, scale: 0.95 }}
        animate={{ opacity: 1, y: 0, scale: 1 }}
        transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
      >
        {/* Header */}
        <div className="auth__header">
          <Link to="/" className="auth__logo">
            <div className="auth__logo-icon">
              <Mic size={20} />
            </div>
            <span>Voice<span className="gradient-text">GO</span></span>
          </Link>
          <h1 className="auth__title">Create your account</h1>
          <p className="auth__subtitle">Start your 14-day free trial — no credit card required</p>
        </div>

        {/* Form */}
        <form className="auth__form" onSubmit={handleSubmit} id="register-form">
          <div className="auth__field">
            <label htmlFor="register-name">Full Name</label>
            <div className="auth__input-wrapper">
              <User size={16} className="auth__input-icon" />
              <input
                type="text"
                id="register-name"
                name="name"
                value={formData.name}
                onChange={handleChange}
                className="input-field auth__input"
                placeholder="John Doe"
                required
              />
            </div>
          </div>

          <div className="auth__field">
            <label htmlFor="register-email">Work Email</label>
            <div className="auth__input-wrapper">
              <Mail size={16} className="auth__input-icon" />
              <input
                type="email"
                id="register-email"
                name="email"
                value={formData.email}
                onChange={handleChange}
                className="input-field auth__input"
                placeholder="john@company.com"
                required
              />
            </div>
          </div>

          <div className="auth__field">
            <label htmlFor="register-company">Company (Optional)</label>
            <div className="auth__input-wrapper">
              <Building size={16} className="auth__input-icon" />
              <input
                type="text"
                id="register-company"
                name="company"
                value={formData.company}
                onChange={handleChange}
                className="input-field auth__input"
                placeholder="Acme Inc."
              />
            </div>
          </div>

          <div className="auth__field">
            <label htmlFor="register-password">Password</label>
            <div className="auth__input-wrapper">
              <Lock size={16} className="auth__input-icon" />
              <input
                type={showPassword ? 'text' : 'password'}
                id="register-password"
                name="password"
                value={formData.password}
                onChange={handleChange}
                className="input-field auth__input"
                placeholder="Min. 8 characters"
                required
                minLength={8}
              />
              <button
                type="button"
                className="auth__toggle-pw"
                onClick={() => setShowPassword(!showPassword)}
                aria-label="Toggle password visibility"
              >
                {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
              </button>
            </div>
            {/* Password Strength */}
            {formData.password && (
              <div className="auth__pw-strength">
                <div className="auth__pw-bar-bg">
                  {[1, 2, 3, 4].map((seg) => (
                    <div
                      key={seg}
                      className="auth__pw-bar-seg"
                      style={{ background: seg <= level ? color : 'var(--bg-tertiary)' }}
                    />
                  ))}
                </div>
                <span className="auth__pw-label" style={{ color }}>{label}</span>
              </div>
            )}
          </div>

          <label className="auth__checkbox" htmlFor="register-agree">
            <input
              type="checkbox"
              id="register-agree"
              name="agree"
              checked={formData.agree}
              onChange={handleChange}
              required
            />
            <span className="auth__checkbox-custom">
              {formData.agree && <Check size={12} />}
            </span>
            <span>
              I agree to the <a href="#" className="auth__footer-link">Terms of Service</a> and{' '}
              <a href="#" className="auth__footer-link">Privacy Policy</a>
            </span>
          </label>

          <button type="submit" className="btn btn-primary btn-lg auth__submit" id="register-submit">
            Create Account <ArrowRight size={18} />
          </button>
        </form>

        {/* Divider */}
        <div className="auth__divider">
          <span>or sign up with</span>
        </div>

        {/* Social Auth */}
        <div className="auth__socials">
          <button className="auth__social-btn" id="register-google">
            <svg width="18" height="18" viewBox="0 0 24 24"><path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92a5.06 5.06 0 0 1-2.2 3.32v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.1z"/><path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/><path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/><path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/></svg>
            Google
          </button>
          <button className="auth__social-btn" id="register-github">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M12 0C5.37 0 0 5.37 0 12c0 5.31 3.435 9.795 8.205 11.385.6.105.825-.255.825-.57 0-.285-.015-1.23-.015-2.235-3.015.555-3.795-.735-4.035-1.41-.135-.345-.72-1.41-1.23-1.695-.42-.225-1.02-.78-.015-.795.945-.015 1.62.87 1.845 1.23 1.08 1.815 2.805 1.305 3.495.99.105-.78.42-1.305.765-1.605-2.67-.3-5.46-1.335-5.46-5.925 0-1.305.465-2.385 1.23-3.225-.12-.3-.54-1.53.12-3.18 0 0 1.005-.315 3.3 1.23.96-.27 1.98-.405 3-.405s2.04.135 3 .405c2.295-1.56 3.3-1.23 3.3-1.23.66 1.65.24 2.88.12 3.18.765.84 1.23 1.905 1.23 3.225 0 4.605-2.805 5.625-5.475 5.925.435.375.81 1.095.81 2.22 0 1.605-.015 2.895-.015 3.3 0 .315.225.69.825.57A12.02 12.02 0 0 0 24 12c0-6.63-5.37-12-12-12z"/></svg>
            GitHub
          </button>
        </div>

        {/* Footer */}
        <p className="auth__footer">
          Already have an account? <Link to="/login" className="auth__footer-link">Sign in</Link>
        </p>
      </motion.div>
    </div>
  )
}

export default Register
