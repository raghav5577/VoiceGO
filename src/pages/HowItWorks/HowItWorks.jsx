import { motion } from 'framer-motion'
import {
  Mic, Brain, Zap, PhoneCall, Settings, BarChart3,
  ArrowDown, CheckCircle, Bot, Globe, Database, Users
} from 'lucide-react'
import './HowItWorks.css'

const fadeUp = {
  hidden: { opacity: 0, y: 30 },
  visible: (i = 0) => ({
    opacity: 1, y: 0,
    transition: { delay: i * 0.08, duration: 0.5, ease: [0.22, 1, 0.36, 1] }
  })
}

const stagger = { visible: { transition: { staggerChildren: 0.06 } } }

const HowItWorks = () => {
  const steps = [
    {
      num: '01',
      icon: Globe,
      title: 'Integration & Setup',
      desc: 'Connect VoiceGO to your existing infrastructure in minutes. We support SIP trunks, WebRTC, Twilio, Amazon Connect, and any VoIP system. Our API-first approach means seamless integration.',
      details: [
        'One-click CRM integration (Salesforce, HubSpot, Zendesk)',
        'Knowledge base import from docs, PDFs, and wikis',
        'Custom voice profile and brand personality setup',
        'Webhook configuration for real-time events'
      ],
      color: '#6c5ce7'
    },
    {
      num: '02',
      icon: Database,
      title: 'Train Your AI Agent',
      desc: 'Feed your business knowledge into VoiceGO. Upload FAQs, product docs, policies, and procedures. The AI learns your domain, tone, and resolution patterns.',
      details: [
        'Natural language training — no code required',
        'Automatic extraction of Q&A from existing documents',
        'Custom workflow builder for multi-step processes',
        'Test conversations before going live'
      ],
      color: '#00cec9'
    },
    {
      num: '03',
      icon: PhoneCall,
      title: 'Customer Calls In',
      desc: 'When a customer reaches out, VoiceGO answers instantly. Real-time speech recognition converts voice to text with 99%+ accuracy, even with accents and background noise.',
      details: [
        'Sub-200ms voice recognition latency',
        'Automatic language detection and switching',
        'Caller identification and history lookup',
        'Sentiment analysis from first word'
      ],
      color: '#fd79a8'
    },
    {
      num: '04',
      icon: Brain,
      title: 'AI Understands & Decides',
      desc: 'The agentic AI processes the request using deep NLU, identifies intent, retrieves relevant knowledge, and autonomously decides the best course of action.',
      details: [
        'Multi-turn conversation context tracking',
        'Intent classification with confidence scoring',
        'Knowledge retrieval from your custom database',
        'Decision tree traversal for complex queries'
      ],
      color: '#fdcb6e'
    },
    {
      num: '05',
      icon: Zap,
      title: 'Autonomous Resolution',
      desc: 'VoiceGO executes the solution — processes refunds, updates records, schedules appointments, sends confirmations — all without human intervention.',
      details: [
        'Direct action execution via integrated APIs',
        'Multi-step workflow automation',
        'Real-time confirmation and verification',
        'Automatic follow-up scheduling if needed'
      ],
      color: '#74b9ff'
    },
    {
      num: '06',
      icon: Users,
      title: 'Smart Escalation (When Needed)',
      desc: 'For complex edge cases, VoiceGO smoothly hands off to a human agent with complete context, sentiment summary, and recommended resolution.',
      details: [
        'Contextual transfer with full conversation history',
        'Sentiment-aware routing to best-matched agent',
        'AI-suggested resolution for the human agent',
        'Post-escalation learning for continuous improvement'
      ],
      color: '#a29bfe'
    },
  ]

  const metrics = [
    { value: '3M+', label: 'Calls Handled Monthly' },
    { value: '98.5%', label: 'First-Call Resolution' },
    { value: '4.8/5', label: 'Customer Satisfaction' },
    { value: '72%', label: 'Cost Reduction' },
  ]

  return (
    <div className="hiw-page" id="how-it-works-page">
      {/* Hero */}
      <section className="hiw-hero section" id="hiw-hero">
        <div className="container">
          <motion.div
            className="section-header"
            initial="hidden"
            animate="visible"
            variants={stagger}
          >
            <motion.span className="badge" variants={fadeUp}>
              <Bot size={12} /> The Process
            </motion.span>
            <motion.h1 className="section-title" variants={fadeUp}>
              How <span className="gradient-text">VoiceGO</span> Works
            </motion.h1>
            <motion.p className="section-subtitle" variants={fadeUp}>
              From integration to resolution — see how our agentic AI
              transforms every customer call into a seamless experience.
            </motion.p>
          </motion.div>
        </div>
      </section>

      {/* Steps */}
      <section className="hiw-steps section" id="hiw-steps">
        <div className="container">
          <div className="hiw-steps__timeline">
            {steps.map(({ num, icon: Icon, title, desc, details, color }, i) => (
              <motion.div
                key={num}
                className="hiw-timeline-step"
                initial={{ opacity: 0, x: i % 2 === 0 ? -40 : 40 }}
                whileInView={{ opacity: 1, x: 0 }}
                viewport={{ once: true, margin: "-80px" }}
                transition={{ duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
              >
                <div className="hiw-timeline-step__connector">
                  <div className="hiw-timeline-step__dot" style={{ background: color }} />
                  {i < steps.length - 1 && <div className="hiw-timeline-step__line" />}
                </div>
                <div className="hiw-timeline-step__card glass-card">
                  <div className="hiw-timeline-step__header">
                    <span className="hiw-timeline-step__num" style={{ color }}>{num}</span>
                    <div className="hiw-timeline-step__icon" style={{ background: `${color}15`, borderColor: `${color}25`, color }}>
                      <Icon size={24} />
                    </div>
                  </div>
                  <h3 className="hiw-timeline-step__title">{title}</h3>
                  <p className="hiw-timeline-step__desc">{desc}</p>
                  <ul className="hiw-timeline-step__details">
                    {details.map((d) => (
                      <li key={d}>
                        <CheckCircle size={14} style={{ color }} />
                        <span>{d}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Metrics */}
      <section className="hiw-metrics section" id="hiw-metrics">
        <div className="container">
          <motion.div
            className="hiw-metrics__grid"
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
            variants={stagger}
          >
            {metrics.map(({ value, label }) => (
              <motion.div key={label} className="hiw-metric glass-card" variants={fadeUp}>
                <span className="hiw-metric__value gradient-text">{value}</span>
                <span className="hiw-metric__label">{label}</span>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>
    </div>
  )
}

export default HowItWorks
