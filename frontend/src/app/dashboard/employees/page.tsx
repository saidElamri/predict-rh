'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Clock, AlertTriangle, CheckCircle, Search } from 'lucide-react';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface HistoryEntry {
  id: number;
  timestamp: string;
  employee_id: string | null;
  probability: number;
  department: string | null;
  job_role: string | null;
  retention_plan: string | null;
}

export default function EmployeesPage() {
  const router = useRouter();
  const [history, setHistory] = useState<HistoryEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchHistory = async () => {
      const token = localStorage.getItem('token');
      if (!token) {
        router.push('/login');
        return;
      }

      try {
        const response = await fetch(`${API_URL}/predict/history`, {
          headers: {
            'Authorization': `Bearer ${token}`,
          },
        });

        if (!response.ok) {
          throw new Error('Failed to fetch history');
        }

        const data = await response.json();
        setHistory(data);
      } catch (err) {
        setError('Failed to load employee data');
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    fetchHistory();
  }, [router]);

  const getRiskBadge = (probability: number) => {
    if (probability > 0.5) {
      return (
        <span className="badge badge-red inline-flex items-center gap-1">
          <AlertTriangle size={12} /> High Risk
        </span>
      );
    } else if (probability > 0.3) {
      return (
        <span className="badge badge-yellow inline-flex items-center gap-1">
          <Clock size={12} /> Medium Risk
        </span>
      );
    } else {
      return (
        <span className="badge badge-green inline-flex items-center gap-1">
          <CheckCircle size={12} /> Stable
        </span>
      );
    }
  };

  return (
    <>
      <header className="mb-8 flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Employees Directory</h1>
          <p className="text-slate-500">History of analyzed employees and their risk scores.</p>
        </div>
        <div className="relative">
             <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={16} />
             <input type="text" placeholder="Search employees..." className="input-saas pl-10 w-64" />
        </div>
      </header>

      {loading ? (
        <div className="card-saas p-12 text-center">
          <div className="animate-spin rounded-full h-8 w-8 border-2 border-primary-500 border-t-transparent mx-auto mb-4"></div>
          <p className="text-slate-500">Loading records...</p>
        </div>
      ) : error ? (
        <div className="bg-red-50 text-red-600 p-4 rounded-lg">{error}</div>
      ) : history.length === 0 ? (
        <div className="card-saas p-12 text-center">
          <p className="text-slate-500 mb-4">No employees analyzed yet.</p>
          <button onClick={() => router.push('/dashboard')} className="btn-primary">
            Run First Analysis
          </button>
        </div>
      ) : (
        <div className="card-saas overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 border-b border-slate-200">
                <tr>
                  <th className="px-6 py-3 font-semibold text-slate-900">Analyzed At</th>
                  <th className="px-6 py-3 font-semibold text-slate-900">Employee ID</th>
                  <th className="px-6 py-3 font-semibold text-slate-900">Role</th>
                  <th className="px-6 py-3 font-semibold text-slate-900">Department</th>
                  <th className="px-6 py-3 font-semibold text-slate-900">Risk Score</th>
                  <th className="px-6 py-3 font-semibold text-slate-900">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {history.map((entry) => (
                  <tr key={entry.id} className="hover:bg-slate-50 transition-colors">
                    <td className="px-6 py-4 text-slate-500">
                      {new Date(entry.timestamp).toLocaleDateString()}
                    </td>
                    <td className="px-6 py-4 font-medium text-slate-900">
                      {entry.employee_id || 'N/A'}
                    </td>
                    <td className="px-6 py-4 text-slate-600">
                      {entry.job_role || '-'}
                    </td>
                    <td className="px-6 py-4 text-slate-600">
                      {entry.department || '-'}
                    </td>
                    <td className="px-6 py-4 font-mono text-slate-700">
                      {(entry.probability * 100).toFixed(1)}%
                    </td>
                    <td className="px-6 py-4">
                      {getRiskBadge(entry.probability)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </>
  );
}
