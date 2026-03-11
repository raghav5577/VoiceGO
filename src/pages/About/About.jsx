import { motion } from 'framer-motion'
import { Link } from 'react-router-dom'
import {
  Target, Heart, Lightbulb, Users, Award, Globe,
  ArrowRight, Sparkles, Rocket, Shield
} from 'lucide-react'
import './About.css'

const fadeUp = {
  hidden: { opacity: 0, y: 30 },
  visible: (i = 0) => ({
    opacity: 1, y: 0,
    transition: { delay: i * 0.08, duration: 0.5, ease: [0.22, 1, 0.36, 1] }
  })
}

const stagger = { visible: { transition: { staggerChildren: 0.06 } } }

const About = () => {
  const values = [
    {
      icon: Target,
      title: 'Customer Obsession',
      desc: 'Every decision we make starts with: "How does this help our customers deliver better support?"'
    },
    {
      icon: Lightbulb,
      title: 'Relentless Innovation',
      desc: 'We push the boundaries of AI and voice technology to create experiences that feel magical.'
    },
    {
      icon: Heart,
      title: 'Human-Centric AI',
      desc: 'AI should augment humans, not replace them. We build technology that makes people better at what they do.'
    },
    {
      icon: Shield,
      title: 'Trust & Transparency',
      desc: 'We are obsessively transparent about how our AI works, what data we use, and how decisions are made.'
    },
  ]

  const team = [
    { name: 'Alex Nakamura', role: 'CEO & Co-Founder', initial: 'A', bg: '#6c5ce7' },
    { name: 'Maya Patel', role: 'CTO & Co-Founder', initial: 'M', bg: '#00cec9' },
    { name: 'James Okonkwo', role: 'VP of AI Research', initial: 'J', bg: '#fd79a8' },
    { name: 'Sofia Rodriguez', role: 'VP of Product', initial: 'S', bg: '#fdcb6e' },
    { name: 'Liam Chen', role: 'Head of Engineering', initial: 'L', bg: '#74b9ff' },
    { name: 'Emma Wilson', role: 'Head of Design', initial: 'E', bg: '#a29bfe' },
  ]

  const milestones = [
    { year: '2022', event: 'VoiceGO founded with a vision to democratize AI voice support.' },
    { year: '2023', event: 'Launched v1.0 — processed first 100K customer calls.' },
    { year: '2024', event: 'Series A funding. Expanded to 50+ languages. 500+ customers.' },
    { year: '2025', event: 'Agentic AI engine release. 3M+ calls/month. Global expansion.' },
    { year: '2026', event: 'Next-gen autonomous agent. Industry-leading resolution rates.' },
  ]

  return (
    <div className="about-page" id="about-page">
      {/* Hero */}
      <section className="about-hero section" id="about-hero">
        <div className="container">
          <motion.div
            className="section-header"
            initial="hidden"
            animate="visible"
            variants={stagger}
          >
            <motion.span className="badge" variants={fadeUp}>
              <Sparkles size={12} /> Our Story
            </motion.span>
            <motion.h1 className="section-title" variants={fadeUp}>
              Building the Future of
              <br />
              <span className="gradient-text">Customer Conversations</span>
            </motion.h1>
            <motion.p className="section-subtitle" variants={fadeUp}>
              We started VoiceGO with a simple belief: every customer deserves
              instant, intelligent, and empathetic support — and AI can deliver it.
            </motion.p>
          </motion.div>
        </div>
      </section>

      {/* Mission */}
      <section className="about-mission section" id="about-mission">
        <div className="container">
          <div className="about-mission__grid">
            <motion.div
              className="about-mission__content"
              initial={{ opacity: 0, x: -30 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true }}
            >
              <span className="badge"><Rocket size={12} /> Mission</span>
              <h2 className="about-mission__title">
                Empowering every business with
                <span className="gradient-text"> AI-native voice support</span>
              </h2>
              <p className="about-mission__desc">
                Customer support shouldn't be a cost center — it should be a competitive advantage.
                We're building AI agents that understand, empathize, and resolve, turning every
                customer interaction into a moment of delight.
              </p>
              <p className="about-mission__desc">
                Our agentic AI doesn't just answer questions — it autonomously navigates complex
                situations, learns from every conversation, and collaborates with human agents
                when the situation calls for a personal touch.
              </p>
            </motion.div>
            <motion.div
              className="about-mission__stats"
              initial={{ opacity: 0, x: 30 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true }}
            >
              {[
                { value: '500+', label: 'Customers Worldwide' },
                { value: '3M+', label: 'Calls Handled Monthly' },
                { value: '50+', label: 'Languages Supported' },
                { value: '150+', label: 'Team Members' },
              ].map(({ value, label }) => (
                <div className="about-stat glass-card" key={label}>
                  <span className="about-stat__value gradient-text">{value}</span>
                  <span className="about-stat__label">{label}</span>
                </div>
              ))}
            </motion.div>
          </div>
        </div>
      </section>

      {/* Values */}
      <section className="about-values section" id="about-values">
        <div className="container">
          <motion.div
            className="section-header"
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
            variants={stagger}
          >
            <motion.span className="badge" variants={fadeUp}>
              <Heart size={12} /> Values
            </motion.span>
            <motion.h2 className="section-title" variants={fadeUp}>
              What <span className="gradient-text">Drives Us</span>
            </motion.h2>
          </motion.div>

          <div className="about-values__grid">
            {values.map(({ icon: Icon, title, desc }, i) => (
              <motion.div
                key={title}
                className="value-card glass-card"
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.1 }}
              >
                <div className="value-card__icon">
                  <Icon size={24} />
                </div>
                <h3 className="value-card__title">{title}</h3>
                <p className="value-card__desc">{desc}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Team */}
      <section className="about-team section" id="about-team">
        <div className="container">
          <motion.div
            className="section-header"
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
            variants={stagger}
          >
            <motion.span className="badge" variants={fadeUp}>
              <Users size={12} /> Team
            </motion.span>
            <motion.h2 className="section-title" variants={fadeUp}>
              Meet the <span className="gradient-text">People</span> Behind VoiceGO
            </motion.h2>
          </motion.div>

          <div className="about-team__grid">
            {team.map(({ name, role, initial, bg }, i) => (
              <motion.div
                key={name}
                className="team-card glass-card"
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.08 }}
              >
                <div className="team-card__avatar" style={{ background: bg }}>
                  {initial}
                </div>
                <h4 className="team-card__name">{name}</h4>
                <p className="team-card__role">{role}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Timeline */}
      <section className="about-timeline section" id="about-timeline">
        <div className="container">
          <motion.div
            className="section-header"
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
            variants={stagger}
          >
            <motion.span className="badge" variants={fadeUp}>
              <Award size={12} /> Journey
            </motion.span>
            <motion.h2 className="section-title" variants={fadeUp}>
              Our <span className="gradient-text">Journey</span>
            </motion.h2>
          </motion.div>

          <div className="about-timeline__list">
            {milestones.map(({ year, event }, i) => (
              <motion.div
                key={year}
                className="milestone glass-card"
                initial={{ opacity: 0, x: -20 }}
                whileInView={{ opacity: 1, x: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.1 }}
              >
                <span className="milestone__year gradient-text">{year}</span>
                <p className="milestone__event">{event}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="about-cta section" id="about-cta">
        <div className="container">
          <motion.div
            className="about-cta__card glass-card"
            initial={{ opacity: 0, scale: 0.95 }}
            whileInView={{ opacity: 1, scale: 1 }}
            viewport={{ once: true }}
          >
            <h2>Join Us in Shaping the <span className="gradient-text">Future</span></h2>
            <p>We're always looking for passionate people who want to transform customer experience with AI.</p>
            <div className="about-cta__actions">
              <Link to="/contact" className="btn btn-primary btn-lg">
                Get In Touch <ArrowRight size={18} />
              </Link>
            </div>
          </motion.div>
        </div>
      </section>
    </div>
  )
}

export default About
