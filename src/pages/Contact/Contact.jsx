import { useState } from 'react'
import { motion } from 'framer-motion'
import {
  Mail, Phone, MapPin, Send, MessageCircle,
  Clock, Globe, Sparkles
} from 'lucide-react'
import './Contact.css'

const fadeUp = {
  hidden: { opacity: 0, y: 30 },
  visible: (i = 0) => ({
    opacity: 1, y: 0,
    transition: { delay: i * 0.08, duration: 0.5, ease: [0.22, 1, 0.36, 1] }
  })
}

const stagger = { visible: { transition: { staggerChildren: 0.06 } } }

const Contact = () => {
  const [formData, setFormData] = useState({
    name: '', email: '', company: '', subject: '', message: ''
  })
  const [submitted, setSubmitted] = useState(false)

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value })
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    // In production, this would send to your backend API
    setSubmitted(true)
    setTimeout(() => setSubmitted(false), 4000)
    setFormData({ name: '', email: '', company: '', subject: '', message: '' })
  }

  const contactInfo = [
    {
      icon: Mail,
      title: 'Email Us',
      value: 'hello@voicego.ai',
      desc: 'For general inquiries and partnerships'
    },
    {
      icon: Phone,
      title: 'Call Us',
      value: '+1 (555) 123-4567',
      desc: 'Mon-Fri, 9 AM — 6 PM EST'
    },
    {
      icon: MapPin,
      title: 'Visit Us',
      value: 'San Francisco, CA',
      desc: '123 Innovation Drive, Suite 400'
    },
    {
      icon: MessageCircle,
      title: 'Live Chat',
      value: 'Available 24/7',
      desc: 'Talk to our AI assistant in seconds'
    },
  ]

  return (
    <div className="contact-page" id="contact-page">
      {/* Hero */}
      <section className="contact-hero section" id="contact-hero">
        <div className="container">
          <motion.div
            className="section-header"
            initial="hidden"
            animate="visible"
            variants={stagger}
          >
            <motion.span className="badge" variants={fadeUp}>
              <Sparkles size={12} /> Get In Touch
            </motion.span>
            <motion.h1 className="section-title" variants={fadeUp}>
              Let's <span className="gradient-text">Talk</span>
            </motion.h1>
            <motion.p className="section-subtitle" variants={fadeUp}>
              Have questions about VoiceGO? Want a custom demo?
              Our team is ready to help you transform your customer support.
            </motion.p>
          </motion.div>
        </div>
      </section>

      {/* Contact Info Cards */}
      <section className="contact-info section" id="contact-info">
        <div className="container">
          <div className="contact-info__grid">
            {contactInfo.map(({ icon: Icon, title, value, desc }, i) => (
              <motion.div
                key={title}
                className="contact-info-card glass-card"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.1 }}
              >
                <div className="contact-info-card__icon">
                  <Icon size={22} />
                </div>
                <h3 className="contact-info-card__title">{title}</h3>
                <p className="contact-info-card__value">{value}</p>
                <p className="contact-info-card__desc">{desc}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Form */}
      <section className="contact-form-section section" id="contact-form-section">
        <div className="container">
          <div className="contact-form__wrapper">
            <motion.div
              className="contact-form__info"
              initial={{ opacity: 0, x: -30 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true }}
            >
              <h2>Send Us a <span className="gradient-text">Message</span></h2>
              <p>
                Fill out the form and our team will get back to you within 24 hours.
                For urgent inquiries, use our live chat or call us directly.
              </p>
              <div className="contact-form__highlights">
                <div className="contact-form__highlight">
                  <Clock size={18} />
                  <span>Average response time: 2 hours</span>
                </div>
                <div className="contact-form__highlight">
                  <Globe size={18} />
                  <span>Available in 50+ languages</span>
                </div>
                <div className="contact-form__highlight">
                  <MessageCircle size={18} />
                  <span>Dedicated support for Enterprise</span>
                </div>
              </div>
            </motion.div>

            <motion.form
              className="contact-form glass-card"
              onSubmit={handleSubmit}
              initial={{ opacity: 0, x: 30 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true }}
              id="contact-form"
            >
              <div className="contact-form__row">
                <div className="contact-form__group">
                  <label htmlFor="contact-name">Full Name</label>
                  <input
                    type="text"
                    id="contact-name"
                    name="name"
                    value={formData.name}
                    onChange={handleChange}
                    className="input-field"
                    placeholder="John Doe"
                    required
                  />
                </div>
                <div className="contact-form__group">
                  <label htmlFor="contact-email">Email</label>
                  <input
                    type="email"
                    id="contact-email"
                    name="email"
                    value={formData.email}
                    onChange={handleChange}
                    className="input-field"
                    placeholder="john@company.com"
                    required
                  />
                </div>
              </div>
              <div className="contact-form__row">
                <div className="contact-form__group">
                  <label htmlFor="contact-company">Company</label>
                  <input
                    type="text"
                    id="contact-company"
                    name="company"
                    value={formData.company}
                    onChange={handleChange}
                    className="input-field"
                    placeholder="Acme Inc."
                  />
                </div>
                <div className="contact-form__group">
                  <label htmlFor="contact-subject">Subject</label>
                  <select
                    id="contact-subject"
                    name="subject"
                    value={formData.subject}
                    onChange={handleChange}
                    className="input-field"
                    required
                  >
                    <option value="">Select a topic</option>
                    <option value="demo">Request a Demo</option>
                    <option value="pricing">Pricing Inquiry</option>
                    <option value="support">Technical Support</option>
                    <option value="partnership">Partnership</option>
                    <option value="other">Other</option>
                  </select>
                </div>
              </div>
              <div className="contact-form__group">
                <label htmlFor="contact-message">Message</label>
                <textarea
                  id="contact-message"
                  name="message"
                  value={formData.message}
                  onChange={handleChange}
                  className="input-field"
                  placeholder="Tell us about your needs..."
                  rows={5}
                  required
                />
              </div>
              <button type="submit" className="btn btn-primary btn-lg" id="contact-submit-btn">
                {submitted ? '✓ Message Sent!' : <>Send Message <Send size={18} /></>}
              </button>
            </motion.form>
          </div>
        </div>
      </section>
    </div>
  )
}

export default Contact
