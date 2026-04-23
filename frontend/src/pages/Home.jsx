import { useEffect, useState } from "react";
import "../styles/home.css";
import { useNavigate } from "react-router";
import Layout from "../components/Layout";
import { validateSession } from "../api/api.js";
import { TrendingUp, Activity, Briefcase } from "lucide-react";
// import "../styles/home.css";
export default function Home() {
  const navigate = useNavigate();
  const [user] = useState({ username: "Trader" });

  useEffect(() => {
    const init = async () => {
      const valid = await validateSession();
      if (!valid) {
        navigate("/login");
      }
    };
    init();
  }, [navigate]);

  const stats = [
    {
      title: "Total Balance",
      value: "₹1,25,000",
      icon: Activity,
      gradient: "purple-gradient",
    },
    {
      title: "Today's P&L",
      value: "+₹2,350",
      icon: TrendingUp,
      gradient: "green-gradient",
      positive: true,
    },
    {
      title: "Open Positions",
      value: "5 Trades",
      icon: Briefcase,
      gradient: "blue-gradient",
    },
  ];

  const recentTrades = [
    { stock: "RELIANCE", qty: 50, price: "₹2,450", profit: "+₹1,200", positive: true },
    { stock: "TCS", qty: 20, price: "₹3,650", profit: "-₹450", positive: false },
    { stock: "INFY", qty: 30, price: "₹1,520", profit: "+₹890", positive: true },
  ];

  const marketOverview = [
    { index: "NIFTY 50", value: "19,550.25", change: "+0.85%", positive: true },
    { index: "SENSEX", value: "65,220.30", change: "+1.02%", positive: true },
    { index: "BANK NIFTY", value: "44,180.50", change: "-0.32%", positive: false },
  ];

  return (
    <Layout>
      <div className="home-wrapper">
        {/* Stats Grid */}
        <section className="stats-grid">
          {stats.map((stat, index) => {
            const Icon = stat.icon;
            return (
              <div key={index} className={`stat-card ${stat.gradient}`}>
                <div className="stat-content">
                  <div className="stat-info">
                    <p className="stat-label">{stat.title}</p>
                    <p className={`stat-value ${stat.positive ? "positive" : ""}`}>
                      {stat.value}
                    </p>
                  </div>
                  <div className="stat-icon">
                    <Icon className="size-6" />
                  </div>
                </div>
                <div className="stat-glow" />
              </div>
            );
          })}
        </section>

        {/* Content Grid */}
        <div className="content-grid">
          {/* Recent Trades */}
          <div className="content-card">
            <h3 className="card-title">Recent Trades</h3>
            <div className="trades-list">
              {recentTrades.map((trade, idx) => (
                <div key={idx} className="trade-item">
                  <div className="trade-info">
                    <p className="trade-name">{trade.stock}</p>
                    <p className="trade-detail">Qty: {trade.qty}</p>
                  </div>
                  <div className="trade-right">
                    <p className="trade-price">{trade.price}</p>
                    <p className={`trade-profit ${trade.positive ? "positive" : "negative"}`}>
                      {trade.profit}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Market Overview */}
          <div className="content-card">
            <h3 className="card-title">Market Overview</h3>
            <div className="market-list">
              {marketOverview.map((market, idx) => (
                <div key={idx} className="market-item">
                  <div className="market-info">
                    <p className="market-name">{market.index}</p>
                    <p className="market-value">{market.value}</p>
                  </div>
                  <div className={`market-change ${market.positive ? "positive" : "negative"}`}>
                    {market.change}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
}
