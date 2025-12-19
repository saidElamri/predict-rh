'use client';

import Link from 'next/link';
import { useEffect, useState } from 'react';

export default function Home() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem('token');
    setIsLoggedIn(!!token);
  }, []);

  return (
    <main className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="glass sticky top-0 z-50">
        <nav className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex justify-between items-center">
          <div className="flex items-center space-x-2">
            <span className="text-2xl">🎯</span>
            <span className="text-xl font-bold gradient-text">RetentionAI</span>
          </div>
          <div className="flex items-center space-x-4">
            {isLoggedIn ? (
              <Link href="/dashboard" className="btn-primary text-sm">
                Dashboard
              </Link>
            ) : (
              <>
                <Link href="/login" className="text-surface-300 hover:text-white transition-colors">
                  Login
                </Link>
                <Link href="/register" className="btn-primary text-sm">
                  Get Started
                </Link>
              </>
            )}
          </div>
        </nav>
      </header>

      {/* Hero Section */}
      <section className="flex-1 flex items-center justify-center px-4 py-20">
        <div className="max-w-4xl mx-auto text-center">
          <div className="mb-6 inline-flex items-center px-4 py-2 rounded-full glass text-sm text-primary-300 border border-primary-500/30">
            <span className="animate-pulse mr-2 text-primary-400">●</span>
            Powered by Machine Learning & Generative AI
          </div>
          
          <h1 className="text-5xl md:text-7xl font-bold mb-6 tracking-tight">
            <span className="gradient-text">Predict & Prevent</span>
            <br />
            <span className="text-white">Employee Turnover</span>
          </h1>
          
          <p className="text-xl text-surface-300 mb-10 max-w-2xl mx-auto leading-relaxed">
            RetentionAI helps HR professionals identify at-risk employees and generate 
            personalized retention strategies using advanced machine learning.
          </p>
          
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
            <Link href="/register" className="btn-primary text-lg px-8 py-4 shadow-primary-500/20">
              Start Free Trial
            </Link>
            <Link href="/login" className="btn-secondary text-lg px-8 py-4">
              Sign In
            </Link>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-24 px-4">
        <div className="max-w-6xl mx-auto">
          <h2 className="text-3xl font-bold text-center text-white mb-16">
            How It Works
          </h2>
          
          <div className="grid md:grid-cols-3 gap-8">
            {/* Feature 1 */}
            <div className="card p-8 text-center card-hover">
              <div className="text-5xl mb-6">📊</div>
              <h3 className="text-xl font-semibold text-white mb-3">ML Prediction</h3>
              <p className="text-surface-400 leading-relaxed">
                Our trained Random Forest model analyzes 30+ employee factors to predict churn probability with high accuracy.
              </p>
            </div>
            
            {/* Feature 2 */}
            <div className="card p-8 text-center card-hover">
              <div className="text-5xl mb-6">🎯</div>
              <h3 className="text-xl font-semibold text-white mb-3">Risk Assessment</h3>
              <p className="text-surface-400 leading-relaxed">
                Automatically categorize employees into Low, Medium, or High risk levels for prioritized action.
              </p>
            </div>
            
            {/* Feature 3 */}
            <div className="card p-8 text-center card-hover">
              <div className="text-5xl mb-6">🤖</div>
              <h3 className="text-xl font-semibold text-white mb-3">AI Retention Plans</h3>
              <p className="text-surface-400 leading-relaxed">
                Generative AI creates personalized, actionable retention strategies for high-risk employees.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="glass py-8 px-4 border-t border-surface-700/50">
        <div className="max-w-6xl mx-auto text-center text-surface-400">
          <p>© 2024 RetentionAI. Built for HR Decision Support.</p>
        </div>
      </footer>
    </main>
  );
}
