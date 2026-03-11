import { useState } from 'react'
import { motion } from 'framer-motion'
import { Link } from 'react-router-dom'
import {
  Check, X, Sparkles, ArrowRight, Zap, HelpCircle
} from 'lucide-react'
import './Pricing.css'

const fadeUp = {
  hidden: { opacity: 0, y: 30 },
  visible: (i = 0) => ({
    opacity: 1, y: 0,
    transition: { delay: i * 0.08, duration: 0.5, ease: [0.22, 1, 0.36, 1] }
  })
}

const stagger = { visible: { transition: { staggerChildren: 0.06 } } }

const Pricing = () => {
  const [annual, setAnnual] = useState(true)

  const plans = [
    {
      name: 'Starter',
      desc: 'Perfect for small businesses getting started with AI voice support.',
      monthlyPrice: 49,
      annualPrice: 39,
      features: [
        { text: 'Up to 500 calls/month', included: true },
        { text: '1 AI voice agent', included: true },
        { text: 'Basic NLU engine', included: true },
        { text: 'Email support', included: true },
        { text: 'Standard analytics', included: true },
        { text: 'Knowledge base (100 articles)', included: true },
        { text: 'Custom workflows', included: false },
        { text: 'CRM integration', included: false },
        { text: 'Priority support', included: false },
        { text: 'Custom voice profile', included: false },
      ],
      cta: 'Start Free Trial',
      popular: false,
    },
    {
      name: 'Professional',
      desc: 'For growing teams that need advanced AI capabilities and integrations.',
      monthlyPrice: 149,
      annualPrice: 119,
      features: [
        { text: 'Up to 5,000 calls/month', included: true },
        { text: '5 AI voice agents', included: true },
        { text: 'Advanced NLU + Agentic AI', included: true },
        { text: 'Priority email & chat support', included: true },
        { text: 'Advanced analytics & reports', included: true },
        { text: 'Knowledge base (unlimited)', included: true },
        { text: 'Custom workflows', included: true },
        { text: 'CRM integration', included: true },
        { text: 'Priority support', included: true },
        { text: 'Custom voice profile', included: false },
      ],
      cta: 'Start Free Trial',
      popular: true,
    },
    {
      name: 'Enterprise',
      desc: 'Full-scale AI voice platform for large organizations with custom needs.',
      monthlyPrice: null,
      annualPrice: null,
      features: [
        { text: 'Unlimited calls', included: true },
        { text: 'Unlimited AI agents', included: true },
        { text: 'Full Agentic AI suite', included: true },
        { text: 'Dedicated account manager', included: true },
        { text: 'Custom analytics & BI', included: true },
        { text: 'Enterprise knowledge base', included: true },
        { text: 'Advanced workflow builder', included: true },
        { text: 'Full API access', included: true },
        { text: '24/7 premium support + SLA', included: true },
        { text: 'Custom voice profiles', included: true },
      ],
      cta: 'Contact Sales',
      popular: false,
    },
  ]

  const faqs = [
    {
      q: 'Is there a free trial?',
      a: 'Yes! All paid plans include a 14-day free trial with full access to features. No credit card required to start.'
    },
    {
      q: 'Can I change plans later?',
      a: 'Absolutely. You can upgrade or downgrade your plan at any time. Changes take effect at the next billing cycle.'
    },
    {
      q: 'What happens if I exceed my call limit?',
      a: 'We\'ll notify you when you reach 80% of your limit. Additional calls are billed at a per-minute rate. Or, you can upgrade your plan.'
    },
    {
      q: 'Do you offer custom pricing?',
      a: 'Yes, our Enterprise plan is fully customizable. Contact our sales team to discuss your specific requirements and volume.'
    },
    {
      q: 'What integrations do you support?',
      a: 'We integrate with Salesforce, HubSpot, Zendesk, Freshdesk, Twilio, Amazon Connect, and 50+ other platforms via our REST API.'
    },
    {
      q: 'Is my data secure?',
      a: 'Absolutely. We\'re SOC 2 Type II compliant, GDPR ready, and offer HIPAA compliance on Enterprise plans. All data is encrypted at rest and in transit.'
    },
  ]

  return (
    <div className="pricing-page" id="pricing-page">
      {/* Hero */}
      <section className="pricing-hero section" id="pricing-hero">
        <div className="container">
          <motion.div
            className="section-header"
            initial="hidden"
            animate="visible"
            variants={stagger}
          >
            <motion.span className="badge" variants={fadeUp}>
              <Sparkles size={12} /> Simple Pricing
            </motion.span>
            <motion.h1 className="section-title" variants={fadeUp}>
              Plans That <span className="gradient-text">Scale With You</span>
            </motion.h1>
            <motion.p className="section-subtitle" variants={fadeUp}>
              Start free, upgrade when ready. No hidden fees, no surprises.
            </motion.p>

            {/* Toggle */}
            <motion.div className="pricing-toggle" variants={fadeUp}>
              <span className={!annual ? 'pricing-toggle__active' : ''}>Monthly</span>
              <button
                className={`pricing-toggle__switch ${annual ? 'pricing-toggle__switch--on' : ''}`}
                onClick={() => setAnnual(!annual)}
                id="pricing-toggle-btn"
                aria-label="Toggle annual pricing"
              >
                <div className="pricing-toggle__knob" />
              </button>
              <span className={annual ? 'pricing-toggle__active' : ''}>
                Annual <span className="pricing-toggle__save">Save 20%</span>
              </span>
            </motion.div>
          </motion.div>
        </div>
      </section>

      {/* Plans */}
      <section className="pricing-plans" id="pricing-plans">
        <div className="container">
          <div className="pricing-plans__grid">
            {plans.map((plan, i) => (
              <motion.div
                key={plan.name}
                className={`pricing-card glass-card ${plan.popular ? 'pricing-card--popular' : ''}`}
                initial={{ opacity: 0, y: 30 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.12, duration: 0.5 }}
              >
                {plan.popular && (
                  <div className="pricing-card__badge">
                    <Zap size={12} /> Most Popular
                  </div>
                )}
                <div className="pricing-card__header">
                  <h3 className="pricing-card__name">{plan.name}</h3>
                  <p className="pricing-card__desc">{plan.desc}</p>
                </div>
                <div className="pricing-card__price">
                  {plan.monthlyPrice ? (
                    <>
                      <span className="pricing-card__currency">$</span>
                      <span className="pricing-card__amount">
                        {annual ? plan.annualPrice : plan.monthlyPrice}
                      </span>
                      <span className="pricing-card__period">/month</span>
                    </>
                  ) : (
                    <span className="pricing-card__custom">Custom</span>
                  )}
                </div>
                <Link
                  to={plan.name === 'Enterprise' ? '/contact' : '/register'}
                  className={`btn ${plan.popular ? 'btn-primary' : 'btn-secondary'}`}
                  id={`pricing-cta-${plan.name.toLowerCase()}`}
                >
                  {plan.cta} <ArrowRight size={16} />
                </Link>
                <ul className="pricing-card__features">
                  {plan.features.map(({ text, included }) => (
                    <li key={text} className={included ? '' : 'pricing-card__feature--disabled'}>
                      {included ? (
                        <Check size={16} className="pricing-card__check" />
                      ) : (
                        <X size={16} className="pricing-card__x" />
                      )}
                      <span>{text}</span>
                    </li>
                  ))}
                </ul>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* FAQ */}
      <section className="pricing-faq section" id="pricing-faq">
        <div className="container">
          <motion.div
            className="section-header"
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
            variants={stagger}
          >
            <motion.span className="badge" variants={fadeUp}>
              <HelpCircle size={12} /> FAQ
            </motion.span>
            <motion.h2 className="section-title" variants={fadeUp}>
              Frequently Asked <span className="gradient-text">Questions</span>
            </motion.h2>
          </motion.div>

          <div className="pricing-faq__grid">
            {faqs.map(({ q, a }, i) => (
              <motion.div
                key={q}
                className="faq-card glass-card"
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.08 }}
              >
                <h4 className="faq-card__question">{q}</h4>
                <p className="faq-card__answer">{a}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>
    </div>
  )
}

export default Pricing
