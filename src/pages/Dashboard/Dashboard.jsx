import { useState } from 'react'
import { motion } from 'framer-motion'
import {
  Mic, PhoneCall, PhoneOff, Clock, TrendingUp, Users,
  BarChart3, Activity, MessageCircle, Bot, Headphones,
  ArrowUpRight, ArrowDownRight, Volume2, Star, AlertTriangle,
  CheckCircle, XCircle, Settings, Bell, Search, Filter,
  ChevronDown, MoreHorizontal, Play, Pause, Zap
} from 'lucide-react'
import './Dashboard.css'

const fadeUp = {
  hidden: { opacity: 0, y: 20 },
  visible: (i = 0) => ({
    opacity: 1, y: 0,
    transition: { delay: i * 0.06, duration: 0.4, ease: [0.22, 1, 0.36, 1] }
  })
}

const stagger = { visible: { transition: { staggerChildren: 0.05 } } }

const Dashboard = () => {
  const [activeTab, setActiveTab] = useState('overview')
  const [agentStatus, setAgentStatus] = useState('active')

  const kpis = [
    {
      label: 'Total Calls Today',
      value: '2,847',
      change: '+12.5%',
      trend: 'up',
      icon: PhoneCall,
      color: '#6c5ce7'
    },
    {
      label: 'Resolution Rate',
      value: '97.3%',
      change: '+2.1%',
      trend: 'up',
      icon: CheckCircle,
      color: '#00b894'
    },
    {
      label: 'Avg. Handle Time',
      value: '2m 14s',
      change: '-18.3%',
      trend: 'down',
      icon: Clock,
      color: '#00cec9'
    },
    {
      label: 'Customer Satisfaction',
      value: '4.8/5',
      change: '+0.3',
      trend: 'up',
      icon: Star,
      color: '#fdcb6e'
    },
    {
      label: 'Active Agents',
      value: '12/15',
      change: '80%',
      trend: 'neutral',
      icon: Bot,
      color: '#a29bfe'
    },
    {
      label: 'Escalation Rate',
      value: '3.2%',
      change: '-1.4%',
      trend: 'down',
      icon: Users,
      color: '#fd79a8'
    },
  ]

  const liveCalls = [
    {
      id: 'C-4821',
      caller: 'Sarah Johnson',
      topic: 'Billing inquiry — subscription upgrade',
      agent: 'AI Agent #3',
      duration: '1:42',
      sentiment: 'positive',
      status: 'active',
    },
    {
      id: 'C-4822',
      caller: 'Mike Peters',
      topic: 'Technical support — login issue',
      agent: 'AI Agent #7',
      duration: '3:18',
      sentiment: 'neutral',
      status: 'active',
    },
    {
      id: 'C-4823',
      caller: 'Elena Vasquez',
      topic: 'Product return — damaged item',
      agent: 'AI Agent #1',
      duration: '0:54',
      sentiment: 'negative',
      status: 'escalating',
    },
    {
      id: 'C-4824',
      caller: 'Tom Bradley',
      topic: 'Account verification request',
      agent: 'AI Agent #5',
      duration: '2:07',
      sentiment: 'positive',
      status: 'active',
    },
    {
      id: 'C-4825',
      caller: 'Aisha Khan',
      topic: 'Shipping status inquiry',
      agent: 'AI Agent #2',
      duration: '0:33',
      sentiment: 'positive',
      status: 'active',
    },
  ]

  const recentResolutions = [
    { id: 'R-9901', caller: 'David Lee', topic: 'Password reset', time: '2 min ago', resolved: true },
    { id: 'R-9900', caller: 'Lisa Chen', topic: 'Refund processed', time: '5 min ago', resolved: true },
    { id: 'R-9899', caller: 'James Wright', topic: 'Escalated to billing team', time: '8 min ago', resolved: false },
    { id: 'R-9898', caller: 'Anna Smith', topic: 'Subscription cancelled', time: '12 min ago', resolved: true },
    { id: 'R-9897', caller: 'Carlos Diaz', topic: 'Address updated successfully', time: '15 min ago', resolved: true },
  ]

  const hourlyData = [
    { hour: '6AM', calls: 45 }, { hour: '7AM', calls: 89 },
    { hour: '8AM', calls: 156 }, { hour: '9AM', calls: 234 },
    { hour: '10AM', calls: 312 }, { hour: '11AM', calls: 287 },
    { hour: '12PM', calls: 198 }, { hour: '1PM', calls: 265 },
    { hour: '2PM', calls: 321 }, { hour: '3PM', calls: 298 },
    { hour: '4PM', calls: 256 }, { hour: '5PM', calls: 189 },
  ]

  const maxCalls = Math.max(...hourlyData.map(d => d.calls))

  const sentimentBreakdown = [
    { label: 'Positive', value: 68, color: '#00b894' },
    { label: 'Neutral', value: 24, color: '#74b9ff' },
    { label: 'Negative', value: 8, color: '#e17055' },
  ]

  const topIntents = [
    { intent: 'Billing Questions', count: 487, pct: 32 },
    { intent: 'Technical Support', count: 356, pct: 24 },
    { intent: 'Order Status', count: 298, pct: 20 },
    { intent: 'Account Management', count: 201, pct: 14 },
    { intent: 'Product Information', count: 152, pct: 10 },
  ]

  return (
    <div className="dashboard" id="dashboard-page">
      {/* Dashboard Header */}
      <div className="dashboard__header">
        <div className="container">
          <div className="dashboard__header-inner">
            <div className="dashboard__header-left">
              <h1 className="dashboard__title">
                <Activity size={28} className="dashboard__title-icon" />
                Command Center
              </h1>
              <p className="dashboard__subtitle">Real-time monitoring & analytics</p>
            </div>
            <div className="dashboard__header-right">
              <div className="dashboard__search">
                <Search size={16} />
                <input type="text" placeholder="Search calls, agents..." className="input-field" id="dashboard-search" />
              </div>
              <button className="dashboard__icon-btn" id="dashboard-notifications">
                <Bell size={18} />
                <span className="dashboard__notif-dot" />
              </button>
              <button className="dashboard__icon-btn" id="dashboard-settings">
                <Settings size={18} />
              </button>
              <div className={`dashboard__status-indicator ${agentStatus === 'active' ? 'dashboard__status-indicator--active' : ''}`}>
                <span className="dashboard__status-dot" />
                <span>System {agentStatus === 'active' ? 'Active' : 'Paused'}</span>
              </div>
            </div>
          </div>

          {/* Tabs */}
          <div className="dashboard__tabs">
            {['overview', 'live calls', 'analytics', 'agents'].map((tab) => (
              <button
                key={tab}
                className={`dashboard__tab ${activeTab === tab ? 'dashboard__tab--active' : ''}`}
                onClick={() => setActiveTab(tab)}
                id={`dashboard-tab-${tab.replace(' ', '-')}`}
              >
                {tab}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="dashboard__main">
        <div className="container">
          {/* KPI Cards */}
          <motion.div
            className="dashboard__kpis"
            initial="hidden"
            animate="visible"
            variants={stagger}
          >
            {kpis.map(({ label, value, change, trend, icon: Icon, color }) => (
              <motion.div key={label} className="kpi-card glass-card" variants={fadeUp}>
                <div className="kpi-card__header">
                  <div className="kpi-card__icon" style={{ background: `${color}15`, color }}>
                    <Icon size={18} />
                  </div>
                  <span className={`kpi-card__change kpi-card__change--${trend}`}>
                    {trend === 'up' && <ArrowUpRight size={14} />}
                    {trend === 'down' && <ArrowDownRight size={14} />}
                    {change}
                  </span>
                </div>
                <span className="kpi-card__value">{value}</span>
                <span className="kpi-card__label">{label}</span>
              </motion.div>
            ))}
          </motion.div>

          {/* Main Grid */}
          <div className="dashboard__grid">
            {/* Live Calls Panel */}
            <motion.div
              className="dashboard__panel glass-card"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
            >
              <div className="dashboard__panel-header">
                <div className="dashboard__panel-title">
                  <Headphones size={18} />
                  <h3>Live Calls</h3>
                  <span className="dashboard__panel-count">{liveCalls.length}</span>
                </div>
                <button className="dashboard__icon-btn-sm" id="live-calls-filter">
                  <Filter size={14} />
                </button>
              </div>
              <div className="dashboard__live-calls">
                {liveCalls.map((call) => (
                  <div key={call.id} className={`live-call live-call--${call.status}`}>
                    <div className="live-call__left">
                      <div className={`live-call__status-dot live-call__status-dot--${call.sentiment}`} />
                      <div className="live-call__info">
                        <div className="live-call__caller">
                          <span className="live-call__name">{call.caller}</span>
                          <span className="live-call__id">{call.id}</span>
                        </div>
                        <span className="live-call__topic">{call.topic}</span>
                      </div>
                    </div>
                    <div className="live-call__right">
                      <span className="live-call__agent">{call.agent}</span>
                      <span className="live-call__duration">
                        <Clock size={12} /> {call.duration}
                      </span>
                      {call.status === 'escalating' && (
                        <span className="live-call__escalating">
                          <AlertTriangle size={12} /> Escalating
                        </span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </motion.div>

            {/* Right Column */}
            <div className="dashboard__right-col">
              {/* Hourly Chart */}
              <motion.div
                className="dashboard__panel glass-card"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.3 }}
              >
                <div className="dashboard__panel-header">
                  <div className="dashboard__panel-title">
                    <BarChart3 size={18} />
                    <h3>Call Volume Today</h3>
                  </div>
                </div>
                <div className="dashboard__chart">
                  <div className="dashboard__bar-chart">
                    {hourlyData.map(({ hour, calls }) => (
                      <div key={hour} className="bar-chart__col">
                        <div className="bar-chart__bar-wrapper">
                          <motion.div
                            className="bar-chart__bar"
                            initial={{ height: 0 }}
                            animate={{ height: `${(calls / maxCalls) * 100}%` }}
                            transition={{ duration: 0.8, delay: 0.5, ease: [0.22, 1, 0.36, 1] }}
                          />
                        </div>
                        <span className="bar-chart__label">{hour}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </motion.div>

              {/* Sentiment & Intents Row */}
              <div className="dashboard__metrics-row">
                {/* Sentiment */}
                <motion.div
                  className="dashboard__panel glass-card"
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.4 }}
                >
                  <div className="dashboard__panel-header">
                    <div className="dashboard__panel-title">
                      <MessageCircle size={18} />
                      <h3>Sentiment</h3>
                    </div>
                  </div>
                  <div className="sentiment-breakdown">
                    <div className="sentiment-bar">
                      {sentimentBreakdown.map(({ label, value, color }) => (
                        <motion.div
                          key={label}
                          className="sentiment-bar__segment"
                          style={{ background: color }}
                          initial={{ width: 0 }}
                          animate={{ width: `${value}%` }}
                          transition={{ duration: 1, delay: 0.6 }}
                          title={`${label}: ${value}%`}
                        />
                      ))}
                    </div>
                    <div className="sentiment-legend">
                      {sentimentBreakdown.map(({ label, value, color }) => (
                        <div key={label} className="sentiment-legend__item">
                          <span className="sentiment-legend__dot" style={{ background: color }} />
                          <span>{label}</span>
                          <span className="sentiment-legend__value">{value}%</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </motion.div>

                {/* Top Intents */}
                <motion.div
                  className="dashboard__panel glass-card"
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.5 }}
                >
                  <div className="dashboard__panel-header">
                    <div className="dashboard__panel-title">
                      <Zap size={18} />
                      <h3>Top Intents</h3>
                    </div>
                  </div>
                  <div className="top-intents">
                    {topIntents.map(({ intent, count, pct }) => (
                      <div key={intent} className="top-intent">
                        <div className="top-intent__header">
                          <span className="top-intent__name">{intent}</span>
                          <span className="top-intent__count">{count}</span>
                        </div>
                        <div className="top-intent__bar-bg">
                          <motion.div
                            className="top-intent__bar"
                            initial={{ width: 0 }}
                            animate={{ width: `${pct}%` }}
                            transition={{ duration: 0.8, delay: 0.7 }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </motion.div>
              </div>
            </div>
          </div>

          {/* Recent Resolutions */}
          <motion.div
            className="dashboard__panel glass-card dashboard__recent"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.6 }}
          >
            <div className="dashboard__panel-header">
              <div className="dashboard__panel-title">
                <CheckCircle size={18} />
                <h3>Recent Resolutions</h3>
              </div>
              <button className="btn btn-ghost btn-sm" id="view-all-resolutions">
                View All <ChevronDown size={14} />
              </button>
            </div>
            <div className="dashboard__resolutions">
              <div className="resolution-header">
                <span>ID</span>
                <span>Caller</span>
                <span>Topic</span>
                <span>Time</span>
                <span>Status</span>
              </div>
              {recentResolutions.map((r) => (
                <div key={r.id} className="resolution-row">
                  <span className="resolution-row__id">{r.id}</span>
                  <span className="resolution-row__caller">{r.caller}</span>
                  <span className="resolution-row__topic">{r.topic}</span>
                  <span className="resolution-row__time">{r.time}</span>
                  <span className={`resolution-row__status ${r.resolved ? 'resolution-row__status--resolved' : 'resolution-row__status--escalated'}`}>
                    {r.resolved ? <><CheckCircle size={14} /> Resolved</> : <><AlertTriangle size={14} /> Escalated</>}
                  </span>
                </div>
              ))}
            </div>
          </motion.div>
        </div>
      </div>
    </div>
  )
}

export default Dashboard
