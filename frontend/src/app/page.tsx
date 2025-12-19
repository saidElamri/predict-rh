import Link from 'next/link';
import { ArrowRight, BarChart2, Shield, Activity, CheckCircle } from 'lucide-react';

export default function Home() {
  return (
    <main className="min-h-screen bg-white">
      {/* Navigation */}
      <nav className="border-b border-slate-200 sticky top-0 bg-white/80 backdrop-blur-md z-50">
        <div className="layout-container py-4 flex justify-between items-center">
          <div className="flex items-center space-x-2">
            <span className="text-xl font-bold text-slate-900 tracking-tight">RetentionAI</span>
          </div>
          <div className="flex items-center space-x-4">
            <Link href="/login" className="text-sm font-medium text-slate-600 hover:text-slate-900 transition-colors">
              Sign In
            </Link>
            <Link href="/login" className="btn-primary py-2 px-4 text-sm">
              Get Started
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="pt-20 pb-32 border-b border-slate-100">
        <div className="layout-container text-center max-w-4xl mx-auto">
          
          <h1 className="h1-display mb-6">
            Predict Employee Retention with <span className="text-primary-600">Precision</span>
          </h1>
          
          <p className="text-xl text-slate-500 mb-10 max-w-2xl mx-auto leading-relaxed">
            Stop guessing who might leave. Use our AI-powered persistence engine to identify flight risks and generate personalized retention plans in seconds.
          </p>
          
          <div className="flex justify-center items-center space-x-4">
            <Link href="/login" className="btn-primary text-lg px-8 py-3">
              Start Predicting
              <ArrowRight size={20} />
            </Link>

          </div>

          {/* Social Proof / Trust */}
          <div className="mt-16 pt-8 border-t border-slate-100">
            <p className="text-sm text-slate-400 font-medium uppercase tracking-widest mb-6">Trusted by modern HR teams</p>
            <div className="flex justify-center gap-8 opacity-50 grayscale hover:grayscale-0 transition-all duration-500">
              {/* Placeholders for logos */}
              {['Acme Corp', 'NextGen', 'Stark Ind', 'Global Dynamics'].map((n) => (
                 <span key={n} className="text-xl font-bold text-slate-300">{n}</span>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Value Props */}
      <section className="py-24 bg-slate-50">
        <div className="layout-container">
          <div className="grid md:grid-cols-3 gap-8">
            <div className="card-saas p-8">
              <div className="h-12 w-12 bg-blue-100 text-blue-600 rounded-lg flex items-center justify-center mb-6">
                <BarChart2 size={24} />
              </div>
              <h3 className="text-xl font-bold text-slate-900 mb-3">95% Accuracy</h3>
              <p className="text-slate-500 leading-relaxed">
                Our Random Forest models are trained on thousands of employee data points to pinpoint turnover risks.
              </p>
            </div>
            
            <div className="card-saas p-8">
              <div className="h-12 w-12 bg-purple-100 text-purple-600 rounded-lg flex items-center justify-center mb-6">
                <Shield size={24} />
              </div>
              <h3 className="text-xl font-bold text-slate-900 mb-3">Secure & Private</h3>
              <p className="text-slate-500 leading-relaxed">
                Enterprise-grade encryption ensures your sensitive HR data never leaves your secure environment.
              </p>
            </div>

            <div className="card-saas p-8">
              <div className="h-12 w-12 bg-green-100 text-green-600 rounded-lg flex items-center justify-center mb-6">
                <Activity size={24} />
              </div>
              <h3 className="text-xl font-bold text-slate-900 mb-3">Instant Action</h3>
              <p className="text-slate-500 leading-relaxed">
                Don't just see the risk—get AI-generated retention strategies tailored to each employee.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-white border-t border-slate-200 py-12">
        <div className="layout-container flex justify-between items-center text-sm text-slate-500">
          <div>© 2025 RetentionAI. All rights reserved.</div>
          <div className="flex space-x-6">
            <a href="#" className="hover:text-primary-600">Privacy</a>
            <a href="#" className="hover:text-primary-600">Terms</a>
            <a href="#" className="hover:text-primary-600">Contact</a>
          </div>
        </div>
      </footer>
    </main>
  );
}
