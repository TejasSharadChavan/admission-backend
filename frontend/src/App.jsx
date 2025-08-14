import{ useState } from "react";
import { GraduationCap, Sparkles, TrendingUp, Award, ChevronRight, Users, Target } from "lucide-react";
import './App.css'; // You'll need to create this CSS file

function App() {
  const [form, setForm] = useState({
    Gender: "",
    Category: "",
    CET_percentile: "",
    JEE_percentile: ""
  });
  const [result, setResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [showResults, setShowResults] = useState(false);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setShowResults(false);
    
    try {
      const res = await fetch("http://127.0.0.1:8000/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form)
      });
      const data = await res.json();
      console.log("Backend response:", data);
      setResult(data);
      
      // Simulate loading for better UX
      setTimeout(() => {
        setIsLoading(false);
        setShowResults(true);
      }, 1500);
    } catch (error) {
      console.error("Error:", error);
      setIsLoading(false);
    }
  };

  return (
    <div className="app-container">
      {/* Animated background elements */}
      <div className="background-overlay">
        <div className="bg-element bg-element-1"></div>
        <div className="bg-element bg-element-2"></div>
        <div className="bg-element bg-element-3"></div>
      </div>
      
      {/* Floating particles */}
      <div className="particles-container">
        {[...Array(20)].map((_, i) => (
          <div
            key={i}
            className="particle"
            style={{
              left: `${Math.random() * 100}%`,
              top: `${Math.random() * 100}%`,
              animationDelay: `${Math.random() * 3}s`
            }}
          ></div>
        ))}
      </div>

      <div className="content-container">
        {/* Header */}
        <div className="header">
          <div className="header-icon">
            <GraduationCap size={40} />
          </div>
          <h1 className="main-title">Future Path Advisor</h1>
          <p className="subtitle">
            Discover your ideal engineering branch with AI-powered recommendations tailored to your academic performance
          </p>
        </div>

        <div className="main-content">
          <div className="grid-container">
            {/* Form Section */}
            <div className="form-card">
              <div className="card-header">
                <Sparkles size={24} className="header-icon-small" />
                <h2 className="card-title">Your Academic Profile</h2>
              </div>
              
              <form onSubmit={handleSubmit} className="form-container">
                <div className="input-group">
                  <label className="input-label">
                    <Users size={16} />
                    Gender
                  </label>
                  <select
                    name="Gender"
                    value={form.Gender}
                    onChange={handleChange}
                    className="form-input form-select"
                    required
                  >
                    <option value="">Select Gender</option>
                    <option value="Male">Male</option>
                    <option value="Female">Female</option>
                    <option value="Other">Other</option>
                  </select>
                </div>

                <div className="input-group">
                  <label className="input-label">
                    <Award size={16} />
                    Category
                  </label>
                  <select
                    name="Category"
                    value={form.Category}
                    onChange={handleChange}
                    className="form-input form-select"
                    required
                  >
                    <option value="">Select Category</option>
                    <option value="General">General</option>
                    <option value="OBC">OBC</option>
                    <option value="SC">SC</option>
                    <option value="ST">ST</option>
                  </select>
                </div>

                <div className="input-group">
                  <label className="input-label">
                    <TrendingUp size={16} />
                    CET Percentile
                  </label>
                  <input
                    name="CET_percentile"
                    type="number"
                    min="0"
                    max="100"
                    step="0.01"
                    value={form.CET_percentile}
                    onChange={handleChange}
                    placeholder="Enter your CET percentile (0-100)"
                    className="form-input"
                    required
                  />
                </div>

                <div className="input-group">
                  <label className="input-label">
                    <Target size={16} />
                    JEE Percentile
                  </label>
                  <input
                    name="JEE_percentile"
                    type="number"
                    min="0"
                    max="100"
                    step="0.01"
                    value={form.JEE_percentile}
                    onChange={handleChange}
                    placeholder="Enter your JEE percentile (0-100)"
                    className="form-input"
                    required
                  />
                </div>

                <button
                  type="submit"
                  disabled={isLoading}
                  className={`submit-button ${isLoading ? 'loading' : ''}`}
                >
                  {isLoading ? (
                    <>
                      <div className="spinner"></div>
                      Analyzing Your Profile...
                    </>
                  ) : (
                    <>
                      Get My Recommendations
                      <ChevronRight size={20} className="button-icon" />
                    </>
                  )}
                </button>
              </form>
            </div>

            {/* Results Section */}
            <div className="results-section">
              {!result && !isLoading && (
                <div className="empty-state">
                  <div className="empty-state-icon">
                    <GraduationCap size={64} />
                  </div>
                  <h3 className="empty-state-title">Ready to Discover?</h3>
                  <p className="empty-state-text">Fill out your academic details to get personalized branch recommendations</p>
                </div>
              )}

              {isLoading && (
                <div className="loading-state">
                  <div className="loading-icon">
                    <div className="loading-spinner"></div>
                  </div>
                  <h3 className="loading-title">Analyzing Your Profile</h3>
                  <p className="loading-text">Our AI is processing your academic data to find the perfect matches...</p>
                </div>
              )}

              {result && showResults && (
                <div className="results-card">
                  <div className="results-header">
                    <div className="results-icon">
                      <Award size={24} />
                    </div>
                    <h3 className="results-title">Your Recommendations</h3>
                  </div>
                  
                  <div className="recommendations-container">
                    <h4 className="recommendations-subtitle">Recommended Branches:</h4>
                    <div className="branches-list">
                      {result.recommended_branches?.map((branch, idx) => (
                        <div
                          key={idx}
                          className="branch-item"
                          style={{ animationDelay: `${idx * 100}ms` }}
                        >
                          <div className="branch-number">
                            {idx + 1}
                          </div>
                          <span className="branch-name">{branch}</span>
                        </div>
                      )) || (
                        <p className="no-recommendations">No recommendations available</p>
                      )}
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;