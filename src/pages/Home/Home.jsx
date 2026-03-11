import { motion } from 'framer-motion'
import { Link } from 'react-router-dom'
import {
  Mic, ArrowRight, Zap, Shield, Brain, Users, BarChart3,
  PhoneCall, MessageCircle, Clock, Globe, Sparkles, ChevronRight,
  Star, TrendingUp, Headphones, Bot
} from 'lucide-react'
import './Home.css'

const fadeUp = {
  hidden: { opacity: 0, y: 40 },
  visible: (i = 0) => ({
    opacity: 1, y: 0,
    transition: { delay: i * 0.1, duration: 0.6, ease: [0.22, 1, 0.36, 1] }
  })
}

const stagger = {
  visible: { transition: { staggerChildren: 0.08 } }
}

const Home = () => {
  const stats = [
    { value: '98%', label: 'Resolution Rate', icon: TrendingUp },
    { value: '<3s', label: 'Response Time', icon: Clock },
    { value: '50+', label: 'Languages', icon: Globe },
    { value: '24/7', label: 'Availability', icon: Headphones },
  ]

  const features = [
    {
      icon: Brain,
      title: 'Autonomous Understanding',
      desc: 'Our agentic AI deeply comprehends customer intent, context, and sentiment — going beyond keywords to truly understand what people need.',
      color: '#6c5ce7'
    },
    {
      icon: Zap,
      title: 'Instant Resolution',
      desc: 'Resolve queries in seconds, not minutes. VoiceGO autonomously handles complex workflows and multi-step problem solving.',
      color: '#00cec9'
    },
    {
      icon: Shield,
      title: 'Seamless Escalation',
      desc: 'When human touch is needed, VoiceGO smoothly transitions to a live agent with full conversation context preserved.',
      color: '#fd79a8'
    },
    {
      icon: BarChart3,
      title: 'Real-Time Analytics',
      desc: 'Monitor customer satisfaction, resolution rates, and conversation quality through a rich real-time analytics dashboard.',
      color: '#fdcb6e'
    },
    {
      icon: MessageCircle,
      title: 'Multi-Channel Voice',
      desc: 'Deploy across phone, web, mobile apps, and smart speakers — consistent voice experience everywhere your customers are.',
      color: '#74b9ff'
    },
    {
      icon: Users,
      title: 'Personalized Interactions',
      desc: 'Remembers customer history, preferences, and past interactions to deliver truly personalized support every time.',
      color: '#a29bfe'
    },
  ]

  const testimonials = [
    {
      quote: "VoiceGO transformed our customer support. Response times dropped by 80% and satisfaction scores soared.",
      author: "Sarah Chen",
      role: "VP of Customer Success, TechFlow",
      rating: 5,
    },
    {
      quote: "The AI's ability to understand nuanced customer requests is remarkable. It feels like talking to a knowledgeable human.",
      author: "Marcus Rivera",
      role: "COO, GlobalRetail",
      rating: 5,
    },
    {
      quote: "We scaled from 1K to 50K daily calls without adding a single agent. VoiceGO is a game-changer.",
      author: "Priya Sharma",
      role: "Head of Operations, FinServe",
      rating: 5,
    },
  ]

  const trustedBy = ['TechFlow', 'GlobalRetail', 'FinServe', 'CloudNine', 'DataSync', 'AppNest']

  return (
    <div className="home" id="home-page">
      {/* ═══ HERO ═══ */}
      <section className="hero section" id="hero-section">
        <div className="container">
          <motion.div
            className="hero__content"
            initial="hidden"
            animate="visible"
            variants={stagger}
          >
            <motion.div variants={fadeUp} custom={0}>
              <span className="badge">
                <Sparkles size={12} /> Agentic AI Platform
              </span>
            </motion.div>

            <motion.h1 className="hero__title" variants={fadeUp} custom={1}>
              Your Customers Deserve
              <br />
              <span className="gradient-text">Intelligent Voice</span>
              <br />
              Assistance
            </motion.h1>

            <motion.p className="hero__subtitle" variants={fadeUp} custom={2}>
              VoiceGO is a smart, self-directed AI voice assistant that autonomously
              understands customer needs, resolves issues, and delivers fast,
              personalized support — reducing response time by 80%.
            </motion.p>

            <motion.div className="hero__actions" variants={fadeUp} custom={3}>
              <Link to="/register" className="btn btn-primary btn-lg" id="hero-cta-start">
                Start Free Trial <ArrowRight size={18} />
              </Link>
              <Link to="/how-it-works" className="btn btn-secondary btn-lg" id="hero-cta-demo">
                See How It Works
              </Link>
            </motion.div>

            <motion.div className="hero__stats" variants={fadeUp} custom={4}>
              {stats.map(({ value, label, icon: Icon }) => (
                <div className="hero__stat" key={label}>
                  <Icon size={18} className="hero__stat-icon" />
                  <span className="hero__stat-value">{value}</span>
                  <span className="hero__stat-label">{label}</span>
                </div>
              ))}
            </motion.div>
          </motion.div>

          {/* Hero Visual */}
          <motion.div
            className="hero__visual"
            initial={{ opacity: 0, scale: 0.85, y: 60 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            transition={{ duration: 1, delay: 0.4, ease: [0.22, 1, 0.36, 1] }}
          >
            <div className="hero__visual-card glass-card">
              <div className="hero__voice-viz">
                <div className="hero__voice-ring hero__voice-ring--1" />
                <div className="hero__voice-ring hero__voice-ring--2" />
                <div className="hero__voice-ring hero__voice-ring--3" />
                <div className="hero__voice-core">
                  <Mic size={32} />
                </div>
              </div>
              <div className="hero__visual-lines">
                <div className="hero__visual-line" />
                <div className="hero__visual-line" />
                <div className="hero__visual-line" />
                <div className="hero__visual-line" />
                <div className="hero__visual-line" />
                <div className="hero__visual-line" />
                <div className="hero__visual-line" />
              </div>
              <div className="hero__visual-label">
                <Bot size={14} />
                <span>Live Voice Session</span>
                <span className="hero__visual-pulse" />
              </div>
            </div>

            {/* Floating Cards */}
            <motion.div
              className="hero__float-card hero__float-card--1 glass-card"
              animate={{ y: [0, -12, 0] }}
              transition={{ duration: 4, repeat: Infinity, ease: 'easeInOut' }}
            >
              <PhoneCall size={16} />
              <span>Call Connected</span>
            </motion.div>
            <motion.div
              className="hero__float-card hero__float-card--2 glass-card"
              animate={{ y: [0, 12, 0] }}
              transition={{ duration: 5, repeat: Infinity, ease: 'easeInOut', delay: 1 }}
            >
              <Sparkles size={16} />
              <span>Issue Resolved ✓</span>
            </motion.div>
          </motion.div>
        </div>
      </section>

      {/* ═══ TRUSTED BY ═══ */}
      <section className="trusted section" id="trusted-section">
        <div className="container">
          <motion.p
            className="trusted__label"
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true }}
          >
            Trusted by innovative companies worldwide
          </motion.p>
          <div className="trusted__logos">
            {trustedBy.map((name, i) => (
              <motion.div
                key={name}
                className="trusted__logo"
                initial={{ opacity: 0, y: 10 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.08 }}
              >
                {name}
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* ═══ FEATURES ═══ */}
      <section className="home-features section" id="home-features-section">
        <div className="container">
          <motion.div
            className="section-header"
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true, margin: "-100px" }}
            variants={stagger}
          >
            <motion.span className="badge" variants={fadeUp}>
              <Zap size={12} /> Core Capabilities
            </motion.span>
            <motion.h2 className="section-title" variants={fadeUp}>
              Powered by <span className="gradient-text">Agentic AI</span>
            </motion.h2>
            <motion.p className="section-subtitle" variants={fadeUp}>
              Not just another chatbot — VoiceGO is an autonomous agent that thinks,
              decides, and acts to resolve customer issues end-to-end.
            </motion.p>
          </motion.div>

          <motion.div
            className="features-grid"
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true, margin: "-50px" }}
            variants={stagger}
          >
            {features.map(({ icon: Icon, title, desc, color }) => (
              <motion.div
                key={title}
                className="feature-card glass-card"
                variants={fadeUp}
              >
                <div className="feature-card__icon" style={{ '--fc-color': color }}>
                  <Icon size={24} />
                </div>
                <h3 className="feature-card__title">{title}</h3>
                <p className="feature-card__desc">{desc}</p>
                <Link to="/features" className="feature-card__link">
                  Learn more <ChevronRight size={14} />
                </Link>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* ═══ HOW IT WORKS PREVIEW ═══ */}
      <section className="hiw-preview section" id="hiw-preview-section">
        <div className="container">
          <motion.div
            className="section-header"
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
            variants={stagger}
          >
            <motion.span className="badge" variants={fadeUp}>
              <Bot size={12} /> Simple Setup
            </motion.span>
            <motion.h2 className="section-title" variants={fadeUp}>
              Up & Running in <span className="gradient-text">Minutes</span>
            </motion.h2>
          </motion.div>

          <div className="hiw-preview__steps">
            {[
              { step: '01', title: 'Connect', desc: 'Integrate VoiceGO with your existing phone system, CRM, or platform via API.', icon: Globe },
              { step: '02', title: 'Train', desc: 'Feed your knowledge base, FAQs, and workflows. The AI learns your business instantly.', icon: Brain },
              { step: '03', title: 'Deploy', desc: 'Go live with autonomous voice assistance. Monitor and optimize in real-time.', icon: Zap },
            ].map(({ step, title, desc, icon: Icon }, i) => (
              <motion.div
                key={step}
                className="hiw-step glass-card"
                initial={{ opacity: 0, y: 30 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.15 }}
              >
                <span className="hiw-step__number">{step}</span>
                <div className="hiw-step__icon">
                  <Icon size={28} />
                </div>
                <h3 className="hiw-step__title">{title}</h3>
                <p className="hiw-step__desc">{desc}</p>
              </motion.div>
            ))}
          </div>

          <motion.div
            className="hiw-preview__cta"
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true }}
          >
            <Link to="/how-it-works" className="btn btn-secondary">
              See Full Process <ArrowRight size={16} />
            </Link>
          </motion.div>
        </div>
      </section>

      {/* ═══ TESTIMONIALS ═══ */}
      <section className="testimonials section" id="testimonials-section">
        <div className="container">
          <motion.div
            className="section-header"
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
            variants={stagger}
          >
            <motion.span className="badge" variants={fadeUp}>
              <Star size={12} /> Customer Stories
            </motion.span>
            <motion.h2 className="section-title" variants={fadeUp}>
              Loved by <span className="gradient-text">Teams Worldwide</span>
            </motion.h2>
          </motion.div>

          <div className="testimonials__grid">
            {testimonials.map(({ quote, author, role, rating }, i) => (
              <motion.div
                key={author}
                className="testimonial-card glass-card"
                initial={{ opacity: 0, y: 30 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.12 }}
              >
                <div className="testimonial-card__stars">
                  {Array.from({ length: rating }).map((_, j) => (
                    <Star key={j} size={16} fill="#fdcb6e" color="#fdcb6e" />
                  ))}
                </div>
                <p className="testimonial-card__quote">"{quote}"</p>
                <div className="testimonial-card__author">
                  <div className="testimonial-card__avatar">
                    {author.charAt(0)}
                  </div>
                  <div>
                    <p className="testimonial-card__name">{author}</p>
                    <p className="testimonial-card__role">{role}</p>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* ═══ CTA ═══ */}
      <section className="home-cta section" id="home-cta-section">
        <div className="container">
          <motion.div
            className="home-cta__card"
            initial={{ opacity: 0, scale: 0.95 }}
            whileInView={{ opacity: 1, scale: 1 }}
            viewport={{ once: true }}
          >
            <div className="home-cta__glow" />
            <h2 className="home-cta__title">
              Ready to Transform Your
              <br />
              <span className="gradient-text">Customer Experience?</span>
            </h2>
            <p className="home-cta__desc">
              Join hundreds of companies already using VoiceGO to deliver
              exceptional voice-first customer support.
            </p>
            <div className="home-cta__actions">
              <Link to="/register" className="btn btn-primary btn-lg" id="bottom-cta-start">
                Get Started Free <ArrowRight size={18} />
              </Link>
              <Link to="/contact" className="btn btn-secondary btn-lg" id="bottom-cta-contact">
                Talk to Sales
              </Link>
            </div>
          </motion.div>
        </div>
      </section>
    </div>
  )
}

export default Home
