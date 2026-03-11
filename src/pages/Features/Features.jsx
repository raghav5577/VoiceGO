import { motion } from 'framer-motion'
import {
  Brain, Zap, Shield, Users, BarChart3, MessageCircle,
  Mic, Volume2, Languages, Database, Lock, RefreshCw,
  Workflow, Settings, LineChart, Globe, Layers, Cpu
} from 'lucide-react'
import './Features.css'

const fadeUp = {
  hidden: { opacity: 0, y: 30 },
  visible: (i = 0) => ({
    opacity: 1, y: 0,
    transition: { delay: i * 0.08, duration: 0.5, ease: [0.22, 1, 0.36, 1] }
  })
}

const stagger = { visible: { transition: { staggerChildren: 0.06 } } }

const Features = () => {
  const coreFeatures = [
    {
      icon: Brain,
      title: 'Natural Language Understanding',
      desc: 'Advanced NLU engine powered by transformer models that understand context, sentiment, slang, and multi-turn conversations with human-level accuracy.',
      tag: 'AI Core',
      color: '#6c5ce7'
    },
    {
      icon: Mic,
      title: 'Real-Time Speech Recognition',
      desc: 'State-of-the-art ASR with <200ms latency, supporting accents, dialects, and noisy environments. Automatic punctuation and speaker diarization.',
      tag: 'Voice',
      color: '#00cec9'
    },
    {
      icon: Volume2,
      title: 'Natural Voice Synthesis',
      desc: 'Ultra-realistic TTS with emotional expressiveness, adjustable pace, and brand-customizable voice profiles. Sounds human, not robotic.',
      tag: 'Voice',
      color: '#fd79a8'
    },
    {
      icon: Workflow,
      title: 'Autonomous Task Execution',
      desc: 'Self-directed agent that can navigate multi-step workflows: process refunds, schedule appointments, update accounts, and more — without human intervention.',
      tag: 'Agentic',
      color: '#fdcb6e'
    },
    {
      icon: Shield,
      title: 'Smart Escalation Engine',
      desc: 'Detects when human expertise is needed and seamlessly transfers with full context, sentiment summary, and recommended resolution path.',
      tag: 'Hybrid',
      color: '#74b9ff'
    },
    {
      icon: Languages,
      title: 'Multilingual Support',
      desc: 'Native support for 50+ languages with real-time translation and code-switching. Auto-detects customer language and adapts instantly.',
      tag: 'Global',
      color: '#a29bfe'
    },
  ]

  const technicalFeatures = [
    { icon: Database, title: 'Knowledge Base Integration', desc: 'Connects to your docs, FAQs, wikis, and databases for accurate, context-aware responses.' },
    { icon: Lock, title: 'Enterprise Security', desc: 'SOC 2 Type II, GDPR, HIPAA compliant. End-to-end encryption and data residency controls.' },
    { icon: RefreshCw, title: 'Continuous Learning', desc: 'Self-improving AI that learns from every interaction, feedback loop, and resolution pattern.' },
    { icon: Settings, title: 'Custom Workflows', desc: 'Visual workflow builder to design conversation flows, decision trees, and automation rules.' },
    { icon: LineChart, title: 'Advanced Analytics', desc: 'Real-time dashboards with sentiment tracking, resolution metrics, and customer journey mapping.' },
    { icon: Globe, title: 'Omnichannel Deployment', desc: 'Deploy on phone, web widget, mobile app, IVR systems, and smart speakers from a single platform.' },
    { icon: Layers, title: 'API-First Architecture', desc: 'RESTful and WebSocket APIs for deep integration with CRM, ticketing, and business systems.' },
    { icon: Cpu, title: 'Edge Processing', desc: 'On-device processing capabilities for ultra-low latency and compliance-restricted environments.' },
  ]

  return (
    <div className="features-page" id="features-page">
      {/* Hero */}
      <section className="features-hero section" id="features-hero">
        <div className="container">
          <motion.div
            className="section-header"
            initial="hidden"
            animate="visible"
            variants={stagger}
          >
            <motion.span className="badge" variants={fadeUp}>
              <Zap size={12} /> Platform Capabilities
            </motion.span>
            <motion.h1 className="section-title" variants={fadeUp}>
              Everything You Need for
              <br />
              <span className="gradient-text">Intelligent Voice Support</span>
            </motion.h1>
            <motion.p className="section-subtitle" variants={fadeUp}>
              A comprehensive suite of AI-powered tools designed to automate,
              optimize, and elevate every customer interaction.
            </motion.p>
          </motion.div>
        </div>
      </section>

      {/* Core Features */}
      <section className="core-features section" id="core-features">
        <div className="container">
          <motion.div
            className="core-features__grid"
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true, margin: "-50px" }}
            variants={stagger}
          >
            {coreFeatures.map(({ icon: Icon, title, desc, tag, color }) => (
              <motion.div
                key={title}
                className="core-feature-card glass-card"
                variants={fadeUp}
              >
                <div className="core-feature-card__header">
                  <div className="core-feature-card__icon" style={{ '--cf-color': color }}>
                    <Icon size={26} />
                  </div>
                  <span className="core-feature-card__tag" style={{ color }}>{tag}</span>
                </div>
                <h3 className="core-feature-card__title">{title}</h3>
                <p className="core-feature-card__desc">{desc}</p>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* Technical Features */}
      <section className="tech-features section" id="tech-features">
        <div className="container">
          <motion.div
            className="section-header"
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
            variants={stagger}
          >
            <motion.span className="badge" variants={fadeUp}>
              <Settings size={12} /> Under The Hood
            </motion.span>
            <motion.h2 className="section-title" variants={fadeUp}>
              Built for <span className="gradient-text">Enterprise Scale</span>
            </motion.h2>
          </motion.div>

          <motion.div
            className="tech-features__grid"
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true, margin: "-50px" }}
            variants={stagger}
          >
            {technicalFeatures.map(({ icon: Icon, title, desc }) => (
              <motion.div key={title} className="tech-feature glass-card" variants={fadeUp}>
                <div className="tech-feature__icon">
                  <Icon size={20} />
                </div>
                <div>
                  <h4 className="tech-feature__title">{title}</h4>
                  <p className="tech-feature__desc">{desc}</p>
                </div>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* Comparison */}
      <section className="comparison section" id="comparison-section">
        <div className="container">
          <motion.div
            className="section-header"
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
            variants={stagger}
          >
            <motion.h2 className="section-title" variants={fadeUp}>
              VoiceGO vs <span className="gradient-text">Traditional Support</span>
            </motion.h2>
          </motion.div>

          <motion.div
            className="comparison__table glass-card"
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
          >
            <div className="comparison__header">
              <div className="comparison__col">Feature</div>
              <div className="comparison__col comparison__col--highlight">VoiceGO</div>
              <div className="comparison__col">Traditional</div>
            </div>
            {[
              ['Response Time', '<3 seconds', '5-15 minutes'],
              ['Availability', '24/7/365', 'Business hours'],
              ['Scalability', 'Unlimited concurrent', 'Limited by agents'],
              ['Personalization', 'AI-driven, real-time', 'Manual, inconsistent'],
              ['Languages', '50+ native', '2-5 with staff'],
              ['Cost per Interaction', '$0.05 - $0.15', '$6 - $25'],
              ['Escalation', 'Smart, contextual', 'Cold transfer'],
              ['Learning', 'Continuous, automatic', 'Training programs'],
            ].map(([feature, voicego, traditional], i) => (
              <div className="comparison__row" key={feature}>
                <div className="comparison__col">{feature}</div>
                <div className="comparison__col comparison__col--highlight">{voicego}</div>
                <div className="comparison__col comparison__col--dim">{traditional}</div>
              </div>
            ))}
          </motion.div>
        </div>
      </section>
    </div>
  )
}

export default Features
