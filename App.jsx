
import React, { useCallback, useEffect, useMemo, useState } from "react";
import {
  ResponsiveContainer,
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip,
  BarChart, Bar, PieChart, Pie, Cell, Legend,
  ComposedChart, Line
} from "recharts";
import "./App.css";

const API = "http://127.0.0.1:8000";
const COLORS = ["#6366f1", "#06b6d4", "#10b981", "#f59e0b", "#ec4899"];

const money = (value) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0
  }).format(value || 0);

const number = (value) =>
  new Intl.NumberFormat("en-IN").format(value || 0);

function App() {
  const [data, setData] = useState(null);
  const [advanced, setAdvanced] = useState(null);
  const [insights, setInsights] = useState([]);
  const [orders, setOrders] = useState([]);
  const [filters, setFilters] = useState({
    start_date: "",
    end_date: "",
    category: "All",
    region: "All",
    search: ""
  });

  const [options, setOptions] = useState({
    categories: [],
    regions: [],
    min_date: "",
    max_date: ""
  });

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [lastUpdated, setLastUpdated] = useState("");

  const query = useMemo(() => {
    const params = new URLSearchParams();

    Object.entries(filters).forEach(([key, value]) => {
      if (value && value !== "All") params.set(key, value);
    });

    return params.toString();
  }, [filters]);

  const loadDashboard = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const suffix = query ? `?${query}` : "";

      const [dashboardRes, advancedRes, insightsRes, ordersRes] =
        await Promise.all([
          fetch(`${API}/api/dashboard${suffix}`),
          fetch(`${API}/api/advanced-analytics${suffix}`),
          fetch(`${API}/api/insights${suffix}`),
          fetch(`${API}/api/recent-orders${suffix}`)
        ]);

      const responses = [
        dashboardRes, advancedRes, insightsRes, ordersRes
      ];

      for (const response of responses) {
        if (!response.ok) {
          throw new Error(`API error: ${response.status}`);
        }
      }

      const [dashboard, analytics, insightData, orderData] =
        await Promise.all(responses.map(res => res.json()));

      setData(dashboard);
      setAdvanced(analytics);
      setInsights(insightData.insights || []);
      setOrders(orderData.orders || []);
      setLastUpdated(new Date().toLocaleTimeString());
    } catch (err) {
      setError(
        `${err.message}. Make sure the FastAPI backend is running on port 8000.`
      );
    } finally {
      setLoading(false);
    }
  }, [query]);

  useEffect(() => {
    fetch(`${API}/api/filters`)
      .then(res => {
        if (!res.ok) throw new Error("Could not load filter options");
        return res.json();
      })
      .then(setOptions)
      .catch(err => setError(err.message));
  }, []);

  useEffect(() => {
    const timer = setTimeout(loadDashboard, 300);
    return () => clearTimeout(timer);
  }, [loadDashboard]);

  const updateFilter = (key, value) => {
    setFilters(prev => ({ ...prev, [key]: value }));
  };

  const resetFilters = () => {
    setFilters({
      start_date: "",
      end_date: "",
      category: "All",
      region: "All",
      search: ""
    });
  };

  const exportCSV = () => {
    window.open(
      `${API}/api/export-filtered${query ? `?${query}` : ""}`,
      "_blank"
    );
  };

  const kpis = data?.kpis || {};

  const pieData = (data?.category_sales || []).filter(
    item => Number(item.Sales) > 0
  );

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">S</div>
          <div>
            <h2>SalesVision</h2>
            <span>ANALYTICS PLATFORM</span>
          </div>
        </div>

        <nav>
          <a className="active" href="#overview">▦ Dashboard</a>
          <a href="#performance">◈ Performance</a>
          <a href="#products">▤ Products</a>
          <a href="#insights">✧ Insights</a>
          <a href="#orders">▣ Orders</a>
        </nav>

        <div className="sidebar-bottom">
          <span>SALESVISION</span>
          <p>Executive Analytics v2.0</p>
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <h1>Executive Dashboard</h1>
            <p>Monitor business performance and sales trends.</p>
          </div>

          <div className="header-actions">
            <span className="live-status">● LIVE DATA</span>
            <button onClick={loadDashboard} className="secondary-btn">
              ↻ Refresh
            </button>
            <button onClick={exportCSV} className="primary-btn">
              ↓ Export CSV
            </button>
          </div>
        </header>

        {error && (
          <div className="error-banner">
            <span>{error}</span>
            <button onClick={loadDashboard}>Retry</button>
          </div>
        )}

        <section className="filter-panel">
          <div className="filter-heading">
            <div>
              <h3>Filters</h3>
              <span>Customize your analytics view</span>
            </div>
            <button onClick={resetFilters} className="reset-btn">
              Reset all
            </button>
          </div>

          <div className="filters">
            <label>
              Start date
              <input
                type="date"
                min={options.min_date}
                max={filters.end_date || options.max_date}
                value={filters.start_date}
                onChange={e => updateFilter("start_date", e.target.value)}
              />
            </label>

            <label>
              End date
              <input
                type="date"
                min={filters.start_date || options.min_date}
                max={options.max_date}
                value={filters.end_date}
                onChange={e => updateFilter("end_date", e.target.value)}
              />
            </label>

            <label>
              Category
              <select
                value={filters.category}
                onChange={e => updateFilter("category", e.target.value)}
              >
                <option value="All">All categories</option>
                {options.categories.map(item =>
                  <option key={item} value={item}>{item}</option>
                )}
              </select>
            </label>

            <label>
              Region
              <select
                value={filters.region}
                onChange={e => updateFilter("region", e.target.value)}
              >
                <option value="All">All regions</option>
                {options.regions.map(item =>
                  <option key={item} value={item}>{item}</option>
                )}
              </select>
            </label>

            <label className="search-label">
              Search products / orders
              <input
                type="search"
                placeholder="Search..."
                value={filters.search}
                onChange={e => updateFilter("search", e.target.value)}
              />
            </label>
          </div>
        </section>

        {loading && (
          <div className="loading">
            <div className="spinner"></div>
            Updating dashboard...
          </div>
        )}

        {!loading && data && (
          <>
            <section id="overview" className="kpi-grid">
              <KPI title="Total Sales" value={money(kpis.total_sales)} icon="₹" />
              <KPI title="Total Profit" value={money(kpis.total_profit)} icon="↗" />
              <KPI title="Total Orders" value={number(kpis.total_orders)} icon="▣" />
              <KPI title="Total Quantity" value={number(kpis.total_quantity)} icon="▤" />
              <KPI title="Profit Margin" value={`${kpis.profit_margin}%`} icon="%" />
              <KPI title="Average Order Value" value={money(kpis.average_order_value)} icon="◈" />
            </section>

            <section id="performance" className="chart-grid">
              <div className="panel large-panel">
                <div className="panel-heading">
                  <div>
                    <h3>Sales & Profit Trend</h3>
                    <p>Monthly business performance</p>
                  </div>
                </div>

                <ResponsiveContainer width="100%" height={310}>
                  <ComposedChart data={data.monthly_sales}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} />
                    <XAxis dataKey="Month" />
                    <YAxis yAxisId="sales" />
                    <YAxis yAxisId="profit" orientation="right" />
                    <Tooltip formatter={value => money(value)} />
                    <Legend />
                    <Area
                      yAxisId="sales"
                      type="monotone"
                      dataKey="Sales"
                      fill="#6366f1"
                      fillOpacity={0.12}
                      stroke="#6366f1"
                      strokeWidth={2}
                    />
                    <Line
                      yAxisId="profit"
                      type="monotone"
                      dataKey="Profit"
                      stroke="#10b981"
                      strokeWidth={3}
                      dot={false}
                    />
                  </ComposedChart>
                </ResponsiveContainer>
              </div>

              <div className="panel">
                <div className="panel-heading">
                  <div>
                    <h3>Category Distribution</h3>
                    <p>Sales by category</p>
                  </div>
                </div>

                <ResponsiveContainer width="100%" height={310}>
                  <PieChart>
                    <Pie
                      data={pieData}
                      dataKey="Sales"
                      nameKey="Category"
                      cx="50%"
                      cy="48%"
                      outerRadius={100}
                      label={({ name, percent }) =>
                        `${name} ${(percent * 100).toFixed(0)}%`
                      }
                    >
                      {pieData.map((entry, index) =>
                        <Cell
                          key={entry.Category}
                          fill={COLORS[index % COLORS.length]}
                        />
                      )}
                    </Pie>
                    <Tooltip formatter={value => money(value)} />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </section>

            <section className="chart-grid">
              <div className="panel">
                <div className="panel-heading">
                  <div>
                    <h3>Regional Performance</h3>
                    <p>Sales by region</p>
                  </div>
                </div>

                <ResponsiveContainer width="100%" height={280}>
                  <BarChart data={data.region_sales}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} />
                    <XAxis dataKey="Region" />
                    <YAxis />
                    <Tooltip formatter={value => money(value)} />
                    <Bar dataKey="Sales" fill="#6366f1" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>

              <div className="panel">
                <div className="panel-heading">
                  <div>
                    <h3>Segment Analysis</h3>
                    <p>Sales across customer segments</p>
                  </div>
                </div>

                <ResponsiveContainer width="100%" height={280}>
                  <BarChart data={advanced?.segments || []}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} />
                    <XAxis dataKey="Segment" />
                    <YAxis />
                    <Tooltip formatter={value => money(value)} />
                    <Legend />
                    <Bar dataKey="Sales" fill="#06b6d4" />
                    <Bar dataKey="Profit" fill="#10b981" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </section>

            <section id="products" className="chart-grid">
              <ProductTable
                title="Top 10 Products"
                subtitle="Ranked by sales"
                products={data.top_products}
                field="Sales"
              />

              <ProductTable
                title="Lowest Profit Products"
                subtitle="Products requiring attention"
                products={data.worst_products}
                field="Profit"
              />
            </section>

            <section id="insights" className="panel insights-panel">
              <div className="panel-heading">
                <div>
                  <h3>Business Intelligence Insights</h3>
                  <p>Automatically generated from filtered data</p>
                </div>
                <span className="insight-icon">✧</span>
              </div>

              <div className="insight-grid">
                {insights.map((item, index) => (
                  <div className="insight-item" key={index}>
                    <span>{index + 1}</span>
                    <p>{item}</p>
                  </div>
                ))}
              </div>
            </section>

            <section id="orders" className="panel table-panel">
              <div className="panel-heading">
                <div>
                  <h3>Recent Orders</h3>
                  <p>Latest 15 matching dataset records</p>
                </div>
                <span>{number(data.total_records)} records</span>
              </div>

              <div className="table-scroll">
                <table>
                  <thead>
                    <tr>
                      <th>Order ID</th>
                      <th>Date</th>
                      <th>Product</th>
                      <th>Category</th>
                      <th>Region</th>
                      <th>Sales</th>
                      <th>Profit</th>
                    </tr>
                  </thead>
                  <tbody>
                    {orders.map((order, index) => (
                      <tr key={`${order["Order ID"]}-${index}`}>
                        <td>{order["Order ID"]}</td>
                        <td>{order["Order Date"]}</td>
                        <td>{order["Product Name"]}</td>
                        <td>{order.Category}</td>
                        <td>{order.Region}</td>
                        <td>{money(order.Sales)}</td>
                        <td className={order.Profit < 0 ? "negative" : "positive"}>
                          {money(order.Profit)}
                        </td>
                      </tr>
                    ))}
                    {orders.length === 0 && (
                      <tr><td colSpan="7">No matching orders found.</td></tr>
                    )}
                  </tbody>
                </table>
              </div>
            </section>
          </>
        )}

        <footer>
          SalesVision © 2026 · Executive Analytics Platform
          <span>Last updated: {lastUpdated || "Not yet loaded"}</span>
        </footer>
      </main>
    </div>
  );
}

function KPI({ title, value, icon }) {
  return (
    <div className="kpi-card">
      <div className="kpi-top">
        <span>{title}</span>
        <div className="kpi-icon">{icon}</div>
      </div>
      <h2>{value}</h2>
      <small>Based on current filters</small>
    </div>
  );
}

function ProductTable({ title, subtitle, products, field }) {
  return (
    <div className="panel table-panel">
      <div className="panel-heading">
        <div>
          <h3>{title}</h3>
          <p>{subtitle}</p>
        </div>
      </div>
      <div className="table-scroll">
        <table>
          <thead>
            <tr><th>Product</th><th>{field}</th></tr>
          </thead>
          <tbody>
            {products.map((item, index) => (
              <tr key={item["Product Name"]}>
                <td>
                  <span className="rank">{index + 1}</span>
                  {item["Product Name"]}
                </td>
                <td className={item[field] < 0 ? "negative" : ""}>
                  {money(item[field])}
                </td>
              </tr>
            ))}
            {products.length === 0 && (
              <tr><td colSpan="2">No products found.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default App;





