'use client';

import { useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';
import { 
  BarChart2, 
  AlertTriangle, 
  CheckCircle,
} from 'lucide-react';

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

export default function DashboardPage() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [prediction, setPrediction] = useState<PredictionResult | null>(null);
  const [retentionPlan, setRetentionPlan] = useState<RetentionPlan | null>(null);
  const [loadingPlan, setLoadingPlan] = useState(false);

  // Default values reset to neutral/low to avoid "happy bias"
  const [formData, setFormData] = useState({
    Age: 30,
    BusinessTravel: 'Travel_Rarely',
    DailyRate: 800,
    Department: 'Sales',
    DistanceFromHome: 5,
    Education: 3,
    EducationField: 'Life Sciences',
    EnvironmentSatisfaction: 2,
    Gender: 'Male',
    HourlyRate: 50,
    JobInvolvement: 3,
    JobLevel: 1,
    JobRole: 'Sales Executive',
    JobSatisfaction: 2,
    MaritalStatus: 'Single',
    MonthlyIncome: 4000,
    MonthlyRate: 10000,
    NumCompaniesWorked: 1,
    OverTime: 'No',
    PercentSalaryHike: 12,
    PerformanceRating: 3,
    RelationshipSatisfaction: 3,
    StockOptionLevel: 0,
    TotalWorkingYears: 6,
    TrainingTimesLastYear: 2,
    WorkLifeBalance: 3,
    YearsAtCompany: 2,
    YearsInCurrentRole: 2,
    YearsSinceLastPromotion: 1,
    YearsWithCurrManager: 2,
    employee_id: '',
  });

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) {
      router.push('/login');
    }
  }, [router]);

  const getToken = () => localStorage.getItem('token');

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
      let response = await fetch(`${API_URL}/retention/generate-retention-plan`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({ ...formData, churn_probability: probability }),
      });

      if (!response.ok) {
        response = await fetch(`${API_URL}/retention/generate-fallback`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`,
          },
          body: JSON.stringify({ ...formData, churn_probability: probability }),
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
      case 'High': return 'text-red-600 bg-red-50 border-red-200';
      case 'Medium': return 'text-yellow-600 bg-yellow-50 border-yellow-200';
      default: return 'text-green-600 bg-green-50 border-green-200';
    }
  };

  return (
    <>
      <header className="mb-8 flex justify-between items-center">
         <div>
          <h1 className="text-2xl font-bold text-slate-900">Employee Risk Analysis</h1>
          <p className="text-slate-500">Enter employee data to predict turnover risk.</p>
         </div>
      </header>

      <div className="grid lg:grid-cols-3 gap-8 items-start">
        
        {/* Input Form Column */}
        <div className="lg:col-span-2 space-y-6">
          <div className="card-saas p-6">
            <form onSubmit={handlePredict} className="space-y-6">
              {error && (
                <div className="bg-red-50 text-red-600 px-4 py-3 rounded-lg text-sm border border-red-200 flex items-center gap-2">
                  <AlertTriangle size={16} /> {error}
                </div>
              )}

              {/* Section: Core Info */}
              <div className="pb-4 border-b border-slate-100">
                <h3 className="text-sm font-semibold text-slate-900 mb-4 uppercase tracking-wider">Demographics</h3>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="label-saas">Age</label>
                    <input type="number" className="input-saas" value={formData.Age || ''}
                      onChange={(e) => setFormData({...formData, Age: parseInt(e.target.value) || 0})} />
                  </div>
                  <div>
                    <label className="label-saas">Gender</label>
                    <select className="select-saas" value={formData.Gender}
                      onChange={(e) => setFormData({...formData, Gender: e.target.value})}>
                      <option value="Male">Male</option>
                      <option value="Female">Female</option>
                    </select>
                  </div>
                </div>
              </div>

              {/* Section: Job Info */}
              <div className="pb-4 border-b border-slate-100">
                <h3 className="text-sm font-semibold text-slate-900 mb-4 uppercase tracking-wider">Role & Compensation</h3>
                <div className="grid grid-cols-2 gap-4 mb-4">
                  <div>
                    <label className="label-saas">Department</label>
                    <select className="select-saas" value={formData.Department}
                      onChange={(e) => setFormData({...formData, Department: e.target.value})}>
                      {DEPARTMENTS.map(d => <option key={d} value={d}>{d}</option>)}
                    </select>
                  </div>
                  <div>
                    <label className="label-saas">Job Role</label>
                    <select className="select-saas" value={formData.JobRole}
                      onChange={(e) => setFormData({...formData, JobRole: e.target.value})}>
                      {JOB_ROLES.map(r => <option key={r} value={r}>{r}</option>)}
                    </select>
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="label-saas">Monthly Income ($)</label>
                    <input type="number" className="input-saas" value={formData.MonthlyIncome || ''}
                      onChange={(e) => setFormData({...formData, MonthlyIncome: parseInt(e.target.value) || 0})} />
                  </div>
                  <div>
                    <label className="label-saas">Overtime</label>
                    <select className="select-saas" value={formData.OverTime}
                      onChange={(e) => setFormData({...formData, OverTime: e.target.value})}>
                      <option value="No">No</option>
                      <option value="Yes">Yes</option>
                    </select>
                  </div>
                </div>
              </div>

              {/* Section: Satisfaction Metrics */}
              <div className="pb-4 border-b border-slate-100">
                <h3 className="text-sm font-semibold text-slate-900 mb-4 uppercase tracking-wider bg-yellow-50 inline-block px-2 py-1 rounded text-yellow-800">Key Risk Indicators (1-4)</h3>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                  <div className="space-y-1">
                    <label className="label-saas whitespace-nowrap">Job Satisf.</label>
                    <input type="number" className="input-saas" value={formData.JobSatisfaction || ''}
                      onChange={(e) => setFormData({...formData, JobSatisfaction: parseInt(e.target.value) || 0})} min={1} max={4} />
                  </div>
                  <div className="space-y-1">
                    <label className="label-saas whitespace-nowrap">Env. Satisf.</label>
                    <input type="number" className="input-saas" value={formData.EnvironmentSatisfaction || ''}
                      onChange={(e) => setFormData({...formData, EnvironmentSatisfaction: parseInt(e.target.value) || 0})} min={1} max={4} />
                  </div>
                   <div className="space-y-1">
                    <label className="label-saas whitespace-nowrap">Work-Life</label>
                    <input type="number" className="input-saas" value={formData.WorkLifeBalance || ''}
                      onChange={(e) => setFormData({...formData, WorkLifeBalance: parseInt(e.target.value) || 0})} min={1} max={4} />
                  </div>
                  <div className="space-y-1">
                    <label className="label-saas whitespace-nowrap">Performance</label>
                    <input type="number" className="input-saas" value={formData.PerformanceRating || ''}
                      onChange={(e) => setFormData({...formData, PerformanceRating: parseInt(e.target.value) || 0})} min={1} max={4} />
                  </div>
                </div>
              </div>
              
              {/* Section: Tenure */}
              <div>
                 <h3 className="text-sm font-semibold text-slate-900 mb-4 uppercase tracking-wider">Tenure & History</h3>
                 <div className="grid grid-cols-3 gap-4">
                    <div>
                      <label className="label-saas">Years at Co.</label>
                      <input type="number" className="input-saas" value={formData.YearsAtCompany || ''}
                        onChange={(e) => setFormData({...formData, YearsAtCompany: parseInt(e.target.value) || 0})} />
                    </div>
                    <div>
                      <label className="label-saas">In Current Role</label>
                      <input type="number" className="input-saas" value={formData.YearsInCurrentRole || ''}
                        onChange={(e) => setFormData({...formData, YearsInCurrentRole: parseInt(e.target.value) || 0})} />
                    </div>
                     <div>
                      <label className="label-saas">Since Promo</label>
                      <input type="number" className="input-saas" value={formData.YearsSinceLastPromotion || ''}
                        onChange={(e) => setFormData({...formData, YearsSinceLastPromotion: parseInt(e.target.value) || 0})} />
                    </div>
                 </div>
              </div>


              <div className="pt-4 flex justify-end">
                <button type="submit" disabled={loading} className={`btn-primary w-full sm:w-auto ${loading ? 'opacity-75 cursor-not-allowed' : ''}`}>
                  {loading ? (
                     <>
                       <span className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent"></span>
                       Processing...
                     </>
                  ) : (
                    <>
                      Run Prediction Model
                    </>
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>

        {/* Results Column */}
        <div className="space-y-6">
          {prediction ? (
            <div className="card-saas overflow-hidden border-t-4" style={{ borderColor: prediction.risk_level === 'High' ? '#dc2626' : prediction.risk_level === 'Medium' ? '#ca8a04' : '#16a34a' }}>
              <div className="p-6">
                <h3 className="text-slate-500 font-medium text-sm uppercase tracking-wider mb-2">Churn Probability</h3>
                <div className="flex items-baseline gap-2 mb-4">
                  <span className="text-5xl font-extrabold text-slate-900">
                    {(prediction.churn_probability * 100).toFixed(1)}%
                  </span>
                </div>
                
                <div className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium border ${getRiskColor(prediction.risk_level)}`}>
                  {prediction.risk_level} Risk
                </div>

                {prediction.churn_probability > 0.5 && (
                   <div className="mt-6 p-4 bg-red-50 rounded-lg border border-red-100">
                     <div className="flex items-start gap-3">
                       <AlertTriangle className="text-red-500 shrink-0 mt-0.5" size={18} />
                       <p className="text-sm text-red-800 font-medium">Immediate Action Required. The model detects high flight risk indicators.</p>
                     </div>
                   </div>
                )}
              </div>
            </div>
          ) : (
            <div className="card-saas p-6 flex flex-col items-center justify-center text-center h-48 border-dashed border-2 bg-slate-50">
              <BarChart2 className="text-slate-300 mb-3" size={48} />
              <p className="text-slate-500 font-medium">Awaiting Data...</p>
              <p className="text-slate-400 text-sm">Run the prediction to see results</p>
            </div>
          )}

          {/* Retention Plan */}
          {loadingPlan && (
            <div className="card-saas p-6 space-y-4 animate-pulse">
              <div className="h-4 bg-slate-100 rounded w-1/2"></div>
              <div className="h-20 bg-slate-100 rounded"></div>
              <div className="h-20 bg-slate-100 rounded"></div>
            </div>
          )}

          {retentionPlan && (
            <div className="card-saas p-6 bg-gradient-to-b from-white to-slate-50">
               <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2 mb-4">
                 <CheckCircle className="text-primary-600" size={20} />
                 Retention Strategy
               </h3>
               <div className="space-y-3">
                 {retentionPlan.retention_plan.map((item, idx) => (
                   <div key={idx} className="flex gap-3 text-sm text-slate-600 p-3 bg-white border border-slate-100 rounded shadow-sm">
                     <span className="font-bold text-primary-500">{idx + 1}.</span>
                     {item}
                   </div>
                 ))}
               </div>
            </div>
          )}
        </div>

      </div>
    </>
  );
}
