'use client';

import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface PredictionResult {
  churn_probability: number;
  risk_level: string;
  employee_id?: string;
}

interface RetentionPlan {
  retention_plan: string[];
  generated_at: string;
}

const DEPARTMENTS = ['Sales', 'Research & Development', 'Human Resources'];
const JOB_ROLES = [
  'Sales Executive', 'Research Scientist', 'Laboratory Technician',
  'Manufacturing Director', 'Healthcare Representative', 'Manager',
  'Sales Representative', 'Research Director', 'Human Resources'
];
const EDUCATION_FIELDS = ['Life Sciences', 'Medical', 'Marketing', 'Technical Degree', 'Human Resources', 'Other'];
const BUSINESS_TRAVEL = ['Non-Travel', 'Travel_Rarely', 'Travel_Frequently'];

export default function DashboardPage() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [prediction, setPrediction] = useState<PredictionResult | null>(null);
  const [retentionPlan, setRetentionPlan] = useState<RetentionPlan | null>(null);
  const [loadingPlan, setLoadingPlan] = useState(false);

  const [formData, setFormData] = useState({
    Age: 35,
    BusinessTravel: 'Travel_Rarely',
    DailyRate: 1200,
    Department: 'Sales',
    DistanceFromHome: 10,
    Education: 3,
    EducationField: 'Life Sciences',
    EnvironmentSatisfaction: 3,
    Gender: 'Male',
    HourlyRate: 65,
    JobInvolvement: 3,
    JobLevel: 2,
    JobRole: 'Sales Executive',
    JobSatisfaction: 2,
    MaritalStatus: 'Married',
    MonthlyIncome: 6000,
    MonthlyRate: 15000,
    NumCompaniesWorked: 3,
    OverTime: 'No',
    PercentSalaryHike: 15,
    PerformanceRating: 3,
    RelationshipSatisfaction: 3,
    StockOptionLevel: 1,
    TotalWorkingYears: 10,
    TrainingTimesLastYear: 3,
    WorkLifeBalance: 3,
    YearsAtCompany: 5,
    YearsInCurrentRole: 3,
    YearsSinceLastPromotion: 1,
    YearsWithCurrManager: 3,
    employee_id: '',
  });

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) {
      router.push('/login');
    }
  }, [router]);

  const getToken = () => localStorage.getItem('token');

  const handleLogout = () => {
    localStorage.removeItem('token');
    router.push('/');
  };

  const handlePredict = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    setPrediction(null);
    setRetentionPlan(null);

    try {
      const token = getToken();
      const response = await fetch(`${API_URL}/predict`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify(formData),
      });

      if (!response.ok) {
        if (response.status === 401) {
          localStorage.removeItem('token');
          router.push('/login');
          return;
        }
        const data = await response.json();
        throw new Error(data.detail || 'Prediction failed');
      }

      const data: PredictionResult = await response.json();
      setPrediction(data);

      // Auto-generate retention plan if high risk
      if (data.churn_probability > 0.5) {
        generateRetentionPlan(data.churn_probability);
      }
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const generateRetentionPlan = async (probability: number) => {
    setLoadingPlan(true);

    try {
      const token = getToken();
      
      // Try LLM-based first, fallback to rule-based
      let response = await fetch(`${API_URL}/retention/generate-retention-plan`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({
          Age: formData.Age,
          Department: formData.Department,
          JobRole: formData.JobRole,
          JobSatisfaction: formData.JobSatisfaction,
          PerformanceRating: formData.PerformanceRating,
          churn_probability: probability,
          EnvironmentSatisfaction: formData.EnvironmentSatisfaction,
          WorkLifeBalance: formData.WorkLifeBalance,
          MonthlyIncome: formData.MonthlyIncome,
          YearsAtCompany: formData.YearsAtCompany,
        }),
      });

      // If LLM fails, use fallback
      if (!response.ok) {
        response = await fetch(`${API_URL}/retention/generate-fallback`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`,
          },
          body: JSON.stringify({
            Age: formData.Age,
            Department: formData.Department,
            JobRole: formData.JobRole,
            JobSatisfaction: formData.JobSatisfaction,
            PerformanceRating: formData.PerformanceRating,
            churn_probability: probability,
            EnvironmentSatisfaction: formData.EnvironmentSatisfaction,
            WorkLifeBalance: formData.WorkLifeBalance,
            MonthlyIncome: formData.MonthlyIncome,
            YearsAtCompany: formData.YearsAtCompany,
          }),
        });
      }

      if (response.ok) {
        const data: RetentionPlan = await response.json();
        setRetentionPlan(data);
      }
    } catch (err) {
      console.error('Failed to generate retention plan:', err);
    } finally {
      setLoadingPlan(false);
    }
  };

  const getRiskColor = (level: string) => {
    switch (level) {
      case 'High': return 'risk-high';
      case 'Medium': return 'risk-medium';
      default: return 'risk-low';
    }
  };

  return (
    <main className="min-h-screen">
      {/* Header */}
      <header className="glass sticky top-0 z-50">
        <nav className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex justify-between items-center">
          <Link href="/" className="flex items-center space-x-2">
            <span className="text-2xl">🎯</span>
            <span className="text-xl font-bold gradient-text">RetentionAI</span>
          </Link>
          <button onClick={handleLogout} className="text-dark-300 hover:text-white transition-colors">
            Logout
          </button>
        </nav>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid lg:grid-cols-2 gap-8">
          {/* Employee Form */}
          <div className="card p-6">
            <h2 className="text-xl font-bold text-white mb-6">Employee Information</h2>
            
            <form onSubmit={handlePredict} className="space-y-4">
              {error && (
                <div className="bg-red-500/10 border border-red-500/50 text-red-400 px-4 py-3 rounded-xl text-sm">
                  {error}
                </div>
              )}

              <div className="grid grid-cols-2 gap-4">
                <div className="form-field">
                  <label className="form-label">Age</label>
                  <input type="number" className="input" value={formData.Age}
                    onChange={(e) => setFormData({...formData, Age: parseInt(e.target.value)})} min={18} max={70} />
                </div>
                <div className="form-field">
                  <label className="form-label">Gender</label>
                  <select className="select" value={formData.Gender}
                    onChange={(e) => setFormData({...formData, Gender: e.target.value})}>
                    <option value="Male">Male</option>
                    <option value="Female">Female</option>
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="form-field">
                  <label className="form-label">Department</label>
                  <select className="select" value={formData.Department}
                    onChange={(e) => setFormData({...formData, Department: e.target.value})}>
                    {DEPARTMENTS.map(d => <option key={d} value={d}>{d}</option>)}
                  </select>
                </div>
                <div className="form-field">
                  <label className="form-label">Job Role</label>
                  <select className="select" value={formData.JobRole}
                    onChange={(e) => setFormData({...formData, JobRole: e.target.value})}>
                    {JOB_ROLES.map(r => <option key={r} value={r}>{r}</option>)}
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="form-field">
                  <label className="form-label">Monthly Income ($)</label>
                  <input type="number" className="input" value={formData.MonthlyIncome}
                    onChange={(e) => setFormData({...formData, MonthlyIncome: parseInt(e.target.value)})} />
                </div>
                <div className="form-field">
                  <label className="form-label">Years at Company</label>
                  <input type="number" className="input" value={formData.YearsAtCompany}
                    onChange={(e) => setFormData({...formData, YearsAtCompany: parseInt(e.target.value)})} min={0} />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="form-field">
                  <label className="form-label">Job Satisfaction (1-4)</label>
                  <input type="number" className="input" value={formData.JobSatisfaction}
                    onChange={(e) => setFormData({...formData, JobSatisfaction: parseInt(e.target.value)})} min={1} max={4} />
                </div>
                <div className="form-field">
                  <label className="form-label">Environment Satisfaction (1-4)</label>
                  <input type="number" className="input" value={formData.EnvironmentSatisfaction}
                    onChange={(e) => setFormData({...formData, EnvironmentSatisfaction: parseInt(e.target.value)})} min={1} max={4} />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="form-field">
                  <label className="form-label">Work-Life Balance (1-4)</label>
                  <input type="number" className="input" value={formData.WorkLifeBalance}
                    onChange={(e) => setFormData({...formData, WorkLifeBalance: parseInt(e.target.value)})} min={1} max={4} />
                </div>
                <div className="form-field">
                  <label className="form-label">Performance Rating (1-4)</label>
                  <input type="number" className="input" value={formData.PerformanceRating}
                    onChange={(e) => setFormData({...formData, PerformanceRating: parseInt(e.target.value)})} min={1} max={4} />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="form-field">
                  <label className="form-label">Overtime</label>
                  <select className="select" value={formData.OverTime}
                    onChange={(e) => setFormData({...formData, OverTime: e.target.value})}>
                    <option value="No">No</option>
                    <option value="Yes">Yes</option>
                  </select>
                </div>
                <div className="form-field">
                  <label className="form-label">Business Travel</label>
                  <select className="select" value={formData.BusinessTravel}
                    onChange={(e) => setFormData({...formData, BusinessTravel: e.target.value})}>
                    {BUSINESS_TRAVEL.map(t => <option key={t} value={t}>{t.replace('_', ' ')}</option>)}
                  </select>
                </div>
              </div>

              <button type="submit" disabled={loading} className="w-full btn-primary mt-6">
                {loading ? 'Analyzing...' : 'Predict Churn Risk'}
              </button>
            </form>
          </div>

          {/* Results Panel */}
          <div className="space-y-6">
            {/* Prediction Result */}
            <div className="card p-6">
              <h2 className="text-xl font-bold text-white mb-6">Prediction Result</h2>
              
              {!prediction ? (
                <div className="text-center py-12 text-dark-400">
                  <div className="text-4xl mb-4">📊</div>
                  <p>Fill in the employee information and click "Predict Churn Risk"</p>
                </div>
              ) : (
                <div className="space-y-6">
                  <div className="text-center">
                    <div className="text-6xl font-bold gradient-text mb-2">
                      {(prediction.churn_probability * 100).toFixed(1)}%
                    </div>
                    <p className="text-dark-400">Churn Probability</p>
                  </div>

                  <div className="flex justify-center">
                    <span className={`px-6 py-3 rounded-full text-lg font-semibold ${getRiskColor(prediction.risk_level)}`}>
                      {prediction.risk_level} Risk
                    </span>
                  </div>

                  {prediction.churn_probability > 0.5 && (
                    <div className="bg-red-500/10 border border-red-500/30 rounded-xl p-4 text-center">
                      <p className="text-red-400">
                        ⚠️ High attrition risk detected. Retention plan generated below.
                      </p>
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Retention Plan */}
            {(loadingPlan || retentionPlan) && (
              <div className="card p-6">
                <h2 className="text-xl font-bold text-white mb-6 flex items-center">
                  <span className="mr-2">🤖</span>
                  AI Retention Plan
                </h2>
                
                {loadingPlan ? (
                  <div className="text-center py-8">
                    <div className="animate-spin text-4xl mb-4">⚙️</div>
                    <p className="text-dark-400">Generating personalized retention plan...</p>
                  </div>
                ) : retentionPlan && (
                  <div className="space-y-4">
                    {retentionPlan.retention_plan.map((action, index) => (
                      <div key={index} className="flex items-start space-x-3 p-4 bg-primary-500/10 rounded-xl border border-primary-500/30">
                        <span className="flex-shrink-0 w-8 h-8 bg-primary-500 rounded-full flex items-center justify-center text-white font-bold">
                          {index + 1}
                        </span>
                        <p className="text-dark-200">{action}</p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </main>
  );
}
